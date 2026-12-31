import * as Linking from 'expo-linking';

import { INVITE_PAGE_URL } from '@/constants/config';
import { clearWebUrl, isWeb } from '@/lib/webUrl';

/**
 * Trip invite links: roammate://invite/<code>.
 *
 * What gets shared is a web page (docs/invite.html) that opens that link, since
 * messaging apps do not make custom schemes tappable and somebody without the
 * app needs to land somewhere.
 *
 * The code is the whole credential, so it is long, random, and only ever
 * stored hashed on the server (migration 27). Here it is only routed: the
 * link is parsed, and whoever is listening (the navigator, when signed in)
 * previews the trip and asks before redeeming. Auth links are handled
 * separately in authLinks.ts; a URL is one or the other, never both.
 */

type InviteLinkListener = (code: string) => void;

const listeners = new Set<InviteLinkListener>();

/** A code that arrived before anyone was listening: cold start, or signed out. */
let waitingCode: string | null = null;

/** In a browser, signing in with Google reloads the page, so it is kept there. */
const WAITING_KEY = 'roammate.invite';

/** After the # so the code never reaches the web server's logs. */
export function inviteShareUrl(code: string): string {
  return `${INVITE_PAGE_URL}#${code}`;
}

export function subscribeInviteLinks(listener: InviteLinkListener): () => void {
  listeners.add(listener);
  if (isWeb && !waitingCode) waitingCode = window.sessionStorage.getItem(WAITING_KEY);
  if (isWeb) window.sessionStorage.removeItem(WAITING_KEY);
  if (waitingCode) {
    const code = waitingCode;
    waitingCode = null;
    listener(code);
  }
  return () => {
    listeners.delete(listener);
  };
}

/** Returns the code when the URL is an invite link, null otherwise. */
export function inviteCodeFromUrl(url: string): string | null {
  const match = /invite\/([A-Za-z0-9_-]{16,})/.exec(url);
  return match?.[1] ?? null;
}

/** Hands a code to whoever is listening, or keeps it until somebody is. */
export function openInviteCode(code: string): void {
  if (listeners.size === 0) {
    waitingCode = code;
    if (isWeb) window.sessionStorage.setItem(WAITING_KEY, code);
  }
  for (const listener of listeners) listener(code);
}

/** Routes an inbound URL to invite listeners. Returns true when it was one. */
export function handleInviteLink(url: string): boolean {
  const code = inviteCodeFromUrl(url);
  if (!code) return false;
  clearWebUrl();
  openInviteCode(code);
  return true;
}

/** The link that opened the app, if it was an invite link. */
export async function consumeInitialInviteLink(): Promise<void> {
  const url = await Linking.getInitialURL();
  if (url) handleInviteLink(url);
}
