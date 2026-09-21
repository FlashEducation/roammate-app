// Supabase Edge Function: send-notifications
//
// Drains public.notification_queue and delivers through Expo's push service.
//
// Delivery is deliberately not attempted inside the transaction that caused
// it. A message insert must not be able to fail or hang because a push
// provider is slow, so triggers only enqueue and this drains.
//
// Run it on a schedule (pg_cron or an external scheduler):
//   select cron.schedule('push', '* * * * *',
//     $$select net.http_post('https://<ref>.functions.supabase.co/send-notifications',
//       headers => '{"Authorization":"Bearer <service-role-key>"}'::jsonb)$$);
//
//   supabase functions deploy send-notifications
//
// deno-lint-ignore-file no-explicit-any
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';

const EXPO_PUSH_URL = 'https://exp.host/--/api/v2/push/send';
const BATCH = 100;

interface QueueRow {
  id: number;
  recipient_id: string;
  title: string;
  body: string;
  data: Record<string, unknown>;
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

  // Who may ask for the queue to be drained.
  //
  // DRAIN_SECRET is the credential the scheduler uses. It is preferred over
  // the service-role key for two reasons: the platform injects a different
  // value as SUPABASE_SERVICE_ROLE_KEY depending on whether the project is on
  // legacy or new-style API keys, so matching it from outside is guesswork;
  // and a scheduler that only needs to say "drain now" should not be carrying
  // a key that grants full database access if it ever leaks.
  //
  // The service-role key still works, so an operator can invoke this by hand.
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
    .from('notification_queue')
    .select('id, recipient_id, title, body, data')
    .is('sent_at', null)
    .order('created_at', { ascending: true })
    .limit(BATCH);

  if (error) return json({ error: error.message }, 500);
  if (!pending?.length) return json({ sent: 0 });

  // One lookup for every recipient in the batch rather than per notification.
  const recipients = [...new Set(pending.map((row: QueueRow) => row.recipient_id))];
  const { data: tokens } = await admin
    .from('push_tokens')
    .select('token, profile_id')
    .in('profile_id', recipients);

  const tokensFor = new Map<string, string[]>();
  for (const row of tokens ?? []) {
    const list = tokensFor.get(row.profile_id) ?? [];
    list.push(row.token);
    tokensFor.set(row.profile_id, list);
  }

  const messages: any[] = [];
  const deliverable: number[] = [];
  // A recipient with no device is not a failure; it is someone who has not
  // enabled push. Mark it done rather than retrying it forever.
  const undeliverable: number[] = [];

  for (const row of pending as QueueRow[]) {
    const deviceTokens = tokensFor.get(row.recipient_id) ?? [];
    if (deviceTokens.length === 0) {
      undeliverable.push(row.id);
      continue;
    }
    deliverable.push(row.id);
    for (const token of deviceTokens) {
      messages.push({
        to: token,
        title: row.title,
        body: row.body,
        data: row.data,
        sound: 'default',
      });
    }
  }

  let delivered = 0;
  const stale: string[] = [];

  if (messages.length > 0) {
    const response = await fetch(EXPO_PUSH_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(messages),
    });

    const result = await response.json().catch(() => null);
    const tickets: any[] = result?.data ?? [];

    tickets.forEach((ticket, index) => {
      if (ticket?.status === 'ok') {
        delivered += 1;
        return;
      }
      // Expo tells us when a token no longer belongs to an install; keeping it
      // would mean retrying a dead device forever.
      if (ticket?.details?.error === 'DeviceNotRegistered') {
        const target = messages[index]?.to;
        if (typeof target === 'string') stale.push(target);
      }
    });
  }

  const now = new Date().toISOString();
  const done = [...deliverable, ...undeliverable];
  if (done.length > 0) {
    await admin.from('notification_queue').update({ sent_at: now }).in('id', done);
  }
  if (stale.length > 0) {
    await admin.from('push_tokens').delete().in('token', stale);
  }

  return json({
    queued: pending.length,
    pushed: messages.length,
    delivered,
    skipped_no_device: undeliverable.length,
    pruned_tokens: stale.length,
  });
});
