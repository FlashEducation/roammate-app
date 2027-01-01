// The email half of a notification (migration 37).
//
// The database decides who is due one and marks it claimed; this words it and
// sends it. One email per person, whatever is waiting for them.
//
// deno-lint-ignore-file no-explicit-any
import { type Email, label, openLink, quoted, type Section, send } from '../_shared/email.ts';

/** Resend allows a couple of requests a second. */
const GAP_MS = 600;

export interface Item {
  id: number;
  kind: 'MATCH' | 'MESSAGE' | 'TRIP_MESSAGE' | 'TRIP_INVITE' | 'TRIP_INVITE_SETTLED';
  title: string;
  body: string;
  data: Record<string, string>;
}

interface Claimed {
  recipient_id: string;
  email: string;
  name: string;
  token: string;
  items: Item[];
}

/** One section per chat, however many messages it got; one per anything else. */
export function sectionsFor(items: Item[]): Section[] {
  const groups = new Map<string, Item[]>();
  for (const item of items) {
    const chat = item.kind === 'MESSAGE' || item.kind === 'TRIP_MESSAGE';
    const key = chat ? `${item.data.matchId ?? item.data.groupId}` : `#${item.id}`;
    groups.set(key, [...(groups.get(key) ?? []), item]);
  }

  return [...groups.values()].map((group): Section => {
    const item = group[group.length - 1];
    const name = label(item.title);
    const count = group.length;

    switch (item.kind) {
      case 'MESSAGE':
        return {
          heading:
            count === 1 ? `${name} sent you a message` : `${name} sent you ${count} messages`,
          quote: quoted(item.body),
          button: 'Reply',
          href: openLink(`chat/${item.data.matchId}`),
        };
      case 'TRIP_MESSAGE':
        return {
          heading: count === 1 ? `New message in ${name}` : `${count} new messages in ${name}`,
          quote: quoted(item.body),
          button: 'Open the trip chat',
          href: openLink(`trip/${item.data.groupId}`),
        };
      case 'TRIP_INVITE':
        return {
          heading: `Someone wants to join ${name}`,
          text: quoted(item.body, 200),
          button: 'See who it is',
          href: openLink('votes'),
        };
      case 'TRIP_INVITE_SETTLED':
        return {
          heading: `An update on ${name}`,
          text: quoted(item.body, 200),
          button: 'Open Roamsquad',
          href: openLink('trips'),
        };
      default:
        return {
          heading: 'You have a new match',
          text: quoted(item.body, 200),
          button: 'Say hello',
          href: openLink(item.data.matchId ? `chat/${item.data.matchId}` : 'messages'),
        };
    }
  });
}

export function emailFor(claimed: Claimed): Email {
  const sections = sectionsFor(claimed.items);
  const first = sections[0];
  const one = sections.length === 1;
  return {
    to: claimed.email,
    subject: one ? first.heading : `${first.heading}, and ${sections.length - 1} more`,
    preview: one
      ? (first.quote ?? first.text ?? '')
      : sections
          .slice(1)
          .map((s) => s.heading)
          .join(' · '),
    title: one ? undefined : 'Here’s what’s new',
    sections,
    why: 'You’re getting this because you have a Roamsquad account.',
    token: claimed.token,
  };
}

export async function sendDueEmails(admin: any): Promise<Record<string, unknown>> {
  if (!Deno.env.get('RESEND_API_KEY')) return { emails: 'not configured' };

  const { data, error } = await admin.rpc('claim_notification_emails');
  if (error) return { emails: error.message };

  let sent = 0;
  const problems: string[] = [];
  for (const claimed of (data ?? []) as Claimed[]) {
    if (sent + problems.length > 0) await new Promise((done) => setTimeout(done, GAP_MS));
    const ids = claimed.items.map((item) => item.id);
    let state = 'SENT';
    try {
      await send(emailFor(claimed), `notify-${ids.join('-')}`.slice(0, 250));
      sent += 1;
    } catch (cause) {
      // Due again, until it is two days old (claim_notification_emails).
      state = 'DUE';
      problems.push(cause instanceof Error ? cause.message : 'unknown');
    }
    await admin.from('notification_queue').update({ email_state: state }).in('id', ids);
  }
  return { emails: sent, email_problems: problems };
}
