/**
 * Database types.
 *
 * Mirrors supabase/migrations. Regenerate with:
 *   supabase gen types typescript --project-id <ref> --schema public > src/types/database.ts
 */

export type ProfileType = 'SOLO' | 'GROUP';
export type SwipeDirection = 'LIKE' | 'PASS';
export type ReportReason =
  | 'HARASSMENT'
  | 'SPAM_OR_SCAM'
  | 'INAPPROPRIATE_CONTENT'
  | 'FAKE_PROFILE'
  | 'UNDERAGE'
  | 'OTHER';
export type ReportStatus = 'PENDING' | 'REVIEWED' | 'ACTIONED' | 'DISMISSED';

export type ProfileRow = {
  id: string;
  full_name: string | null;
  avatar_url: string | null;
  /** Extra photos beyond avatar_url, in display order. Max 6. */
  photos: string[];
  bio: string | null;
  age: number | null;
  profile_type: ProfileType;
  /** Counted from the roster: 1 organizer + joined travelers. Not writable. */
  group_size: number | null;
  travel_styles: string[];
  destinations: string[];
  budget_range: string | null;
  is_onboarded: boolean;
  /** Set by the service role when a boost is purchased. */
  boosted_until: string | null;
  /** Mirrored from auth.users by a trigger; the number itself never leaves auth. */
  /** Required of everybody, so it earns no badge. Table stakes, not a signal. */
  phone_verified: boolean;
  /**
   * When an identity provider confirmed this traveler, or null. This is what
   * the verified badge means; it is optional, which is what makes it worth
   * showing. Set by the provider's callback, never by a client.
   */
  id_verified_at: string | null;
  created_at: string;
  updated_at: string;
  trip_title: string | null;
  trip_start_date: string | null;
  trip_end_date: string | null;
  /** Total travelers the trip is for, organizer included. The one an organizer sets. */
  trip_capacity: number | null;
  /** GROUP only. When on, a right swipe becomes a request the trip votes on. */
  /** Vestigial since 31: a trip is always asked. Kept so old rows read. */
  vet_new_joiners: boolean;
  /** GROUP only: yeses a join request needs, clamped to who can answer. */
  approvals_required: number;
  /**
   * GROUP only: the traveler who runs this trip. A trip has no login, so it
   * is reached through its organizer, never by signing in as it.
   */
  organizer_id: string | null;
  /** SOLO only: when this traveler is free. Used to rank the deck by fit. */
  available_from: string | null;
  available_to: string | null;
  /** Counted as trip_capacity - group_size. Not writable. */
  spots_available: number | null;
  /** The joined travelers' photos, in joining order. Not writable. */
  member_avatars: string[];
};

export type ProfileInsert = Partial<Omit<ProfileRow, 'id'>> & { id: string };
export type ProfileUpdate = Partial<Omit<ProfileRow, 'id' | 'created_at'>>;

export type SwipeRow = {
  id: number;
  swiper_id: string;
  target_id: string;
  direction: SwipeDirection;
  created_at: string;
};

export type MatchRow = {
  id: string;
  user1_id: string;
  user2_id: string;
  created_at: string;
};

export type MessageRow = {
  id: string;
  /** Exactly one of match_id / group_id is set. */
  match_id: string | null;
  group_id: string | null;
  /** Null on a join poll: nobody wrote it. */
  sender_id: string | null;
  content: string;
  /** Set when the sender took the message back; content is then empty. */
  deleted_at: string | null;
  /**
   * Set when this row is a join poll rather than something somebody wrote.
   * Render it from `join_poll(invite_id)` so the tally stays live.
   */
  invite_id: string | null;
  created_at: string;
};

export type JoinPollRow = {
  invite_id: string;
  group_id: string;
  solo_id: string;
  solo_name: string | null;
  solo_avatar: string | null;
  status: 'PENDING' | 'APPROVED' | 'DECLINED' | 'EXPIRED' | 'CANCELLED';
  /** Yeses so far from people still aboard. */
  approvals: number;
  /** Yeses needed, already clamped to the people who can answer. */
  bar: number;
  /** This viewer's own answer, or null if they have not voted. */
  my_vote: boolean | null;
  can_vote: boolean;
  is_navigator: boolean;
};

