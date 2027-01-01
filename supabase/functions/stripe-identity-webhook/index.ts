// Supabase Edge Function: stripe-identity-webhook
//
// Where a check ends. Stripe calls this when an ID and selfie have been
// looked at; this decides, runs the registry check if one was asked for,
// records the outcome, and has Stripe delete the ID.
//
// In the Stripe dashboard, point a webhook endpoint at
//   https://<project-ref>.supabase.co/functions/v1/stripe-identity-webhook
// for identity.verification_session.processing, .verified, .requires_input,
// .canceled and .redacted. Secrets and deployment are described in verify-identity.
//
// Anything that fails answers 500, and Stripe delivers the event again. Every
// step is safe to repeat.
//
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';
import { hasPossibleMatch } from '../_shared/offenders.ts';
import {
  getSession,
  getVerifiedSession,
  isSignedByStripe,
  redactSession,
} from '../_shared/stripe.ts';

/** How long an Offenders.io outage may hold up the ID badge before it goes out alone. */
const REGISTRY_PATIENCE_SECONDS = 24 * 60 * 60;

function reply(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

/** Whether somebody born on this date has turned 18. */
function isAdult(dob: { day: number; month: number; year: number }, now = new Date()): boolean {
  const eighteenth = Date.UTC(dob.year + 18, dob.month - 1, dob.day);
  return eighteenth <= now.getTime();
}

Deno.serve(async (req: Request) => {
  if (req.method !== 'POST') return reply({ error: 'Method not allowed' }, 405);

  const supabaseUrl = Deno.env.get('SUPABASE_URL');
  const serviceRoleKey =
    Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? Deno.env.get('SERVICE_ROLE_KEY');
  const stripeKey = Deno.env.get('STRIPE_IDENTITY_KEY');
  const webhookSecret = Deno.env.get('STRIPE_IDENTITY_WEBHOOK_SECRET');
  if (!supabaseUrl || !serviceRoleKey || !stripeKey || !webhookSecret) {
    return reply({ error: 'Function is not configured' }, 500);
  }

  const rawBody = await req.text();
  if (!(await isSignedByStripe(rawBody, req.headers.get('stripe-signature'), webhookSecret))) {
    return reply({ error: 'Bad signature' }, 400);
  }

  const event = JSON.parse(rawBody);
  const sessionId = event?.data?.object?.id;
  if (!String(event?.type).startsWith('identity.verification_session.') || !sessionId) {
    return reply({ ignored: true });
  }

  const admin = createClient(supabaseUrl, serviceRoleKey, {
    auth: { autoRefreshToken: false, persistSession: false },
  });

  const settle = async (
    request: string,
    status: string,
    reason: string | null = null,
    registry: string | null = null,
  ) => {
    const { error } = await admin.rpc('settle_verification', {
      p_request: request,
      p_status: status,
      p_reason: reason,
      p_registry: registry,
    });
    if (error) throw error;
  };

  try {
    const { data: request, error } = await admin
      .from('verification_requests')
      .select('id, status, profile_id, wants_registry, registry_status, redacted_at')
      .eq('stripe_session_id', sessionId)
      .maybeSingle();
    if (error) throw error;
    // Not ours, or a session whose id was never saved.
    if (!request) return reply({ ignored: true });

    const settled = request.status === 'passed' || request.status === 'refused';

    if (!settled) {
      // Events arrive late and out of order, so ask Stripe where things stand
      // now rather than believe the one that was delivered.
      const session = await getSession(stripeKey, sessionId);

      if (session.status === 'processing') {
        await settle(request.id, 'processing');
        return reply({ ok: true });
      }
      if (session.status !== 'verified') {
        // requires_input before anybody has tried is not a failure.
        const code = session.status === 'canceled' ? 'canceled' : session.last_error?.code;
        if (code) await settle(request.id, 'retry', code.slice(0, 80));
        return reply({ ok: true });
      }

      // The account may have gone while Stripe was working: skip straight to
      // deleting the ID.
      if (request.profile_id) {
        const detailed = await getVerifiedSession(stripeKey, sessionId);
        const outputs = detailed.verified_outputs;
        const dob = outputs?.dob;
        if (!dob?.year || !dob.month || !dob.day) {
          throw new Error('No date of birth: is STRIPE_IDENTITY_KEY a restricted key with results access?');
        }

        if (!isAdult({ year: dob.year, month: dob.month, day: dob.day })) {
          await settle(request.id, 'refused', 'under_18');
        } else {
          let registry: string | null = null;

          if (request.wants_registry) {
            const report = detailed.last_verification_report;
            const country = typeof report === 'object' ? report?.document?.issuing_country : null;
            const offendersKey = Deno.env.get('OFFENDERS_API_KEY');

            if (country !== 'US') {
              // These are US registries. An empty result for somebody who
              // has never lived there would look like a clean one.
              registry = 'unsupported';
            } else {
              try {
                if (!offendersKey) throw new Error('OFFENDERS_API_KEY is not set');
                if (!outputs?.first_name || !outputs.last_name) throw new Error('No name on the ID');
                const matched = await hasPossibleMatch(offendersKey, {
                  firstName: outputs.first_name,
                  lastName: outputs.last_name,
                  dob: { year: dob.year, month: dob.month, day: dob.day },
                });
                registry = matched ? 'review' : 'clear';
              } catch (checkError) {
                const age = Date.now() / 1000 - Number(event.created ?? 0);
                if (age < REGISTRY_PATIENCE_SECONDS) throw checkError;
                console.error('giving up on a registry check', request.id);
                registry = 'failed';
              }
            }
          }

          await settle(request.id, 'passed', null, registry);
          request.registry_status = registry;
        }
      }
    }

    if (!request.redacted_at) {
      if (request.registry_status === 'review') {
        // Whoever reviews a possible match has to compare it with the ID, so
        // the ID stays until they redact it in Stripe, which sends us here.
        const session = await getSession(stripeKey, sessionId);
        if (!session.redaction) return reply({ ok: true });
      } else {
        await redactSession(stripeKey, sessionId);
      }
      const { error: redactError } = await admin
        .from('verification_requests')
        .update({ redacted_at: new Date().toISOString() })
        .eq('id', request.id);
      if (redactError) throw redactError;
    }

    return reply({ ok: true });
  } catch (error) {
    console.error('stripe-identity-webhook failed', error instanceof Error ? error.message : error);
    return reply({ error: 'Will retry' }, 500);
  }
});
