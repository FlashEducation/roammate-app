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
// secret. How it looks and who it comes from are in _shared/email.ts.
//
//   supabase functions deploy send-invite-email
//   (config.toml sets verify_jwt = false for this function, like
//   send-notifications: the caller is a database trigger, not a user.)
//
// deno-lint-ignore-file no-explicit-any
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';
import { label, openLink, quoted, send } from '../_shared/email.ts';

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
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

  // The sample travelers belong to nobody, and some people want no email.
  const { data: invitee } = await admin
    .from('profiles')
    .select('is_sample')
    .eq('id', invite.invitee_id)
    .single();
  if (invitee?.is_sample) return json({ sent: false, reason: 'sample account' });
  const { data: preferences, error: preferencesError } = await admin
    .from('email_preferences')
    .upsert({ profile_id: invite.invitee_id }, { onConflict: 'profile_id' })
    .select('activity, token')
    .single();
  if (preferencesError || !preferences) return json({ error: 'No preferences' }, 500);
  if (!preferences.activity) return json({ sent: false, reason: 'unsubscribed' });

  const { data: userData, error: userError } = await admin.auth.admin.getUserById(
    invite.invitee_id,
  );
  const to = userData?.user?.email ?? '';
  if (userError || !to) return json({ sent: false, reason: 'invitee has no email' });

  if (!resendKey) return json({ error: 'Email provider is not configured' }, 500);

  const tripTitle = label(trip.title ?? 'a group trip');
  const inviterName = label(inviter?.full_name ?? 'A traveler');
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

  try {
    await send(
      {
        to,
        subject: `${inviterName} invited you to join ${tripTitle}`,
        preview: detailLines.join(' · '),
        sections: [
          {
            heading: `${inviterName} invited you to join ${tripTitle}`,
            text: `${detailLines.length ? `${detailLines.join(' · ')}. ` : ''}${vettingNote}`,
            quote: personalMessage ? quoted(personalMessage, 300) : undefined,
            button: 'See the invitation',
            href: openLink('trips'),
          },
        ],
        why: 'The invitation is open for 14 days. You’re getting this because you have a Roamsquad account.',
        token: preferences.token,
      },
      `invite-${invite.id}`,
    );
  } catch (cause) {
    const reason = cause instanceof Error ? cause.message : 'not sent';
    return json({ sent: false, reason }, 502);
  }

  return json({ sent: true });
});