export type TripMemberRole = 'CREW' | 'NAVIGATOR';

export type TripMemberLinkRow = {
  group_id: string;
  member_id: string;
  joined_at: string;
};

export type BlockRow = {
  id: string;
  blocker_id: string;
  blocked_id: string;
  created_at: string;
};

export type ReportRow = {
  id: string;
  reporter_id: string;
  reported_id: string;
  match_id: string | null;
  reason: ReportReason;
  details: string | null;
  /** Set when the report is about one message rather than a person. */
  message_id: string | null;
  /** The message as it read when reported; the original can be deleted. */
  reported_text: string | null;
  status: ReportStatus;
  created_at: string;
};

export type BlockedProfileRow = {
  id: string;
  full_name: string | null;
  avatar_url: string | null;
  blocked_at: string;
};

export type TripMemberRow = {
  id: string;
  full_name: string | null;
  avatar_url: string | null;
  phone_verified: boolean;
  /** Null unless an identity provider confirmed them. */
  id_verified_at: string | null;
  is_organizer: boolean;
  /** Settles join requests alone. The organizer always is one. */
  is_navigator: boolean;
  joined_at: string;
};

export type RosterMemberRow = {
  id: string;
  full_name: string | null;
  avatar_url: string | null;
  photos: string[];
  age: number | null;
  bio: string | null;
  travel_styles: string[];
  destinations: string[];
  phone_verified: boolean;
  /** Null unless an identity provider confirmed them. */
  id_verified_at: string | null;
  is_organizer: boolean;
  /** Settles join requests alone. The organizer always is one. */
  is_navigator: boolean;
  joined_at: string;
};

/** A traveler the trip is deciding on, with everything a swipe would show. */
export type TripInviteRow = {
  /** 'TRIP' when the organizer proposed them, 'SOLO' when they asked to join. */
  initiated_by: 'TRIP' | 'SOLO';
  invite_id: string;
  group_id: string;
  trip_title: string | null;
  solo_id: string;
  full_name: string | null;
  avatar_url: string | null;
  photos: string[];
  age: number | null;
  bio: string | null;
  travel_styles: string[];
  destinations: string[];
  phone_verified: boolean;
  /** Null unless an identity provider confirmed them. */
  id_verified_at: string | null;
  approvals: number;
  required: number;
  /** This viewer's own vote, or null if they have not voted yet. */
  my_vote: boolean | null;
  created_at: string;
  /** When the vote lapses if the trip has not settled it. */
  expires_at: string;
};

export type TripInviteStatus =
  | 'PENDING'
  | 'APPROVED'
  | 'DECLINED'
  | 'EXPIRED'
  | 'CANCELLED';

/** A request this traveler raised to join a trip that vets its joiners. */
export type MyJoinRequestRow = {
  invite_id: string;
  group_id: string;
  trip_title: string | null;
  avatar_url: string | null;
  created_at: string;
  expires_at: string;
};

export type MyTripRow = {
  /** True for the trip this account runs, false for one it joined. */
  is_organizer: boolean;
  group_id: string;
  trip_title: string | null;
  avatar_url: string | null;
  destinations: string[];
  trip_start_date: string | null;
  trip_end_date: string | null;
  member_count: number;
  joined_at: string;
  last_message: string | null;
  last_message_at: string | null;
};

export type TripExpenseRow = {
  id: string;
  group_id: string;
  payer_id: string;
  description: string;
  /** Minor units — $12.50 is 1250. Never a float. */
  amount_cents: number;
  currency: string;
  created_at: string;
};

export type TripBalanceRow = {
  profile_id: string;
  full_name: string | null;
  avatar_url: string | null;
  paid_cents: number;
  owed_cents: number;
  /** Positive: the trip owes them. Negative: they owe the trip. */
  net_cents: number;
};

