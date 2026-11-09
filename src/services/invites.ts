import AsyncStorage from '@react-native-async-storage/async-storage';
import * as Linking from 'expo-linking';

import { supabase } from '@/lib/supabase';

/**
 * Emailed invitations, and the link that carries one.
 *
 * A trip's crew can be assembled two ways: from travelers the organizer has
 * matched with, or by email. The second is the one a group that already
 * exists needs — four friends who decided to go to Lisbon have no reason to
 * have swiped on each other — and it arrives as a link to somebody who may
 * not have the app, may not have an account, and has no idea what RoamSquad
 * is.
 *
 * So the token has to survive install, sign-up, the phone gate and
 * onboarding before it can be redeemed. It is parked here until there is a
 * session to redeem it with.
 */

const PENDING_KEY = 'roammate.pendingInviteToken.v1';

/**
 * A token is a credential, but a short-lived one that is already sitting in
 * the recipient's mailbox, and it buys nothing except joining the trip it
 * names. AsyncStorage keeps it readable across the sign-up detour on devices
 * where SecureStore is unavailable — which includes the simulator this is
 * tested on. It is cleared the moment it is used.
 */
export async function rememberPendingInvite(token: string): Promise<void> {
  try {
    await AsyncStorage.setItem(PENDING_KEY, token);
  } catch {
    // Storage being unavailable costs the traveler a tap on the link again,
    // which is better than failing the deep link outright.
  }
}

export async function takePendingInvite(): Promise<string | null> {
  try {
    const token = await AsyncStorage.getItem(PENDING_KEY);
    return token && token.trim() ? token : null;
  } catch {
    return null;
  }
}

export async function clearPendingInvite(): Promise<void> {
  try {
    await AsyncStorage.removeItem(PENDING_KEY);
  } catch {
    // Worst case the screen opens once more and the RPC says it is used.
  }
}

/**
 * Pulls the token out of whatever shape the link arrived in.
 *
 * Both of these have to work, because which one the device chooses is not up
 * to us: a universal link from the email itself
 * (`https://roamsquad.app/invite/<token>`) and the custom scheme
 * (`roammate://invite/<token>`) that a QR code or a hand-pasted link uses.
 * A `?token=` query is accepted too, since that is what an email client that
 * rewrites links for tracking tends to leave behind.
 */
export function inviteTokenFromUrl(url: string | null | undefined): string | null {
  if (!url) return null;

  try {
    const parsed = Linking.parse(url);
    const queryToken = parsed.queryParams?.token;
    if (typeof queryToken === 'string' && queryToken.trim()) return queryToken.trim();

    const path = (parsed.path ?? '').replace(/^\/+|\/+$/g, '');
    const segments = path.split('/').filter(Boolean);
    const at = segments.indexOf('invite');
    const afterInvite = at >= 0 ? segments[at + 1] : undefined;
    if (afterInvite) return afterInvite;

    // `roammate://invite/<token>` parses with "invite" as the host on some
    // platforms, leaving the token alone in the path.
    const firstSegment = segments[0];
    if (parsed.hostname === 'invite' && firstSegment) return firstSegment;
  } catch {
    return null;
  }

  return null;
}

export interface InvitePreview {
  tripTitle: string;
  invitedBy: string;
  status: 'PENDING' | 'ACCEPTED' | 'REVOKED' | 'EXPIRED';
  expiresAt: string;
}

/**
 * What the invitation is, before being asked to sign up for it.
 *
 * Readable without a session on purpose. Being told "create an account to see
 * what this is" is how a genuine invitation reads like a phishing attempt.
 */
export async function peekInvite(token: string): Promise<InvitePreview | null> {
  const { data, error } = await supabase.rpc('peek_trip_email_invite', { p_token: token });
  if (error) throw error;

  const row = Array.isArray(data) ? data[0] : null;
  if (!row) return null;

  return {
    tripTitle: row.trip_title,
    invitedBy: row.invited_by,
    status: row.status,
    expiresAt: row.expires_at,
  };
}

/** Redeems the invitation. Returns the trip joined. */
export async function acceptInvite(token: string): Promise<string> {
  const { data, error } = await supabase.rpc('accept_trip_email_invite', { p_token: token });
  if (error) throw error;
  await clearPendingInvite();
  return data as string;
}
