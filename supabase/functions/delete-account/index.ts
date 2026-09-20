// Supabase Edge Function: delete-account
//
// App Store Guideline 5.1.1 (v) requires an in-app way to delete the account,
// not just the profile data. Deleting the auth.users row needs the service
// role, so it happens here rather than in the client.
//
//   supabase secrets set SERVICE_ROLE_KEY=<your service role key>
//   supabase functions deploy delete-account
//
// deno-lint-ignore-file no-explicit-any
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';

const CORS_HEADERS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
};

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { ...CORS_HEADERS, 'Content-Type': 'application/json' },
  });
}

Deno.serve(async (req: Request) => {
  if (req.method === 'OPTIONS') {
    return new Response('ok', { headers: CORS_HEADERS });
  }
  if (req.method !== 'POST') {
    return json({ error: 'Method not allowed' }, 405);
  }

  const supabaseUrl = Deno.env.get('SUPABASE_URL');
  // SUPABASE_SERVICE_ROLE_KEY is injected by the platform; SERVICE_ROLE_KEY is
  // the fallback name for self-hosted / locally-set secrets.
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

  // Identify the caller from their own JWT — never trust a user id in the body.
  const { data: userData, error: userError } = await admin.auth.getUser(token);
  if (userError || !userData?.user) {
    return json({ error: 'Invalid session' }, 401);
  }

  const userId = userData.user.id;

  try {
    // 1. Remove the avatar objects this user owns.
    const { data: files } = await admin.storage.from('avatars').list(userId);
    if (files?.length) {
      await admin.storage
        .from('avatars')
        .remove(files.map((file: any) => `${userId}/${file.name}`));
    }

    // 2. Remove application rows. profiles cascades from auth.users, but the
    //    explicit sweep also clears rows that only reference the user.
    await admin.from('messages').delete().eq('sender_id', userId);
    await admin.from('matches').delete().or(`user1_id.eq.${userId},user2_id.eq.${userId}`);
    await admin.from('swipes').delete().or(`swiper_id.eq.${userId},target_id.eq.${userId}`);
    await admin.from('blocks').delete().or(`blocker_id.eq.${userId},blocked_id.eq.${userId}`);
    await admin.from('profiles').delete().eq('id', userId);

    // 3. Remove the auth identity itself.
    const { error: deleteError } = await admin.auth.admin.deleteUser(userId);
    if (deleteError) {
      return json({ error: deleteError.message }, 500);
    }

    return json({ success: true, deleted_user_id: userId });
  } catch (error) {
    const message = error instanceof Error ? error.message : 'Unexpected error';
    return json({ error: message }, 500);
  }
});
