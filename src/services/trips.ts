import { DEFAULT_CURRENCY } from '@/constants/config';
import { supabase } from '@/lib/supabase';
import type {
  DiscoverTripRow,
  MyJoinRequestRow,
  MyTripInviteRow,
  MyTripRow,
  RosterMemberRow,
  TripBalanceRow,
  TripDetailRow,
  TripExpenseRow,
  TripInviteLinkPreviewRow,
  TripInviteLinkRow,
  TripInviteRow,
  TripInviteStatus,
  TripJoinResult,
  TripMemberRow,
  TripPersonalInviteRow,
} from '@/types/database';

/**
 * Trips a traveler has joined.
 *
 * A GROUP profile is the trip, and `trip_members` records who joined it. The
 * roster and the thread are the reason a matched group stays in Roamsquad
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
 * Organizing (migration 26).
 *
 * A trip is its own row now, owned by whoever organizes it. Any traveler,
 * solo profile included, can run as many trips as they like without giving
 * up their own profile, and be a member of other trips at the same time.
 */
export interface TripFormValues {
  title: string;
  destinations: string[];
  travelStyles: string[];
  budgetRange: string | null;
  startDate: string | null;
  endDate: string | null;
  capacity: number | null;
  vetNewJoiners: boolean;
  avatarUrl: string | null;
}

export async function createTrip(values: TripFormValues): Promise<string> {
  const { data, error } = await supabase.rpc('create_trip', {
    p_title: values.title,
    p_destinations: values.destinations,
    p_travel_styles: values.travelStyles,
    p_budget_range: values.budgetRange,
    p_start_date: values.startDate,
    p_end_date: values.endDate,
    p_capacity: values.capacity,
    p_vet_new_joiners: values.vetNewJoiners,
    p_avatar_url: values.avatarUrl,
  });
  if (error) throw error;
  return data as string;
}

export async function updateTrip(tripId: string, values: TripFormValues): Promise<void> {
  const { error } = await supabase.rpc('update_trip', {
    p_trip_id: tripId,
    p_title: values.title,
    p_destinations: values.destinations,
    p_travel_styles: values.travelStyles,
    p_budget_range: values.budgetRange,
    p_start_date: values.startDate,
    p_end_date: values.endDate,
    p_capacity: values.capacity,
    p_vet_new_joiners: values.vetNewJoiners,
    p_avatar_url: values.avatarUrl,
  });
  if (error) throw error;
}

/** One trip in full, from the trips table rather than a profile mirror. */
export async function getTripDetail(tripId: string): Promise<TripDetailRow | null> {
  const { data, error } = await supabase.rpc('get_trip', { p_trip_id: tripId });
  if (error) throw error;
  return data?.[0] ?? null;
}

/** Trips this traveler could join, legacy group trips and new trips together. */
export async function discoverTrips(params?: {
  limit?: number;
  offset?: number;
}): Promise<DiscoverTripRow[]> {
  const { data, error } = await supabase.rpc('discover_trips', {
    p_limit: params?.limit ?? 20,
    p_offset: params?.offset ?? 0,
  });
  if (error) throw error;
  return data ?? [];
}

/**
 * Joins a trip that is not a profile. The database applies the swipe rules:
 * a vetting trip turns this into a vote (PENDING_VOTE), a full trip refuses,
 * a trip that already voted this traveler down answers NOT_JOINED.
 */
export async function joinTrip(tripId: string): Promise<TripJoinResult> {
  const { data, error } = await supabase.rpc('join_trip', { p_trip_id: tripId });
  if (error) throw error;
  return data?.[0] ?? { status: 'NOT_JOINED', match_id: null };
}

/** Passes on a trip that is not a profile, so discovery stops offering it. */
export async function passTrip(tripId: string): Promise<void> {
  const { error } = await supabase.rpc('pass_trip', { p_trip_id: tripId });
  if (error) throw error;
}

