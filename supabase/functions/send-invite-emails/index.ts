// Supabase Edge Function: send-invite-emails
//
// Drains public.email_queue and delivers through Resend.
//
// The shape is deliberately the same as send-notifications: triggers enqueue,
// this drains, and delivery never sits inside the transaction that caused it.
// An organizer inviting four friends must not wait on an email provider, and
// a provider outage must not roll back the invitations.
//
// Setup, once per environment:
//
//   supabase secrets set RESEND_API_KEY=re_...
//   supabase secrets set INVITE_FROM="RoamSquad <invites@yourdomain>"
//   supabase secrets set DRAIN_SECRET=<the same value the push drain uses>
//   supabase functions deploy send-invite-emails
//
//   -- in the SQL editor, so the values never leave the dashboard:
//   select vault.create_secret(
//     'https://<project-ref>.functions.supabase.co/send-invite-emails',
//     'roammate_email_function_url');
//   select vault.create_secret('https://<your-app-domain>/invite',
//     'roammate_invite_base_url');
//
// With RESEND_API_KEY unset the function reports what it would have sent and
// leaves the queue alone, so a local stack and the SQL tests run with no email
// backend at all.
//
// deno-lint-ignore-file no-explicit-any
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';

const RESEND_URL = 'https://api.resend.com/emails';
const BATCH = 50;
/** Past this an address is treated as undeliverable rather than retried forever. */
const MAX_ATTEMPTS = 5;

interface QueueRow {
  id: number;
  to_email: string;
  subject: string;
  body_text: string;
  body_html: string;
  attempts: number;
}

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

Deno.serve(async (req: Request) => {
  const serviceRoleKey =
    Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? Deno.env.get('SERVICE_ROLE_KEY');
  const supabaseUrl = Deno.env.get('SUPABASE_URL');

  if (!supabaseUrl || !serviceRoleKey) {
    return json({ error: 'Function is not configured' }, 500);
  }

  // Same credential rule as the push drain: the scheduler presents
  // DRAIN_SECRET, and the service-role key still works for a human.
  const drainSecret = Deno.env.get('DRAIN_SECRET');
  const presented = (req.headers.get('Authorization') ?? '').replace(/^Bearer\s+/i, '').trim();

  const authorized =
    (drainSecret != null && drainSecret !== '' && presented === drainSecret) ||
    presented === serviceRoleKey;

  if (!authorized) {
    return json({ error: 'Forbidden' }, 403);
  }

  const admin = createClient(supabaseUrl, serviceRoleKey, {
    auth: { autoRefreshToken: false, persistSession: false },
  });

  const { data: pending, error } = await admin
    .from('email_queue')
    .select('id, to_email, subject, body_text, body_html, attempts')
    .is('sent_at', null)
    .lt('attempts', MAX_ATTEMPTS)
    .order('created_at', { ascending: true })
    .limit(BATCH);

  if (error) return json({ error: error.message }, 500);
  if (!pending?.length) return json({ sent: 0 });

  const apiKey = Deno.env.get('RESEND_API_KEY');
  const from = Deno.env.get('INVITE_FROM') ?? 'RoamSquad <onboarding@resend.dev>';

  if (!apiKey) {
    // Nothing is marked sent: the invitations stay queued and go out intact
    // once a provider exists. Saying so is more useful than a silent success.
    return json({
      skipped: pending.length,
      reason: 'RESEND_API_KEY is not set; the queue was left untouched',
    });
  }

  let delivered = 0;
  const sentIds: number[] = [];

  for (const row of pending as QueueRow[]) {
    try {
      const response = await fetch(RESEND_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${apiKey}`,
        },
        body: JSON.stringify({
          from,
          to: [row.to_email],
          subject: row.subject,
          text: row.body_text,
          html: row.body_html,
        }),
      });

      if (response.ok) {
        delivered += 1;
        sentIds.push(row.id);
        continue;
      }

      const detail = await response.text().catch(() => '');
      await admin
        .from('email_queue')
        .update({
          attempts: row.attempts + 1,
          last_error: `${response.status} ${detail}`.slice(0, 500),
        })
        .eq('id', row.id);
    } catch (sendError) {
      await admin
        .from('email_queue')
        .update({
          attempts: row.attempts + 1,
          last_error: String(sendError).slice(0, 500),
        })
        .eq('id', row.id);
    }
  }

  if (sentIds.length > 0) {
    await admin
      .from('email_queue')
      .update({ sent_at: new Date().toISOString() })
      .in('id', sentIds);
  }

  return json({
    queued: pending.length,
    delivered,
    failed: pending.length - delivered,
  });
});
