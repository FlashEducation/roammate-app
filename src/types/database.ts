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
  phone_verified: boolean;
  /** When Stripe matched this traveler to a real ID. Set by the server, never by a client. */
  id_verified_at: string | null;
  /** When a US sex offender registry check last came back clear. Stale after a year. */
  registry_checked_at: string | null;
  created_at: string;
  updated_at: string;
  trip_title: string | null;
  trip_start_date: string | null;
  trip_end_date: string | null;
  /** Total travelers the trip is for, organizer included. The one an organizer sets. */
  trip_capacity: number | null;
  /** GROUP only. When on, a right swipe becomes a request the trip votes on. */
  vet_new_joiners: boolean;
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
  sender_id: string;
  content: string;
  /** Set when the sender took the message back; content is then empty. */
  deleted_at: string | null;
  created_at: string;
};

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
  /** The trip whose thread the report came from, if any. */
  trip_id?: string | null;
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
  is_organizer: boolean;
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
  is_organizer: boolean;
  joined_at: string;
};

/** A traveler the trip is deciding on, with everything a swipe would show. */
export type TripInviteRow = {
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
  /** Who runs the trip. For a legacy trip this equals group_id. */
  organizer_id: string;
};

/**
 * A trip as its own row (migration 26). Legacy trips have a GROUP profile
 * with the same id; trips organized from a traveler account exist only here.
 */
export type TripRow = {
  id: string;
  organizer_id: string;
  title: string | null;
  avatar_url: string | null;
  destinations: string[];
  travel_styles: string[];
  budget_range: string | null;
  start_date: string | null;
  end_date: string | null;
  capacity: number | null;
  vet_new_joiners: boolean;
  member_avatars: string[];
  group_size: number | null;
  spots_available: number | null;
  created_at: string;
  updated_at: string;
};

/** One trip in full, from get_trip: the trip plus who runs it. */
export type TripDetailRow = {
  trip_id: string;
  organizer_id: string;
  organizer_name: string | null;
  title: string | null;
  avatar_url: string | null;
  destinations: string[];
  travel_styles: string[];
  budget_range: string | null;
  start_date: string | null;
  end_date: string | null;
  capacity: number | null;
  group_size: number | null;
  spots_available: number | null;
  member_avatars: string[];
  vet_new_joiners: boolean;
  is_legacy: boolean;
  created_at: string;
};

/** A trip in discovery, from discover_trips. Legacy and new trips together. */
export type DiscoverTripRow = TripDetailRow & {
  organizer_name: string | null;
};

export type TripJoinStatus = 'JOINED' | 'PENDING_VOTE' | 'ALREADY_MEMBER' | 'NOT_JOINED';

export type TripJoinResult = {
  status: TripJoinStatus;
  match_id: string | null;
};

export type PersonalInviteStatus =
  | 'PENDING'
  | 'ACCEPTED'
  | 'DECLINED'
  | 'REVOKED'
  | 'EXPIRED';

/** An invitation addressed to this traveler, with the trip attached. */
export type MyTripInviteRow = {
  invite_id: string;
  trip_id: string;
  trip_title: string | null;
  avatar_url: string | null;
  destinations: string[];
  start_date: string | null;
  end_date: string | null;
  organizer_id: string;
  organizer_name: string | null;
  group_size: number | null;
  spots_available: number | null;
  vet_new_joiners: boolean;
  message: string | null;
  status: PersonalInviteStatus;
  created_at: string;
  expires_at: string;
};

/** An invitation the organizer sent, for the trip screen's invite list. */
export type TripPersonalInviteRow = {
  invite_id: string;
  invitee_id: string;
  full_name: string | null;
  avatar_url: string | null;
  status: PersonalInviteStatus;
  message: string | null;
  created_at: string;
  expires_at: string;
  decided_at: string | null;
};

export type TripInviteLinkRow = {
  link_id: string;
  max_uses: number | null;
  uses: number;
  created_at: string;
  expires_at: string;
  revoked_at: string | null;
  is_live: boolean;
};

/** What an invite code points at, shown before anyone commits to it. */
export type TripInviteLinkPreviewRow = {
  trip_id: string;
  trip_title: string | null;
  avatar_url: string | null;
  destinations: string[];
  start_date: string | null;
  end_date: string | null;
  organizer_name: string | null;
  group_size: number | null;
  spots_available: number | null;
  vet_new_joiners: boolean;
};

