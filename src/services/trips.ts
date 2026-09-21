import { DEFAULT_CURRENCY } from '@/constants/config';
import { supabase } from '@/lib/supabase';
import type {
  MyJoinRequestRow,
  MyTripRow,
  ProfileRow,
  RosterMemberRow,
  TripBalanceRow,
  TripExpenseRow,
  TripInviteRow,
  TripInviteStatus,
  TripMemberRow,
} from '@/types/database';

/**
 * Trips a traveler has joined.
 *
 * A GROUP profile is the trip, and `trip_members` records who joined it. The
 * roster and the thread are the reason a matched group stays in RoamSquad
 * instead of moving to WhatsApp the day it forms.
 */
export async function listMyTrips(): Promise<MyTripRow[]> {
  const { data, error } = await supabase.rpc('list_my_trips');
  if (error) throw error;
  return data ?? [];
}

/** Everyone on the trip, organizer first. Members only. */
export async function listTripMembers(groupId: string): Promise<TripMemberRow[]> {
  const { data, error } = await supabase.rpc('list_trip_members', { p_group_id: groupId });
  if (error) throw error;
  return data ?? [];
}

/**
 * Who is on a trip, for someone deciding whether to join it.
 *
 * Needs no membership — that is the point: the decision a solo traveler is
 * making is whether to travel with these people. It carries only the public
 * profile fields the Travel Buddies deck already shows, and honors blocks in
 * both directions so the roster cannot be used to get around one.
 */
export async function tripRosterPreview(groupId: string): Promise<RosterMemberRow[]> {
  const { data, error } = await supabase.rpc('trip_roster_preview', { p_group_id: groupId });
  if (error) throw error;
  return data ?? [];
}

/** The trip's own profile row — title, dates, destinations, spots. */
export async function getTrip(groupId: string) {
  const { data, error } = await supabase
    .from('profiles')
    .select('*')
    .eq('id', groupId)
    .maybeSingle();

  if (error) throw error;
  return data;
}

/**
 * Remove someone from a trip.
 *
 * Same call as leaving — the difference is who is allowed to make it, which
 * the database decides: a member may remove themselves, and an organizer may
 * remove anyone from their own trip. It is the organizer's only moderation
 * tool short of blocking.
 */
export async function removeTripMember(groupId: string, memberId: string): Promise<void> {
  const { error } = await supabase
    .from('trip_members')
    .delete()
    .eq('group_id', groupId)
    .eq('member_id', memberId);

  if (error) throw error;
}

/**
 * Leave a trip.
 *
 * Only removes membership. The match and its 1:1 thread with the organizer are
 * separate, so leaving a trip is not the same as unmatching.
 */
export async function leaveTrip(groupId: string, memberId: string): Promise<void> {
  const { error } = await supabase
    .from('trip_members')
    .delete()
    .eq('group_id', groupId)
    .eq('member_id', memberId);

  if (error) throw error;
}

/**
 * Shared costs.
 *
 * Amounts are minor units throughout — a travel ledger is exactly where float
 * rounding shows up, so cents never become a decimal on the way in or out.
 */
export async function listTripExpenses(groupId: string): Promise<TripExpenseRow[]> {
  const { data, error } = await supabase
    .from('trip_expenses')
    .select('*')
    .eq('group_id', groupId)
    .order('created_at', { ascending: false });

  if (error) throw error;
  return data ?? [];
}

export async function tripBalances(groupId: string): Promise<TripBalanceRow[]> {
  const { data, error } = await supabase.rpc('trip_balances', { p_group_id: groupId });
  if (error) throw error;
  return data ?? [];
}

export async function addTripExpense(params: {
  groupId: string;
  description: string;
  amountCents: number;
  debtorIds: string[];
  currency?: string;
}): Promise<string> {
  const { data, error } = await supabase.rpc('add_trip_expense', {
    p_group_id: params.groupId,
    p_description: params.description.trim(),
    p_amount_cents: params.amountCents,
    p_debtor_ids: params.debtorIds,
    p_currency: params.currency ?? DEFAULT_CURRENCY,
  });

  if (error) throw error;
  return data as string;
}

/**
 * Travelers this viewer is being asked to vote on.
 *
 * A trip's invite only becomes the group's like when everybody already aboard
 * agrees, so these are decisions waiting on the person asking.
 */
export async function listTripInvites(): Promise<TripInviteRow[]> {
  const { data, error } = await supabase.rpc('list_trip_invites');
  if (error) throw error;
  return (data ?? []) as TripInviteRow[];
}

