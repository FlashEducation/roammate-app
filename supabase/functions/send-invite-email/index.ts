// Supabase Edge Function: send-invite-email
//
// Sends the email half of a personal trip invitation (migration 27). The
// push half already rides notification_queue; this exists because Luke
// asked for the invited traveler to also get an email that leads them
// into the app to see the trip, its members, and decide.
//
// Called by a database trigger (migration 31) over pg_net, which is
// fire-and-forget: the invite insert never waits on, and can never fail
// because of, email delivery.
//
// Caller auth: the trigger presents a dedicated secret in the
// x-email-secret header. The secret value is generated once, stored in
// Vault as `invite_email_secret`, and set as the INVITE_EMAIL_SECRET
// function secret. A dedicated secret is used for the same reason as the
// notification drain (migration 30): on this project no retrievable API
// key can authenticate a database-side caller to the functions gateway.
// Presenting the project service key (Authorization, or the apikey
// header) is also accepted for manual operations.
//
// Provider: Resend (https://resend.com). RESEND_API_KEY is a function
// secret. INVITE_EMAIL_FROM overrides the sender; it defaults to the
// roamsquad.app invites address, which only delivers once that domain
// is verified in Resend with its DNS records added.
//
//   supabase functions deploy send-invite-email
//   (config.toml sets verify_jwt = false for this function, like
//   send-notifications: the caller is a database trigger, not a user.)
//
// deno-lint-ignore-file no-explicit-any
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';

const RESEND_URL = 'https://api.resend.com/emails';
const DEFAULT_FROM = 'RoamMate <invites@roamsquad.app>';

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

function esc(value: string): string {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function formatDates(start: string | null, end: string | null): string | null {
  if (!start) return null;
  const fmt = (d: string) =>
    new Date(`${d}T12:00:00Z`).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      timeZone: 'UTC',
    });
  return end && end !== start ? `${fmt(start)} to ${fmt(end)}` : fmt(start);
}

