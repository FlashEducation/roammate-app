// The little of Stripe Identity this app uses, over plain fetch.
//
// STRIPE_IDENTITY_KEY is a *restricted* key, not the secret key: a date of
// birth is only readable with one. It needs write access to Identity
// Verification Results and read access to Recent Detailed Verification
// Results. Stripe serves the date of birth for 48 hours.

const API = 'https://api.stripe.com/v1/identity/verification_sessions';
const VERSION = '2026-12-16.endive';
/** Older than this and a signed event is treated as a replay. */
const TOLERANCE_SECONDS = 300;

export interface VerificationSession {
  id: string;
  status: 'requires_input' | 'processing' | 'verified' | 'canceled';
  url: string | null;
  client_reference_id: string | null;
  last_error: { code: string | null } | null;
  redaction: { status: string } | null;
  verified_outputs?: {
    first_name?: string | null;
    last_name?: string | null;
    dob?: { day: number | null; month: number | null; year: number | null } | null;
  } | null;
  last_verification_report?:
    | {
        document?: { issuing_country?: string | null } | null;
      }
    | string
    | null;
}

async function call(
  key: string,
  path: string,
  init: RequestInit & { idempotencyKey?: string } = {},
): Promise<VerificationSession> {
  const headers: Record<string, string> = {
    Authorization: `Bearer ${key}`,
    'Stripe-Version': VERSION,
  };
  if (init.body) headers['Content-Type'] = 'application/x-www-form-urlencoded';
  if (init.idempotencyKey) headers['Idempotency-Key'] = init.idempotencyKey;

  const response = await fetch(`${API}${path}`, {
    method: init.method,
    body: init.body,
    headers,
  });
  if (!response.ok) {
    // The code, not the message: a message can quote what was submitted.
    const detail = await response.json().catch(() => null);
    throw new Error(
      `Stripe ${response.status} ${detail?.error?.code ?? detail?.error?.type ?? ''}`,
    );
  }
  return await response.json();
}

/** Opens a session asking for a live photo of an ID and a matching selfie. */
export function createSession(key: string, requestId: string): Promise<VerificationSession> {
  const body = new URLSearchParams({
    type: 'document',
    // Our request id and nothing else: Stripe does not need to know the account.
    client_reference_id: requestId,
    'options[document][require_matching_selfie]': 'true',
    'options[document][require_live_capture]': 'true',
  });
  return call(key, '', { method: 'POST', body: body.toString(), idempotencyKey: requestId });
}

export function getSession(key: string, id: string): Promise<VerificationSession> {
  return call(key, `/${id}`);
}

/** With the outputs only a restricted key may read. */
export function getVerifiedSession(key: string, id: string): Promise<VerificationSession> {
  const query = new URLSearchParams();
  query.append('expand[]', 'verified_outputs.dob');
  query.append('expand[]', 'last_verification_report');
  return call(key, `/${id}?${query}`);
}

/** Has Stripe delete the ID photos, the selfie and everything read off them. */
export async function redactSession(key: string, id: string): Promise<void> {
  const session = await getSession(key, id);
  if (session.redaction) return;
  await call(key, `/${id}/redact`, { method: 'POST' });
}

function fromHex(hex: string): Uint8Array | null {
  if (!/^[0-9a-f]{64}$/i.test(hex)) return null;
  return Uint8Array.from(hex.match(/../g)!, (byte) => parseInt(byte, 16));
}

/** Checks a Stripe-Signature header against the raw, unparsed body. */
export async function isSignedByStripe(
  rawBody: string,
  header: string | null,
  secret: string,
  nowSeconds = Date.now() / 1000,
): Promise<boolean> {
  const parts = (header ?? '').split(',').map((part) => part.trim().split('='));
  const timestamp = parts.find(([name]) => name === 't')?.[1];
  if (!timestamp || !/^\d+$/.test(timestamp)) return false;
  if (Math.abs(nowSeconds - Number(timestamp)) > TOLERANCE_SECONDS) return false;

  const encoder = new TextEncoder();
  const key = await crypto.subtle.importKey(
    'raw',
    encoder.encode(secret),
    { name: 'HMAC', hash: 'SHA-256' },
    false,
    ['verify'],
  );
  const signed = encoder.encode(`${timestamp}.${rawBody}`);

  for (const [name, value] of parts) {
    if (name !== 'v1') continue;
    const signature = fromHex(value ?? '');
    // subtle.verify compares in constant time.
    if (signature && (await crypto.subtle.verify('HMAC', key, signature, signed))) return true;
  }
  return false;
}
