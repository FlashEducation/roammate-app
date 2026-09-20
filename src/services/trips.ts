import { supabase } from '@/lib/supabase';
import type { MyTripRow, TripMemberRow } from '@/types/database';

/**
 * Trips a traveller has joined.
 *
 * A GROUP profile is the trip, and `trip_members` records who joined it. The
 * roster and the thread are the reason a matched group stays in RoamMate
 * instead of moving to WhatsApp the day it forms.
 */
export async function listMyTrips(): Promise<MyTripRow[]> {
  const { data, error } = await supabase.rpc('list_my_trips');
  if (error) throw error;
  return data ?? [];
}

/** Everyone on the trip, organiser first. Members only. */
export async function listTripMembers(groupId: string): Promise<TripMemberRow[]> {
  const { data, error } = await supabase.rpc('list_trip_members', { p_group_id: groupId });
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
 * Leave a trip.
 *
 * Only removes membership. The match and its 1:1 thread with the organiser are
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
