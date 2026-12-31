// Supabase Edge Function: send-notifications
//
// Drains public.notification_queue: through Expo's push service to phones,
// and by email to everybody (emails.ts).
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
import { sendDueEmails } from './emails.ts';

const EXPO_PUSH_URL = 'https://exp.host/--/api/v2/push/send';
const BATCH = 100;
/** The most messages Expo accepts in one request. */
const EXPO_CHUNK = 100;
/** How long to keep retrying while Expo cannot be reached. */
const RETRY_FOR_MS = 15 * 60 * 1000;

interface QueueRow {
  id: number;
  recipient_id: string;
  title: string;
  body: string;
  data: Record<string, unknown>;
  created_at: string;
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

  // Side by side, so trouble with one never holds up the other.
  const [push, email] = await Promise.all([
    pushPending(admin),
    sendDueEmails(admin).catch((cause) => ({ emails: String(cause) })),
  ]);
  return json({ ...push, ...email }, 'error' in push ? 500 : 200);
});

async function pushPending(admin: any): Promise<Record<string, unknown>> {
  const { data: pending, error } = await admin
    .from('notification_queue')
    .select('id, recipient_id, title, body, data, created_at')
    .is('sent_at', null)
    .order('created_at', { ascending: true })
    .limit(BATCH);

  if (error) return { error: error.message };
  if (!pending?.length) return { sent: 0 };

  // One lookup for every recipient in the batch rather than per notification.
  const recipients = [...new Set(pending.map((row: QueueRow) => row.recipient_id))];
  const { data: tokens, error: tokensError } = await admin
    .from('push_tokens')
    .select('token, profile_id')
    .in('profile_id', recipients);

  // Without this every recipient would look like somebody with no device, and
  // the whole batch would be marked done unsent.
  if (tokensError) return { error: tokensError.message };

  const tokensFor = new Map<string, string[]>();
  for (const row of tokens ?? []) {
    const list = tokensFor.get(row.profile_id) ?? [];
    list.push(row.token);
    tokensFor.set(row.profile_id, list);
  }

  const messages: { rowId: number; push: any }[] = [];
  const deliverable: QueueRow[] = [];
  // A recipient with no device is not a failure; it is someone who has not
  // enabled push. Mark it done rather than retrying it forever.
  const undeliverable: number[] = [];

  for (const row of pending as QueueRow[]) {
    const deviceTokens = tokensFor.get(row.recipient_id) ?? [];
    if (deviceTokens.length === 0) {
      undeliverable.push(row.id);
      continue;
    }
    deliverable.push(row);
    for (const token of deviceTokens) {
      messages.push({
        rowId: row.id,
        push: {
          to: token,
          title: row.title,
          body: row.body,
          data: row.data,
          sound: 'default',
        },
      });
    }
  }

  let delivered = 0;
  const stale: string[] = [];

  // What happened to each notification: accepted for at least one device,
  // refused by Expo, or never answered because Expo could not be reached.
  const accepted = new Set<number>();
  const refused = new Map<number, string>();
  const unanswered = new Map<number, string>();

  for (let start = 0; start < messages.length; start += EXPO_CHUNK) {
    const chunk = messages.slice(start, start + EXPO_CHUNK);
    let tickets: any[] | null = null;
    let problem = '';

    try {
      const response = await fetch(EXPO_PUSH_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(chunk.map((message) => message.push)),
        signal: AbortSignal.timeout(15_000),
      });
      const result = await response.json().catch(() => null);
      if (response.ok && Array.isArray(result?.data)) tickets = result.data;
      else problem = `Expo ${response.status}: ${result?.errors?.[0]?.message ?? 'no tickets'}`;
    } catch (cause) {
      problem = `Expo unreachable: ${cause instanceof Error ? cause.message : cause}`;
    }

    chunk.forEach((message, index) => {
      if (!tickets) {
        unanswered.set(message.rowId, problem);
        return;
      }
      const ticket = tickets[index];
      if (ticket?.status === 'ok') {
        delivered += 1;
        accepted.add(message.rowId);
        return;
      }
      refused.set(
        message.rowId,
        ticket?.details?.error ?? ticket?.message ?? 'No ticket returned',
      );
      // Expo tells us when a token no longer belongs to an install; keeping it
      // would mean retrying a dead device forever.
      if (ticket?.details?.error === 'DeviceNotRegistered') stale.push(message.push.to);
    });
  }

  const now = new Date().toISOString();
  const done = [...undeliverable];
  const failed = new Map<string, number[]>();
  let retrying = 0;

  for (const row of deliverable) {
    // One device is enough: trying again would repeat it there.
    if (accepted.has(row.id)) {
      done.push(row.id);
      continue;
    }
    const noAnswer = unanswered.get(row.id);
    if (noAnswer && Date.now() - Date.parse(row.created_at) < RETRY_FOR_MS) {
      retrying += 1; // Still pending, so the next run picks it up.
      continue;
    }
    const reason = (noAnswer ?? refused.get(row.id) ?? 'Not sent').slice(0, 500);
    failed.set(reason, [...(failed.get(reason) ?? []), row.id]);
  }

  if (done.length > 0) {
    await admin.from('notification_queue').update({ sent_at: now }).in('id', done);
  }
  for (const [reason, ids] of failed) {
    await admin
      .from('notification_queue')
      .update({ sent_at: now, error: reason })
      .in('id', ids);
  }
  if (stale.length > 0) {
    await admin.from('push_tokens').delete().in('token', stale);
  }

  return {
    queued: pending.length,
    pushed: messages.length,
    delivered,
    retrying,
    failed: [...failed.values()].flat().length,
    skipped_no_device: undeliverable.length,
    pruned_tokens: stale.length,
  };
}
