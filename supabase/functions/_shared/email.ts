// What every Roamsquad email shares: how it looks, and how it is sent.
//
// deno-lint-ignore-file no-explicit-any
export const SITE = 'https://roamsquad.app';
const FROM = 'Roamsquad <hello@roamsquad.app>';

export function esc(value: string): string {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

/**
 * Other people's words, made safe to sit in an email that comes from us:
 * mail apps turn anything like an address into a link, which would let a
 * scammer borrow our name.
 */
export function quoted(value: string, max = 140): string {
  const plain = value
    .replace(/\s+/g, ' ')
    .replace(/(https?:\/\/|www\.)\S+/gi, '[link]')
    .replace(/\S+@\S+\.\S+/g, '[email address]')
    .replace(/\b[\w-]+(\.[\w-]+)*\.[a-z]{2,}(\/\S*)?/g, (m) => (/^\d/.test(m) ? m : '[link]'))
    .trim();
  return plain.length > max ? `${plain.slice(0, max - 1).trimEnd()}…` : plain;
}

/** A name or trip title: one short line. */
export const label = (value: string) => quoted(value, 60) || 'Someone';

/** A page that opens the right place in the app, or in the browser. */
export const openLink = (where: string) => `${SITE}/open/#${where}`;

export interface Section {
  heading: string;
  text?: string;
  /** Somebody else's words, shown as theirs. */
  quote?: string;
  button: string;
  href: string;
}

export interface Email {
  to: string;
  subject: string;
  /** The line mail apps show after the subject. */
  preview: string;
  title?: string;
  sections: Section[];
  why: string;
  /** From email_preferences: what its unsubscribe link reaches. */
  token: string;
}

export function render(email: Email): { html: string; text: string } {
  const settings = `${SITE}/email/#${email.token}`;
  const section = (s: Section, last: boolean) => `
<tr><td style="padding:${email.title ? '20px' : '28px'} 28px ${last ? '28px' : '20px'};${last ? '' : 'border-bottom:1px solid #E2E8F0;'}">
<p style="margin:0;font-size:${email.title ? '18px' : '23px'};line-height:1.3;font-weight:700;color:#0B1220;">${esc(s.heading)}</p>
${s.text ? `<p style="margin:8px 0 0;font-size:16px;line-height:1.5;color:#475569;">${esc(s.text)}</p>` : ''}
${s.quote ? `<p style="margin:14px 0 0;padding:12px 16px;background:#F1F5F9;border-radius:14px;font-size:16px;line-height:1.5;color:#0B1220;">${esc(s.quote)}</p>` : ''}
<p style="margin:20px 0 0;"><a href="${esc(s.href)}" style="display:inline-block;background:#22D3EE;color:#0B1220;font-size:16px;font-weight:700;text-decoration:none;padding:13px 24px;border-radius:999px;">${esc(s.button)}</a></p>
</td></tr>`;

  const html = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>${esc(email.subject)}</title></head>
<body style="margin:0;padding:0;background:#EEF3F7;font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;">
<div style="display:none;max-height:0;overflow:hidden;">${esc(email.preview)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#EEF3F7;"><tr><td align="center" style="padding:28px 16px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;">
<tr><td style="background:#0A1B2E;border-radius:18px 18px 0 0;padding:18px 28px;font-size:19px;font-weight:800;"><a href="${SITE}" style="color:#ffffff;text-decoration:none;">Roam<span style="color:#22D3EE;">squad</span></a></td></tr>
<tr><td style="background:#ffffff;border-radius:0 0 18px 18px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">
${email.title ? `<tr><td style="padding:28px 28px 4px;font-size:23px;line-height:1.3;font-weight:700;color:#0B1220;">${esc(email.title)}</td></tr>` : ''}
${email.sections.map((s, i) => section(s, i === email.sections.length - 1)).join('')}
</table></td></tr>
<tr><td style="padding:20px 28px;font-size:13px;line-height:1.6;color:#64748B;">${esc(email.why)}<br><a href="${settings}" style="color:#475569;">Choose which emails you get, or unsubscribe</a></td></tr>
</table></td></tr></table></body></html>`;

  const text = [
    ...(email.title ? [email.title, ''] : []),
    ...email.sections.flatMap((s) => [
      s.heading,
      ...(s.text ? [s.text] : []),
      ...(s.quote ? [`"${s.quote}"`] : []),
      `${s.button}: ${s.href}`,
      '',
    ]),
    email.why,
    `Choose which emails you get, or unsubscribe: ${settings}`,
  ].join('\n');

  return { html, text };
}

/** Sends one email. Throws with a reason, never with the address. */
export async function send(email: Email, key: string): Promise<void> {
  const unsubscribe = `${Deno.env.get('SUPABASE_URL')}/functions/v1/email-unsubscribe?t=${email.token}`;
  const response = await fetch(
    Deno.env.get('RESEND_API_URL') ?? 'https://api.resend.com/emails',
    {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${Deno.env.get('RESEND_API_KEY') ?? ''}`,
        'Content-Type': 'application/json',
        // Resend drops a repeat of the same key, so a retry cannot send twice.
        'Idempotency-Key': key,
      },
      body: JSON.stringify({
        from: FROM,
        to: email.to,
        subject: email.subject,
        ...render(email),
        // Gives mail apps their own Unsubscribe button, which Gmail expects.
        headers: {
          'List-Unsubscribe': `<${unsubscribe}>`,
          'List-Unsubscribe-Post': 'List-Unsubscribe=One-Click',
        },
      }),
      signal: AbortSignal.timeout(10_000),
    },
  );
  if (!response.ok) {
    const reason = ((await response.json().catch(() => null)) as any)?.name ?? '';
    throw new Error(`Email provider ${response.status} ${reason}`.trim());
  }
}
