// Supabase Edge Function: invite
//
// Serves the page an emailed invitation links to. The HTML lives beside this
// file in page.html, which is deliberately a plain static page with no build
// step: the same file can be dropped onto roammate.app (or any static host)
// the moment that site can take an /invite/** route, and this function stops
// being needed. Only two placeholders are filled in here.
//
// The page is public by design — the person opening it has no account yet —
// so this function must run with verify_jwt = false. See supabase/config.toml.
//
//   supabase functions deploy invite
//
//   -- then point the emailed link at it, in the SQL editor:
//   select vault.create_secret(
//     'https://<project-ref>.functions.supabase.co/invite',
//     'roammate_invite_base_url');
//
// The token never reaches this function's logic: it stays in the URL and is
// read by the page in the browser, so nothing here handles or stores it.

const HTML_PATH = new URL("./page.html", import.meta.url);

let cached: string | null = null;

async function page(): Promise<string> {
  if (cached) return cached;

  const raw = await Deno.readTextFile(HTML_PATH);

  // SUPABASE_URL and SUPABASE_ANON_KEY are injected by the platform. The anon
  // key is publishable — it is in the app bundle too — and the page uses it
  // only to call peek_trip_email_invite, which is granted to `anon` so that an
  // invitation can say what it is before anybody signs in.
  const url = Deno.env.get("SUPABASE_URL") ?? "";
  const anon = Deno.env.get("SUPABASE_ANON_KEY") ?? "";

  cached = raw
    .replaceAll("__SUPABASE_URL__", url)
    .replaceAll("__SUPABASE_ANON_KEY__", anon);

  return cached;
}

Deno.serve(async (req: Request) => {
  if (req.method !== "GET" && req.method !== "HEAD") {
    return new Response("Method not allowed", { status: 405 });
  }

  try {
    const body = await page();
    return new Response(req.method === "HEAD" ? null : body, {
      status: 200,
      headers: {
        "Content-Type": "text/html; charset=utf-8",
        // The HTML is identical for every token, so it caches well. The
        // invitation's own state is fetched by the page on each load.
        "Cache-Control": "public, max-age=300",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "no-referrer",
      },
    });
  } catch (error) {
    console.error("[invite] could not serve the page:", error);
    return new Response("Invitation page unavailable", {
      status: 500,
      headers: { "Content-Type": "text/plain; charset=utf-8" },
    });
  }
});