Deno.serve(async (req: Request) => {
  const serviceRoleKey =
    Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? Deno.env.get('SERVICE_ROLE_KEY');
  const supabaseUrl = Deno.env.get('SUPABASE_URL');
  const resendKey = Deno.env.get('RESEND_API_KEY') ?? '';

  if (!supabaseUrl || !serviceRoleKey) {
    return json({ error: 'Function is not configured' }, 500);
  }

  const emailSecret = Deno.env.get('INVITE_EMAIL_SECRET') ?? '';
  const presented = req.headers.get('x-email-secret') ?? '';
  const auth = req.headers.get('Authorization') ?? '';
  const apiKeyHeader = req.headers.get('apikey') ?? '';
  const secretOk = emailSecret.length > 0 && presented === emailSecret;
  if (!secretOk && !auth.includes(serviceRoleKey) && apiKeyHeader !== serviceRoleKey) {
    return json({ error: 'Forbidden' }, 403);
  }

  let inviteId = '';
  try {
    const body = await req.json();
    inviteId = typeof body?.invite_id === 'string' ? body.invite_id : '';
  } catch {
    // Fall through to the missing-id response below.
  }
  if (!inviteId) return json({ error: 'invite_id is required' }, 400);

  const admin = createClient(supabaseUrl, serviceRoleKey, {
    auth: { autoRefreshToken: false, persistSession: false },
  });

  const { data: invite, error: inviteError } = await admin
    .from('trip_personal_invites')
    .select('id, trip_id, invitee_id, invited_by, status, message, expires_at')
    .eq('id', inviteId)
    .single();
  if (inviteError || !invite) return json({ sent: false, reason: 'invite not found' });
  if (invite.status !== 'PENDING') return json({ sent: false, reason: 'invite not pending' });

  const { data: trip } = await admin
    .from('trips')
    .select(
      'id, organizer_id, title, destinations, start_date, end_date, group_size, spots_available, vet_new_joiners',
    )
    .eq('id', invite.trip_id)
    .single();
  if (!trip) return json({ sent: false, reason: 'trip not found' });

  const { data: inviter } = await admin
    .from('profiles')
    .select('full_name')
    .eq('id', invite.invited_by)
    .single();

  const { data: userData, error: userError } =
    await admin.auth.admin.getUserById(invite.invitee_id);
  const to = userData?.user?.email ?? '';
  if (userError || !to) return json({ sent: false, reason: 'invitee has no email' });

  if (!resendKey) return json({ error: 'Email provider is not configured' }, 500);

  const tripTitle = trip.title ?? 'a group trip';
  const inviterName = inviter?.full_name ?? 'A traveler';
  const destinations = Array.isArray(trip.destinations) ? trip.destinations : [];
  const dates = formatDates(trip.start_date, trip.end_date);
  const travelers =
    typeof trip.group_size === 'number' && trip.group_size > 0
      ? `${trip.group_size} traveler${trip.group_size === 1 ? '' : 's'} already aboard`
      : null;
  const spots =
    typeof trip.spots_available === 'number'
      ? `${trip.spots_available} spot${trip.spots_available === 1 ? '' : 's'} left`
      : null;
  const detailLines = [destinations.join(', ') || null, dates, travelers, spots].filter(
    Boolean,
  ) as string[];
  const vettingNote = trip.vet_new_joiners
    ? 'This trip approves new travelers, so accepting starts a vote among the travelers already aboard.'
    : 'Accepting joins the trip right away.';
  const personalMessage =
    typeof invite.message === 'string' && invite.message.trim().length > 0
      ? invite.message.trim()
      : null;

  const subject = `${inviterName} invited you to join ${tripTitle} on RoamMate`;
  const text = [
    `${inviterName} invited you to join ${tripTitle} on RoamMate.`,
    '',
    ...detailLines,
    ...(personalMessage ? ['', `"${personalMessage}"`] : []),
    '',
    vettingNote,
    'Open RoamMate to see the trip and its members, and accept or decline:',
    'roammate://trips',
    '',
    'New to RoamMate? Get the app from https://roamsquad.app',
    'This invitation expires in 14 days.',
  ].join('\n');

  const html = `<!doctype html>
<html><body style="margin:0;padding:24px;background:#0B1D2A;font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;">
  <div style="max-width:520px;margin:0 auto;background:#ffffff;border-radius:16px;padding:28px;">
    <p style="margin:0 0 4px;font-size:13px;letter-spacing:1px;color:#0891B2;font-weight:700;">ROAMMATE</p>
    <h1 style="margin:0 0 12px;font-size:22px;color:#0B1D2A;">You are invited to a trip</h1>
    <p style="margin:0 0 12px;font-size:16px;color:#334155;">${esc(inviterName)} invited you to join <strong>${esc(tripTitle)}</strong>.</p>
    ${detailLines.length ? `<p style="margin:0 0 12px;font-size:15px;color:#475569;">${detailLines.map(esc).join(' &middot; ')}</p>` : ''}
    ${personalMessage ? `<p style="margin:0 0 12px;font-size:15px;color:#475569;font-style:italic;">&ldquo;${esc(personalMessage)}&rdquo;</p>` : ''}
    <p style="margin:0 0 20px;font-size:15px;color:#475569;">${esc(vettingNote)} Open RoamMate to see the trip and its members, and accept or decline.</p>
    <a href="roammate://trips" style="display:inline-block;background:#22D3EE;color:#0B1D2A;font-weight:700;font-size:16px;text-decoration:none;padding:12px 22px;border-radius:10px;">View invitation</a>
    <p style="margin:20px 0 0;font-size:13px;color:#94A3B8;">New to RoamMate? Get the app from roamsquad.app. This invitation expires in 14 days.</p>
  </div>
</body></html>`;

  const res = await fetch(RESEND_URL, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${resendKey}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      from: Deno.env.get('INVITE_EMAIL_FROM') ?? DEFAULT_FROM,
      to,
      subject,
      html,
      text,
    }),
  });

  if (!res.ok) {
    return json({ sent: false, reason: `provider returned ${res.status}` }, 502);
  }

  return json({ sent: true });
});
