import * as Linking from 'expo-linking';

/**
 * Trip invite links: roammate://invite/<code>.
 *
 * The code is the whole credential, so it is long, random, and only ever
 * stored hashed on the server (migration 27). Here it is only routed: the
 * link is parsed, and whoever is listening (the navigator, when signed in)
 * previews the trip and asks before redeeming. Auth links are handled
 * separately in authLinks.ts; a URL is one or the other, never both.
 */

type InviteLinkListener = (code: string) => void;

const listeners = new Set<InviteLinkListener>();

export function subscribeInviteLinks(listener: InviteLinkListener): () => void {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
}

/** Returns the code when the URL is an invite link, null otherwise. */
export function inviteCodeFromUrl(url: string): string | null {
  const match = /invite\/([A-Za-z0-9_-]{16,})/.exec(url);
  return match?.[1] ?? null;
}

/** Routes an inbound URL to invite listeners. Returns true when it was one. */
export function handleInviteLink(url: string): boolean {
  const code = inviteCodeFromUrl(url);
  if (!code) return false;
  for (const listener of listeners) listener(code);
  return true;
}

/** The link that opened the app, if it was an invite link. */
export async function consumeInitialInviteLink(): Promise<void> {
  const url = await Linking.getInitialURL();
  if (url) handleInviteLink(url);
}