export type RewindResult = {
  target_id: string;
  direction: SwipeDirection;
  had_match: boolean;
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
        Insert: Omit<MessageRow, 'id' | 'created_at' | 'deleted_at'> & {
          id?: string;
          created_at?: string;
          deleted_at?: string | null;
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
      trips: {
        Row: TripRow;
        Insert: Partial<TripRow> & { organizer_id: string };
        Update: Partial<TripRow>;
        Relationships: [];
      };
      trip_personal_invites: {
        Row: {
          id: string;
          trip_id: string;
          invitee_id: string;
          invited_by: string;
          status: PersonalInviteStatus;
          message: string | null;
          created_at: string;
          expires_at: string;
          decided_at: string | null;
        };
        Insert: {
          trip_id: string;
          invitee_id: string;
          invited_by: string;
          status?: PersonalInviteStatus;
          message?: string | null;
        };
        Update: Partial<{ status: PersonalInviteStatus; decided_at: string | null }>;
        Relationships: [];
      };
      trip_invite_links: {
        Row: {
          id: string;
          trip_id: string;
          code_hash: string;
          created_by: string;
          max_uses: number | null;
          uses: number;
          created_at: string;
          expires_at: string;
          revoked_at: string | null;
        };
        Insert: {
          trip_id: string;
          code_hash: string;
          created_by: string;
          max_uses?: number | null;
          expires_at?: string;
        };
        Update: Partial<{ uses: number; revoked_at: string | null }>;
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
      my_email_preferences: {
        Args: Record<string, never>;
        Returns: { messages: boolean; activity: boolean }[];
      };
      set_my_email_preferences: {
        Args: { p_messages: boolean; p_activity: boolean };
        Returns: undefined;
      };
      mark_thread_seen: { Args: { p_thread_id: string }; Returns: undefined };
      count_site_event: {
        Args: { p_page: string; p_design: string; p_event: string };
        Returns: undefined;
      };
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
      create_trip: {
        Args: {
          p_title: string;
          p_destinations?: string[];
          p_travel_styles?: string[];
          p_budget_range?: string | null;
          p_start_date?: string | null;
          p_end_date?: string | null;
          p_capacity?: number | null;
          p_vet_new_joiners?: boolean;
          p_avatar_url?: string | null;
        };
        Returns: string;
      };
      update_trip: {
        Args: {
          p_trip_id: string;
          p_title: string;
          p_destinations?: string[];
          p_travel_styles?: string[];
          p_budget_range?: string | null;
          p_start_date?: string | null;
          p_end_date?: string | null;
          p_capacity?: number | null;
          p_vet_new_joiners?: boolean;
          p_avatar_url?: string | null;
        };
        Returns: undefined;
      };
      get_trip: {
        Args: { p_trip_id: string };
        Returns: TripDetailRow[];
      };
      discover_trips: {
        Args: {
          p_limit?: number;
          p_offset?: number;
          p_destination?: string | null;
          p_start_after?: string | null;
          p_end_before?: string | null;
          p_budgets?: string[] | null;
        };
        Returns: DiscoverTripRow[];
      };
      join_trip: {
        Args: { p_trip_id: string };
        Returns: TripJoinResult[];
      };
      pass_trip: {
        Args: { p_trip_id: string };
        Returns: undefined;
      };
      invite_to_trip: {
        Args: { p_trip_id: string; p_invitee_id: string; p_message?: string | null };
        Returns: string;
      };
      my_trip_invites: {
        Args: Record<never, never>;
        Returns: MyTripInviteRow[];
      };
      respond_to_trip_invite: {
        Args: { p_invite_id: string; p_accept: boolean };
        Returns: string;
      };
      revoke_trip_invite: {
        Args: { p_invite_id: string };
        Returns: undefined;
      };
      list_trip_personal_invites: {
        Args: { p_trip_id: string };
        Returns: TripPersonalInviteRow[];
      };
      create_trip_invite_link: {
        Args: { p_trip_id: string; p_max_uses?: number | null; p_expires_in?: string };
        Returns: { link_id: string; code: string; expires_at: string }[];
      };
      list_trip_invite_links: {
        Args: { p_trip_id: string };
        Returns: TripInviteLinkRow[];
      };
      revoke_trip_invite_link: {
        Args: { p_link_id: string };
        Returns: undefined;
      };
      preview_trip_invite_link: {
        Args: { p_code: string };
        Returns: TripInviteLinkPreviewRow[];
      };
      redeem_trip_invite_link: {
        Args: { p_code: string };
        Returns: { status: TripJoinStatus; match_id: string | null; trip_id: string }[];
      };
      rewind_last_swipe: {
        Args: Record<never, never>;
        Returns: RewindResult[];
      };
      claim_push_token: {
        Args: { p_token: string; p_platform: string };
        Returns: undefined;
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
