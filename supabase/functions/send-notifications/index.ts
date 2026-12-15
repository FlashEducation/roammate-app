// Supabase Edge Function: send-notifications
//
// Drains public.notification_queue and delivers through Expo's push service.
//
// Delivery is deliberately not attempted inside the transaction that caused
// it. A message insert must not be able to fail or hang because a push
// provider is slow, so triggers only enqueue and this drains.
//
// Caller auth: the scheduled drain (pg_cron, migration 30) presents a
// dedicated drain secret in the x-drain-secret header. The secret value is
// generated once, stored in Vault as `notification_drain_secret`, and set
// as the NOTIFICATION_DRAIN_SECRET function secret. A dedicated secret is
// used because on projects with Supabase's newer API key system the edge
// runtime's injected service key is a platform-managed sb_ secret whose
// value cannot be retrieved anywhere, so no obtainable API key can match
// it from a database-side caller. Presenting the project service key (in
// Authorization, or as the apikey header) is also accepted for manual
// operations where that key is presentable.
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

  // The queue is service-role only, so the caller must prove it holds a
  // service-level secret: the dedicated drain secret, or the service key.
  const auth = req.headers.get('Authorization') ?? '';
  const apiKeyHeader = req.headers.get('apikey') ?? '';
  const drainSecret = Deno.env.get('NOTIFICATION_DRAIN_SECRET') ?? '';
  const presentedDrain = req.headers.get('x-drain-secret') ?? '';
  const drainOk = drainSecret.length > 0 && presentedDrain === drainSecret;
  if (!drainOk && !auth.includes(serviceRoleKey) && apiKeyHeader !== serviceRoleKey) {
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