/** Casts this viewer's vote. Returns where the invite stands afterwards. */
export async function voteOnTripInvite(
  inviteId: string,
  approve: boolean,
): Promise<TripInviteStatus> {
  const { data, error } = await supabase.rpc('vote_on_trip_invite', {
    p_invite_id: inviteId,
    p_approve: approve,
  });
  if (error) throw error;
  return (data ?? 'PENDING') as TripInviteStatus;
}

/**
 * Withdraws a proposal the organizer made.
 *
 * Only the trip can do this, and only while the vote is still open — a
 * settled one stays on the record.
 */
export async function cancelTripInvite(inviteId: string): Promise<void> {
  const { error } = await supabase.rpc('cancel_trip_invite', { p_invite_id: inviteId });
  if (error) throw error;
}

/**
 * Requests this traveler raised to join trips that vet their joiners.
 *
 * Only their own asking — a proposal a trip made about them stays private
 * until the trip has decided.
 */
export async function myJoinRequests(): Promise<MyJoinRequestRow[]> {
  const { data, error } = await supabase.rpc('my_join_requests');
  if (error) throw error;
  return (data ?? []) as MyJoinRequestRow[];
}

/** Takes back a request, and the like with it. */
export async function withdrawJoinRequest(groupId: string): Promise<void> {
  const { error } = await supabase.rpc('withdraw_join_request', { p_group_id: groupId });
  if (error) throw error;
}

/**
 * Appoint or stand down a Navigator.
 *
 * Only the organizer may call this. A Navigator settles a join request on
 * their own, so letting Navigators appoint each other would make the roster
 * capturable — a few people who agree could promote each other and then admit
 * whoever they liked.
 */
export async function setTripMemberRole(
  groupId: string,
  memberId: string,
  navigator: boolean,
): Promise<void> {
  const { error } = await supabase.rpc('set_trip_member_role', {
    p_group_id: groupId,
    p_member_id: memberId,
    p_navigator: navigator,
  });
  if (error) throw error;
}

/**
 * Start a trip.
 *
 * A trip is not an account: it belongs to the traveller who runs it, so one
 * person can run several and still have their own profile. Returns the new
 * trip's id, which is what the deck, the roster and the group chat key off.
 */
export async function createTrip(input: {
  title: string;
  destinations?: string[];
  capacity?: number | null;
  startDate?: string | null;
  endDate?: string | null;
  approvalsRequired?: number;
}): Promise<string> {
  const { data, error } = await supabase.rpc('create_trip', {
    p_title: input.title,
    p_destinations: input.destinations ?? [],
    p_capacity: input.capacity ?? null,
    p_start_date: input.startDate ?? null,
    p_end_date: input.endDate ?? null,
    p_approvals: input.approvalsRequired ?? 1,
  });
  if (error) throw error;
  return data as string;
}

/** The trips this traveller runs, which is now a list rather than an account. */
export async function tripsIOrganize(): Promise<ProfileRow[]> {
  const { data, error } = await supabase.rpc('trips_i_organize');
  if (error) throw error;
  return data ?? [];
}

/** Somebody the organizer could invite: matched, not aboard, not already asked. */
export type InvitableMatch = { id: string; full_name: string | null; avatar_url: string | null };

export async function invitableMatches(groupId: string): Promise<InvitableMatch[]> {
  const { data, error } = await supabase.rpc('invitable_matches', { p_group_id: groupId });
  if (error) throw error;
  return data ?? [];
}

/**
 * Invite somebody you have matched with.
 *
 * Restricted to matches on purpose: an invitation from a stranger is just a
 * message from a stranger, and "add anyone by id" is how an app becomes a way
 * to pester people. A match already means both sides said yes.
 *
 * This creates the same proposal a trip's right swipe would, so the crew still
 * votes under the trip's bar — being invited is not being waved through.
 */
export async function inviteToTrip(groupId: string, soloId: string): Promise<void> {
  const { error } = await supabase.rpc('invite_to_trip', {
    p_group_id: groupId,
    p_solo_id: soloId,
  });
  if (error) throw error;
}

/**
 * Invite somebody who is not on RoamSquad yet.
 *
 * Records the invitation and mints its token. Delivery needs an email
 * provider, which this project does not have wired in yet — so the row exists
 * and can be accepted, but nothing is sent until one is.
 */
export async function inviteToTripByEmail(groupId: string, email: string): Promise<void> {
  const { error } = await supabase.rpc('invite_to_trip_by_email', {
    p_group_id: groupId,
    p_email: email,
  });
  if (error) throw error;
}

/** Redeem an emailed invitation. Returns the trip joined. */
export async function acceptTripEmailInvite(token: string): Promise<string> {
  const { data, error } = await supabase.rpc('accept_trip_email_invite', { p_token: token });
  if (error) throw error;
  return data as string;
}
