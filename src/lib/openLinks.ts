import * as Linking from 'expo-linking';

import { clearWebUrl, isWeb } from '@/lib/webUrl';
import type { NotificationTarget } from '@/services/notifications';

/**
 * Links in Roamsquad's emails: <app>/#open/chat/<id>, or roammate://open/chat/<id>.
 *
 * They go through docs/open, which offers the iPhone app where there is one.
 * Like an invite link, one opened before anybody is signed in waits until the
 * navigator is there to follow it.
 */
type OpenLinkListener = (target: NotificationTarget) => void;

let listener: OpenLinkListener | null = null;
let waiting: NotificationTarget | null = null;

/** Signing in with Google reloads the page, so a browser keeps it here. */
const WAITING_KEY = 'roammate.open';

const ID = '([0-9a-f-]{36})';

export function targetFromUrl(url: string): NotificationTarget | null {
  const id = new RegExp(`open/(chat|trip)/${ID}`, 'i').exec(url);
  if (id?.[1] && id[2]) {
    return id[1].toLowerCase() === 'chat'
      ? { screen: 'Chat', matchId: id[2] }
      : { screen: 'Trip', groupId: id[2] };
  }
  switch (/open\/(votes|trips|messages|emails)\b/.exec(url)?.[1]) {
    case 'votes':
      return { screen: 'TripVotes' };
    case 'trips':
      return { screen: 'Trips' };
    case 'messages':
      return { screen: 'Matches' };
    case 'emails':
      return { screen: 'EmailSettings' };
    default:
      return null;
  }
}

/** Follows the URL if it is one of these. Returns true when it was. */
export function handleOpenLink(url: string): boolean {
  if (!/^roammate:\/\/\/?open\/|#open\//.test(url)) return false;
  const target = targetFromUrl(url);
  if (isWeb) clearWebUrl();
  if (!target) return true;
  if (listener) {
    listener(target);
  } else {
    waiting = target;
    if (isWeb) window.sessionStorage.setItem(WAITING_KEY, url);
  }
  return true;
}

export function subscribeOpenLinks(next: OpenLinkListener): () => void {
  listener = next;
  if (isWeb) {
    const kept = window.sessionStorage.getItem(WAITING_KEY);
    window.sessionStorage.removeItem(WAITING_KEY);
    if (!waiting && kept) waiting = targetFromUrl(kept);
  }
  // On the next tick: whoever subscribes does so just before the screens these
  // links lead to are there to open.
  const follow = setTimeout(() => {
    if (!waiting) return;
    const target = waiting;
    waiting = null;
    next(target);
  }, 0);
  return () => {
    clearTimeout(follow);
    if (listener === next) listener = null;
  };
}

/** The link that opened the app, if it was one of these. */
export async function consumeInitialOpenLink(): Promise<void> {
  const url = await Linking.getInitialURL();
  if (url) handleOpenLink(url);
}