export type ConversationRow = {
  match_id: string;
  matched_at: string;
  other_id: string;
  other_full_name: string | null;
  other_avatar_url: string | null;
  other_profile_type: ProfileType;
  other_trip_title: string | null;
  last_message: string | null;
  last_message_at: string | null;
  last_message_sender: string | null;
};

export type Database = {
  public: {
    Tables: {
      profiles: {
        Row: ProfileRow;
        Insert: ProfileInsert;
        Update: ProfileUpdate;
        Relationships: [];
      };
      swipes: {
        Row: SwipeRow;
        Insert: Omit<SwipeRow, 'id' | 'created_at'> & { created_at?: string };
        Update: Partial<SwipeRow>;
        Relationships: [];
      };
      matches: {
        Row: MatchRow;
        Insert: Omit<MatchRow, 'id' | 'created_at'> & { id?: string; created_at?: string };
        Update: Partial<MatchRow>;
        Relationships: [];
      };
      messages: {
        Row: MessageRow;
        // invite_id is omitted on everything the app sends: a poll is posted by
        // a database trigger, never by a client.
        Insert: Omit<MessageRow, 'id' | 'created_at' | 'deleted_at' | 'invite_id'> & {
          id?: string;
          created_at?: string;
          deleted_at?: string | null;
          invite_id?: string | null;
        };
        Update: Partial<MessageRow>;
        Relationships: [];
      };
      analytics_events: {
        Row: {
          id: number;
          profile_id: string | null;
          name: string;
          props: Record<string, unknown>;
          created_at: string;
        };
        Insert: {
          profile_id: string | null;
          name: string;
          props?: Record<string, unknown>;
          created_at?: string;
        };
        Update: Partial<{ name: string; props: Record<string, unknown> }>;
        Relationships: [];
      };
      trip_members: {
        Row: TripMemberLinkRow;
        Insert: Omit<TripMemberLinkRow, 'joined_at'> & { joined_at?: string };
        Update: Partial<TripMemberLinkRow>;
        Relationships: [];
      };
      trip_expenses: {
        Row: TripExpenseRow;
        Insert: Omit<TripExpenseRow, 'id' | 'created_at'> & {
          id?: string;
          created_at?: string;
        };
        Update: Partial<TripExpenseRow>;
        Relationships: [];
      };
      push_tokens: {
        Row: {
          token: string;
          profile_id: string;
          platform: 'ios' | 'android';
          created_at: string;
          last_seen_at: string;
        };
        Insert: {
          token: string;
          profile_id: string;
          platform: 'ios' | 'android';
          created_at?: string;
          last_seen_at?: string;
        };
        Update: Partial<{
          token: string;
          profile_id: string;
          platform: 'ios' | 'android';
          last_seen_at: string;
        }>;
        Relationships: [];
      };
      blocks: {
        Row: BlockRow;
        Insert: Omit<BlockRow, 'id' | 'created_at'> & { id?: string; created_at?: string };
        Update: Partial<BlockRow>;
        Relationships: [];
      };
      reports: {
        Row: ReportRow;
        Insert: Omit<ReportRow, 'id' | 'created_at' | 'status'> & {
          id?: string;
          created_at?: string;
          status?: ReportStatus;
        };
        Update: Partial<ReportRow>;
        Relationships: [];
      };
    };
    Views: Record<never, never>;
    Functions: {
      discover_profiles: {
        Args: {
          p_profile_type: ProfileType;
          p_limit?: number;
          p_offset?: number;
          p_destination?: string | null;
          p_start_after?: string | null;
          p_end_before?: string | null;
          p_budgets?: string[] | null;
        };
        Returns: ProfileRow[];
      };
      trip_roster_preview: {
        Args: { p_group_id: string };
        Returns: RosterMemberRow[];
      };
      list_trip_invites: {
        Args: Record<string, never>;
        Returns: TripInviteRow[];
      };
      my_join_requests: {
        Args: Record<string, never>;
        Returns: MyJoinRequestRow[];
      };
      withdraw_join_request: {
        Args: { p_group_id: string };
        Returns: undefined;
      };
      cancel_trip_invite: {
        Args: { p_invite_id: string };
        Returns: undefined;
      };
      vote_on_trip_invite: {
        Args: { p_invite_id: string; p_approve: boolean };
        Returns: TripInviteStatus;
      };
      retract_message: {
        Args: { p_message_id: string };
        Returns: undefined;
      };
      list_trip_members: {
        Args: { p_group_id: string };
        Returns: TripMemberRow[];
      };
      add_trip_expense: {
        Args: {
          p_group_id: string;
          p_description: string;
          p_amount_cents: number;
          p_debtor_ids: string[];
          p_currency?: string;
        };
        Returns: string;
      };
      trip_balances: {
        Args: { p_group_id: string };
        Returns: TripBalanceRow[];
      };
      is_plus: {
        Args: { p_user_id?: string };
        Returns: boolean;
      };
      likes_used_today: {
        Args: { p_user_id?: string };
        Returns: number;
      };
      daily_like_allowance: {
        Args: Record<never, never>;
        Returns: number;
      };
      who_liked_me: {
        Args: Record<never, never>;
        Returns: {
          id: string;
          full_name: string | null;
          avatar_url: string | null;
          profile_type: ProfileType;
          trip_title: string | null;
          phone_verified: boolean;
          liked_at: string;
        }[];
      };
      likes_waiting_count: {
        Args: Record<never, never>;
        Returns: number;
      };
      list_my_trips: {
        Args: Record<never, never>;
        Returns: MyTripRow[];
      };
      list_conversations: {
        Args: Record<never, never>;
        Returns: ConversationRow[];
      };
      list_blocked_profiles: {
        Args: Record<never, never>;
        Returns: BlockedProfileRow[];
      };
      delete_my_account: {
        Args: Record<never, never>;
        Returns: undefined;
      };
      join_poll: {
        Args: { p_invite_id: string };
        Returns: JoinPollRow[];
      };
      swipe_join_poll: {
        Args: { p_invite_id: string; p_right: boolean };
        Returns: JoinPollRow['status'];
      };
      invite_to_trip: {
        Args: { p_group_id: string; p_solo_id: string };
        Returns: string;
      };
      invitable_matches: {
        Args: { p_group_id: string };
        Returns: { id: string; full_name: string | null; avatar_url: string | null }[];
      };
      invite_to_trip_by_email: {
        Args: { p_group_id: string; p_email: string };
        Returns: string;
      };
      accept_trip_email_invite: {
        Args: { p_token: string };
        Returns: string;
      };
      peek_trip_email_invite: {
        Args: { p_token: string };
        Returns: {
          trip_title: string;
          invited_by: string;
          status: 'PENDING' | 'ACCEPTED' | 'REVOKED' | 'EXPIRED';
          expires_at: string;
        }[];
      };
      have_matched: {
        Args: { p_a: string; p_b: string };
        Returns: boolean;
      };
      discover_profiles_ranked: {
        Args: {
          p_profile_type: ProfileType;
          p_limit?: number;
          p_offset?: number;
          p_destination?: string | null;
        };
        Returns: ProfileRow[];
      };
      create_trip: {
        Args: {
          p_title: string;
          p_destinations?: string[];
          p_capacity?: number | null;
          p_start_date?: string | null;
          p_end_date?: string | null;
          p_approvals?: number;
        };
        Returns: string;
      };
      trips_i_organize: {
        Args: Record<never, never>;
        Returns: ProfileRow[];
      };
      acts_for_trip: {
        Args: { p_group_id: string; p_user_id?: string | null };
        Returns: boolean;
      };
      set_trip_member_role: {
        Args: { p_group_id: string; p_member_id: string; p_navigator: boolean };
        Returns: TripMemberRole;
      };
      register_push_token: {
        Args: { p_token: string; p_platform: 'ios' | 'android' };
        Returns: undefined;
      };
      unregister_push_token: {
        Args: { p_token: string };
        Returns: undefined;
      };
    };
    Enums: {
      profile_type: ProfileType;
      swipe_direction: SwipeDirection;
      report_reason: ReportReason;
      report_status: ReportStatus;
    };
    CompositeTypes: Record<never, never>;
  };
};
