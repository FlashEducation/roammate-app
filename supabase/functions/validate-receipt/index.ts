// Supabase Edge Function: validate-receipt
//
// The only writer of paid entitlement. The app sends a store purchase here;
// this verifies it with the store itself and upserts the caller's row in
// public.subscriptions (migration 08), which is service-role writable only,
// so a patched client cannot grant itself Roamsquad+.
//
// Secrets (environment only, never in the repo or the app bundle):
//   APPLE_SHARED_SECRET            App Store Connect shared secret, for
//                                  verifyReceipt on iOS purchases.
//   GOOGLE_PLAY_SERVICE_ACCOUNT_JSON
//                                  The full service account JSON for the Play
//                                  Developer API, as one line.
//   ANDROID_PACKAGE_NAME           Optional; defaults to com.roammate.app.
//
//   supabase secrets set APPLE_SHARED_SECRET=...
//   supabase secrets set GOOGLE_PLAY_SERVICE_ACCOUNT_JSON=...
//   supabase functions deploy validate-receipt
//
// deno-lint-ignore-file no-explicit-any
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';

const CORS_HEADERS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
};

const PLUS_PRODUCTS = new Set(['roammate_plus_monthly', 'roammate_plus_yearly']);

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { ...CORS_HEADERS, 'Content-Type': 'application/json' },
  });
}

interface ReceiptBody {
  platform?: string;
  productId?: string;
  transactionId?: string;
  /** iOS: the base64 app receipt. Android: the purchase token. */
  receiptData?: string;
  purchaseToken?: string;
}

interface VerifiedPurchase {
  expiresAt: string;
  storeTxn: string;
}

async function verifyApple(body: ReceiptBody): Promise<VerifiedPurchase | null> {
  const sharedSecret = Deno.env.get('APPLE_SHARED_SECRET');
  if (!sharedSecret) throw new Error('APPLE_SHARED_SECRET is not set');
  if (!body.receiptData) throw new Error('Missing receipt data');

  const attempt = async (url: string): Promise<any> => {
    const response = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        'receipt-data': body.receiptData,
        password: sharedSecret,
        'exclude-old-transactions': true,
      }),
    });
    return response.json();
  };

  let result = await attempt('https://buy.itunes.apple.com/verifyReceipt');
  // 21007: a sandbox receipt was sent to production. Retry against sandbox.
  if (result?.status === 21007) {
    result = await attempt('https://sandbox.itunes.apple.com/verifyReceipt');
  }
  if (result?.status !== 0) return null;

  const entries: any[] = result.latest_receipt_info ?? [];
  const mine = entries
    .filter((entry) => entry.product_id === body.productId)
    .sort((a, b) => Number(b.expires_date_ms ?? 0) - Number(a.expires_date_ms ?? 0))[0];
  if (!mine) return null;

  const expiresMs = Number(mine.expires_date_ms ?? 0);
  if (!expiresMs || expiresMs <= Date.now()) return null;

  return {
    expiresAt: new Date(expiresMs).toISOString(),
    storeTxn: String(mine.original_transaction_id ?? mine.transaction_id ?? ''),
  };
}

function base64Url(bytes: Uint8Array): string {
  let binary = '';
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return btoa(binary).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

async function googleAccessToken(serviceAccount: any): Promise<string> {
  const now = Math.floor(Date.now() / 1000);
  const header = base64Url(new TextEncoder().encode(JSON.stringify({ alg: 'RS256', typ: 'JWT' })));
  const claims = base64Url(
    new TextEncoder().encode(
      JSON.stringify({
        iss: serviceAccount.client_email,
        scope: 'https://www.googleapis.com/auth/androidpublisher',
        aud: 'https://oauth2.googleapis.com/token',
        iat: now,
        exp: now + 3600,
      }),
    ),
  );

  const pem = String(serviceAccount.private_key ?? '')
    .replace('-----BEGIN PRIVATE KEY-----', '')
    .replace('-----END PRIVATE KEY-----', '')
    .replace(/\s+/g, '');
  const keyBytes = Uint8Array.from(atob(pem), (char) => char.charCodeAt(0));
  const key = await crypto.subtle.importKey(
    'pkcs8',
    keyBytes,
    { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' },
    false,
    ['sign'],
  );
  const signature = await crypto.subtle.sign(
    'RSASSA-PKCS1-v1_5',
    key,
    new TextEncoder().encode(`${header}.${claims}`),
  );
  const jwt = `${header}.${claims}.${base64Url(new Uint8Array(signature))}`;

  const response = await fetch('https://oauth2.googleapis.com/token', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer',
      assertion: jwt,
    }),
  });
  const data = await response.json();
  if (!data.access_token) throw new Error('Could not authorize with Google Play');
  return data.access_token as string;
}

