import { supabase } from '@/lib/supabase';

/**
 * Product analytics.
 *
 * Deliberately narrow: an event name and a few counts or identifiers. Never
 * message contents, names, phone numbers or anything a traveler wrote — an
 * analytics table is the easiest place to accidentally build a second copy of
 * everything private, and it is write-only for travelers so nobody can read
 * it back from the app either.
 *
 * Tracking never throws and never blocks: a failed insert must not interrupt a
 * swipe, and a missing measurement is not worth an error in someone's face.
 */

export const EVENTS = {
  onboardingStarted: 'onboarding_started',
  onboardingStep: 'onboarding_step',
  onboardingCompleted: 'onboarding_completed',
  phoneCodeSent: 'phone_code_sent',
  phoneVerified: 'phone_verified',
  deckViewed: 'deck_viewed',
  swipe: 'swipe',
  matched: 'matched',
  rosterOpened: 'trip_roster_opened',
  tripJoined: 'trip_joined',
  tripInviteProposed: 'trip_invite_proposed',
  tripVoteCast: 'trip_vote_cast',
  tripLeft: 'trip_left',
  tripMemberRemoved: 'trip_member_removed',
  messageSent: 'message_sent',
  expenseAdded: 'expense_added',
  filtersApplied: 'filters_applied',
  paywallShown: 'paywall_shown',
  paywallDismissed: 'paywall_dismissed',
  reportFiled: 'report_filed',
  blockCreated: 'block_created',
} as const;

export type EventName = (typeof EVENTS)[keyof typeof EVENTS];

/** Values small enough to be safe: counts, flags, ids and short enums. */
type PropValue = string | number | boolean | null;

export function track(
  name: EventName,
  props: Record<string, PropValue> = {},
  userId?: string | null,
): void {
  // Fire and forget. Awaiting this would put the network in front of the
  // interaction it is measuring.
  void (async () => {
    try {
      const profileId = userId ?? (await supabase.auth.getSession()).data.session?.user.id;
      if (!profileId) return;

      await supabase.from('analytics_events').insert({
        profile_id: profileId,
        name,
        props,
      });
    } catch (error) {
      if (__DEV__) console.info('[analytics] dropped', name, error);
    }
  })();
}
