// Supabase Edge Function: verify-identity
//
// What the app calls. `status` says what is on offer and where this traveler
// stands; `start` records their consent and returns a Stripe-hosted page that
// takes the ID photo and the selfie. The result arrives separately, at
// stripe-identity-webhook: nothing the app says can award a badge.
//
// Setup, once per environment:
//
//   supabase secrets set STRIPE_IDENTITY_KEY=rk_...       (see _shared/stripe.ts)
//   supabase secrets set STRIPE_IDENTITY_WEBHOOK_SECRET=whsec_...
//   supabase secrets set OFFENDERS_API_KEY=...            (see _shared/offenders.ts)
//   supabase functions deploy verify-identity
//   supabase functions deploy stripe-identity-webhook
//
// With a Stripe test key, only the account ids in IDENTITY_TESTERS (separated by
// commas) are offered it. With the Stripe secrets unset the app is told verification is unavailable
// and shows no way in; likewise registry checks and OFFENDERS_API_KEY.
//
// deno-lint-ignore-file no-explicit-any
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';
import { createSession, getSession } from '../_shared/stripe.ts';

const CORS_HEADERS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
};

/** Every session can cost money, so nobody opens them without limit. */
const MAX_STARTS_PER_DAY = 3;
const DAY_MS = 24 * 60 * 60 * 1000;

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { ...CORS_HEADERS, 'Content-Type': 'application/json' },
  });
}

Deno.serve(async (req: Request) => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: CORS_HEADERS });
  if (req.method !== 'POST') return json({ error: 'Method not allowed' }, 405);

  const supabaseUrl = Deno.env.get('SUPABASE_URL');
  const serviceRoleKey =
    Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? Deno.env.get('SERVICE_ROLE_KEY');
  if (!supabaseUrl || !serviceRoleKey)
    return json({ error: 'Function is not configured' }, 500);

  const token = (req.headers.get('Authorization') ?? '').replace(/^Bearer\s+/i, '');
  if (!token) return json({ error: 'Missing Authorization header' }, 401);

  const admin = createClient(supabaseUrl, serviceRoleKey, {
    auth: { autoRefreshToken: false, persistSession: false },
  });
  const { data: userData, error: userError } = await admin.auth.getUser(token);
  if (userError || !userData?.user) return json({ error: 'Invalid session' }, 401);
  const userId = userData.user.id;

  const stripeKey = Deno.env.get('STRIPE_IDENTITY_KEY');
  // Without the webhook secret a check could be paid for and never heard back.
  const configured = Boolean(stripeKey && Deno.env.get('STRIPE_IDENTITY_WEBHOOK_SECRET'));
  // In test mode Stripe passes a made-up ID, so only named testers get in.
  const testers = (Deno.env.get('IDENTITY_TESTERS') ?? '').split(',').map((id) => id.trim());
  const live = Boolean(stripeKey?.startsWith('rk_live_'));
  const identityAvailable = configured && (live || testers.includes(userId));
  const registryAvailable = identityAvailable && Boolean(Deno.env.get('OFFENDERS_API_KEY'));

  try {
    const body = await req.json().catch(() => ({}));

    const { data: requests, error: requestsError } = await admin
      .from('verification_requests')
      .select(
        'id, status, reason, stripe_session_id, wants_registry, registry_status, consent_version, created_at',
      )
      .eq('profile_id', userId)
      .order('created_at', { ascending: false });
    if (requestsError) throw requestsError;

    const latest = (requests?.[0] ?? null) as any;
    const registry =
      (requests ?? []).find((row: any) => row.registry_status)?.registry_status ?? null;

    if (body.action === 'status') {
      return json({
        identityAvailable,
        registryAvailable,
        status: latest?.status ?? null,
        reason: latest?.reason ?? null,
        wantsRegistry: latest?.wants_registry ?? false,
        registry,
      });
    }

    if (body.action !== 'start') return json({ error: 'Unknown action' }, 400);

    const wantsRegistry = body.registry === true;
    const consentVersion = typeof body.consentVersion === 'string' ? body.consentVersion : '';
    if (!consentVersion || consentVersion.length > 40) {
      return json({ error: 'Please agree to the check before starting it.' }, 400);
    }
    if (!identityAvailable || !stripeKey) {
      return json({ error: 'ID verification is not available yet.' }, 503);
    }
    if (wantsRegistry && !registryAvailable) {
      return json({ error: 'Registry checks are not available yet.' }, 503);
    }

    const { data: profile, error: profileError } = await admin
      .from('profiles')
      .select('id, profile_type, id_verified_at')
      .eq('id', userId)
      .maybeSingle();
    if (profileError) throw profileError;
    if (profile?.profile_type !== 'SOLO') {
      return json({ error: 'Finish setting up your profile first.' }, 409);
    }
    if ((requests ?? []).some((row: any) => row.status === 'refused')) {
      return json({ error: 'This account cannot be verified. Please contact support.' }, 403);
    }
    if (profile.id_verified_at && !wantsRegistry) {
      return json({ error: 'Your ID is already verified.' }, 409);
    }
    if (wantsRegistry && (registry === 'review' || registry === 'declined')) {
      return json(
        { error: 'Your registry check is with our team. Please contact support.' },
        409,
      );
    }
    if (latest?.status === 'processing') {
      return json({ error: 'Your last check is still being processed.' }, 409);
    }

    // Carry on with a session already open for the same thing. Stripe gives a
    // fresh link each time it is fetched; the old link works only once.
    if (
      latest?.stripe_session_id &&
      (latest.status === 'started' || latest.status === 'retry') &&
      latest.wants_registry === wantsRegistry &&
      latest.consent_version === consentVersion
    ) {
      const open = await getSession(stripeKey, latest.stripe_session_id);
      if (open.status === 'requires_input' && open.url && !open.redaction) {
        // Clear the last failure, or the app reads it as this attempt's result.
        const { error: reopenError } = await admin
          .from('verification_requests')
          .update({ status: 'started', reason: null })
          .eq('id', latest.id)
          .eq('status', 'retry');
        if (reopenError) throw reopenError;
        return json({ url: open.url });
      }
      if (open.status === 'processing' || open.status === 'verified') {
        return json({ error: 'Your last check is still being processed.' }, 409);
      }
    }

    const since = Date.now() - DAY_MS;
    const recent = (requests ?? []).filter((row: any) => Date.parse(row.created_at) > since);
    if (recent.length >= MAX_STARTS_PER_DAY) {
      return json({ error: 'Too many attempts today. Please try again tomorrow.' }, 429);
    }

    const { data: created, error: insertError } = await admin
      .from('verification_requests')
      .insert({
        profile_id: userId,
        wants_registry: wantsRegistry,
        consent_version: consentVersion,
      })
      .select('id')
      .single();
    if (insertError) throw insertError;

    const session = await createSession(stripeKey, created.id);
    const { error: linkError } = await admin
      .from('verification_requests')
      .update({ stripe_session_id: session.id })
      .eq('id', created.id);
    if (linkError) throw linkError;

    return json({ url: session.url });
  } catch (error) {
    console.error('verify-identity failed', error instanceof Error ? error.message : error);
    return json({ error: 'Could not start the check. Please try again.' }, 500);
  }
});