async function verifyGoogle(body: ReceiptBody): Promise<VerifiedPurchase | null> {
  const raw = Deno.env.get('GOOGLE_PLAY_SERVICE_ACCOUNT_JSON');
  if (!raw) throw new Error('GOOGLE_PLAY_SERVICE_ACCOUNT_JSON is not set');
  const token = body.purchaseToken ?? body.receiptData;
  if (!token) throw new Error('Missing purchase token');

  const serviceAccount = JSON.parse(raw);
  const accessToken = await googleAccessToken(serviceAccount);
  const packageName = Deno.env.get('ANDROID_PACKAGE_NAME') ?? 'com.roammate.app';

  const response = await fetch(
    `https://androidpublisher.googleapis.com/androidpublisher/v3/applications/${packageName}/purchases/subscriptionsv2/tokens/${encodeURIComponent(token)}`,
    { headers: { Authorization: `Bearer ${accessToken}` } },
  );
  if (!response.ok) return null;
  const data = await response.json();

  const state = String(data.subscriptionState ?? '');
  if (state !== 'SUBSCRIPTION_STATE_ACTIVE' && state !== 'SUBSCRIPTION_STATE_IN_GRACE_PERIOD') {
    return null;
  }

  const lineItem = (data.lineItems ?? []).find(
    (item: any) => item.productId === body.productId,
  );
  const expiry = lineItem?.expiryTime ?? null;
  if (!expiry || new Date(expiry).getTime() <= Date.now()) return null;

  return {
    expiresAt: new Date(expiry).toISOString(),
    storeTxn: String(data.latestOrderId ?? body.transactionId ?? ''),
  };
}

Deno.serve(async (req: Request) => {
  if (req.method === 'OPTIONS') {
    return new Response('ok', { headers: CORS_HEADERS });
  }
  if (req.method !== 'POST') {
    return json({ error: 'Method not allowed' }, 405);
  }

  const supabaseUrl = Deno.env.get('SUPABASE_URL');
  const serviceRoleKey =
    Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? Deno.env.get('SERVICE_ROLE_KEY');

  if (!supabaseUrl || !serviceRoleKey) {
    return json({ error: 'Function is not configured' }, 500);
  }

  const authHeader = req.headers.get('Authorization') ?? '';
  const token = authHeader.replace(/^Bearer\s+/i, '');
  if (!token) {
    return json({ error: 'Missing Authorization header' }, 401);
  }

  const admin = createClient(supabaseUrl, serviceRoleKey, {
    auth: { autoRefreshToken: false, persistSession: false },
  });

  // The subscription belongs to whoever the JWT says, never to a body field.
  const { data: userData, error: userError } = await admin.auth.getUser(token);
  if (userError || !userData?.user) {
    return json({ error: 'Invalid session' }, 401);
  }
  const userId = userData.user.id;

  let body: ReceiptBody;
  try {
    body = (await req.json()) as ReceiptBody;
  } catch {
    return json({ error: 'Invalid JSON body' }, 400);
  }

  if (!body.productId || !PLUS_PRODUCTS.has(body.productId)) {
    return json({ error: 'Unknown product' }, 400);
  }

  try {
    const verified =
      body.platform === 'ios'
        ? await verifyApple(body)
        : body.platform === 'android'
          ? await verifyGoogle(body)
          : null;

    if (!verified) {
      return json({ error: 'The store could not verify this purchase' }, 422);
    }

    const { error: upsertError } = await admin.from('subscriptions').upsert(
      {
        profile_id: userId,
        tier: 'PLUS',
        expires_at: verified.expiresAt,
        store: body.platform === 'ios' ? 'APPLE' : 'GOOGLE',
        store_txn: verified.storeTxn || body.transactionId || null,
        updated_at: new Date().toISOString(),
      },
      { onConflict: 'profile_id' },
    );
    if (upsertError) throw upsertError;

    return json({ ok: true, tier: 'PLUS', expiresAt: verified.expiresAt });
  } catch (error) {
    return json(
      { error: error instanceof Error ? error.message : 'Verification failed' },
      500,
    );
  }
});
