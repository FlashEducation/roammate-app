// Supabase Edge Function: email-unsubscribe
//
// The Unsubscribe button mail apps show beside the sender (RFC 8058): they
// POST here, and nobody has to sign in. Everything is turned off; the page an
// email links to (docs/email) offers the finer choice. A person who follows
// the link in a browser is sent to that page, and nothing changes until they
// say so, because mail scanners follow links too.
//
//   supabase functions deploy email-unsubscribe
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';

Deno.serve(async (req: Request) => {
  const token = new URL(req.url).searchParams.get('t') ?? '';
  if (!/^[0-9a-f-]{36}$/i.test(token)) return new Response('Unknown link', { status: 400 });

  if (req.method !== 'POST') {
    return new Response(null, {
      status: 302,
      headers: { Location: `https://roamsquad.app/email/#${token}` },
    });
  }

  const admin = createClient(
    Deno.env.get('SUPABASE_URL')!,
    (Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? Deno.env.get('SERVICE_ROLE_KEY'))!,
    { auth: { autoRefreshToken: false, persistSession: false } },
  );
  const { error } = await admin.rpc('set_email_preferences_by_token', {
    p_token: token,
    p_messages: false,
    p_activity: false,
  });
  return new Response(error ? 'Try again' : 'Unsubscribed', { status: error ? 500 : 200 });
});