/**
 * Invitations (migration 27).
 *
 * A personal invitation names one traveler; an invite link carries a code
 * whose hash is all the database keeps. Both run through the same consent,
 * vetting, capacity and block rules as joining.
 */
export async function inviteToTrip(
  tripId: string,
  inviteeId: string,
  message?: string,
): Promise<string> {
  const { data, error } = await supabase.rpc('invite_to_trip', {
    p_trip_id: tripId,
    p_invitee_id: inviteeId,
    p_message: message ?? null,
  });
  if (error) throw error;
  return data as string;
}

/** Invitations addressed to this traveler, pending first. */
export async function myTripInvites(): Promise<MyTripInviteRow[]> {
  const { data, error } = await supabase.rpc('my_trip_invites');
  if (error) throw error;
  return data ?? [];
}

/**
 * Answers an invitation. Returns JOINED, PENDING_VOTE (a vetting trip still
 * has to agree), NOT_JOINED or DECLINED.
 */
export async function respondToTripInvite(inviteId: string, accept: boolean): Promise<string> {
  const { data, error } = await supabase.rpc('respond_to_trip_invite', {
    p_invite_id: inviteId,
    p_accept: accept,
  });
  if (error) throw error;
  return (data as string) ?? 'DECLINED';
}

/** The organizer takes back an invitation that is still pending. */
export async function revokeTripInvite(inviteId: string): Promise<void> {
  const { error } = await supabase.rpc('revoke_trip_invite', { p_invite_id: inviteId });
  if (error) throw error;
}

/** Invitations the organizer of this trip has sent, pending first. */
export async function listTripPersonalInvites(
  tripId: string,
): Promise<TripPersonalInviteRow[]> {
  const { data, error } = await supabase.rpc('list_trip_personal_invites', {
    p_trip_id: tripId,
  });
  if (error) throw error;
  return data ?? [];
}

/**
 * Creates an invite link. The raw code comes back exactly once, here; the
 * database keeps only its hash, so this is the organizer's one chance to
 * copy or share it.
 */
export async function createTripInviteLink(
  tripId: string,
  maxUses?: number | null,
): Promise<{ linkId: string; code: string; expiresAt: string }> {
  const { data, error } = await supabase.rpc('create_trip_invite_link', {
    p_trip_id: tripId,
    p_max_uses: maxUses ?? null,
  });
  if (error) throw error;
  const row = data?.[0];
  if (!row) throw new Error('Could not create an invite link.');
  return { linkId: row.link_id, code: row.code, expiresAt: row.expires_at };
}

/** The trip's invite links. Codes are not recoverable, by design. */
export async function listTripInviteLinks(tripId: string): Promise<TripInviteLinkRow[]> {
  const { data, error } = await supabase.rpc('list_trip_invite_links', { p_trip_id: tripId });
  if (error) throw error;
  return data ?? [];
}

export async function revokeTripInviteLink(linkId: string): Promise<void> {
  const { error } = await supabase.rpc('revoke_trip_invite_link', { p_link_id: linkId });
  if (error) throw error;
}

/** What a code points at, or null when it is not valid anymore. */
export async function previewTripInviteLink(
  code: string,
): Promise<TripInviteLinkPreviewRow | null> {
  const { data, error } = await supabase.rpc('preview_trip_invite_link', { p_code: code });
  if (error) throw error;
  return data?.[0] ?? null;
}

/** Redeems a code: the same rules as asking to join, with the code as the introduction. */
export async function redeemTripInviteLink(
  code: string,
): Promise<{ status: string; matchId: string | null; tripId: string }> {
  const { data, error } = await supabase.rpc('redeem_trip_invite_link', { p_code: code });
  if (error) throw error;
  const row = data?.[0];
  if (!row) throw new Error('That invite link is not valid anymore');
  return { status: row.status, matchId: row.match_id, tripId: row.trip_id };
}
