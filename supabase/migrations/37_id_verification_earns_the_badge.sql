-- ============================================================================
-- RoamSquad — the badge means identity, not a phone.
--
-- The badge said "phone verified". Every traveler verifies a phone before they
-- can appear in the deck, so the badge was on everybody, which made it worth
-- nothing: a mark that cannot be absent tells you nothing about the person
-- wearing it.
--
-- ID verification is optional, so it can actually distinguish somebody. From
-- here the badge means that and only that. Phone verification stays mandatory
-- and stays invisible — table stakes, not an achievement.
--
-- Two badges both reading "verified" would have been worse than one: a
-- traveler deciding whether to share a room cannot tell them apart, and the
-- weaker one drags the stronger one's meaning down.
--
-- The check itself is done by an identity provider (Persona, Veriff, Stripe
-- Identity). Nothing here talks to one yet: the column, the trust rules and
-- the deck lift are what can be built honestly before that account exists.
-- Documents are never stored — only that somebody passed, and when.
-- ============================================================================

alter table public.profiles
  add column if not exists id_verified_at timestamptz;

create index if not exists profiles_id_verified_idx
  on public.profiles (id_verified_at) where id_verified_at is not null;

comment on column public.profiles.id_verified_at is
  'When an identity provider confirmed this traveler. Never holds documents. Not writable by clients.';

-- ---------------------------------------------------------------------------
-- A badge nobody can award themselves.
--
-- 18 made the same promise about phone_verified. The reasoning holds harder
-- here: a self-awarded identity badge is worse than no badge, because it is
-- trusted by the people it is designed to protect.
-- ---------------------------------------------------------------------------
create or replace function public.guard_verification_columns()
returns trigger
language plpgsql
as $$
begin
  if new.id_verified_at is distinct from old.id_verified_at then
    raise exception 'id_verified_at is set by identity verification, not by the client';
  end if;
  return new;
end;
$$;

drop trigger if exists profiles_guard_id_verified on public.profiles;
create trigger profiles_guard_id_verified
  before update on public.profiles
  for each row
  when (current_setting('role', true) = 'authenticated')
  execute function public.guard_verification_columns();

-- The provider's callback runs with the service role, which the guard above
-- does not apply to.
create or replace function public.set_id_verified(p_profile_id uuid, p_verified boolean)
returns void
language plpgsql
security definer
set search_path = public
as $$
begin
  update public.profiles
  set id_verified_at = case when p_verified then now() else null end
  where id = p_profile_id and profile_type = 'SOLO';
end;
$$;

revoke all on function public.set_id_verified(uuid, boolean) from public, anon, authenticated;

-- ---------------------------------------------------------------------------
-- The reason anybody bothers: verified travelers come up first.
--
-- Wrapped around whatever ordering discovery already has rather than replacing
-- it, so boosts, overlap ranking and the stable deck order all still apply —
-- verification breaks ties near the top, it does not flatten everything below.
-- ---------------------------------------------------------------------------
create or replace function public.discover_profiles_ranked(
  p_profile_type public.profile_type,
  p_limit        integer default 20,
  p_offset       integer default 0,
  p_destination  text default null
)
returns setof public.profiles
language sql
stable
security definer
set search_path = public
as $$
  select d.*
  from public.discover_profiles(p_profile_type, p_limit, p_offset, p_destination) d
  order by (d.id_verified_at is not null) desc;
$$;

grant execute on function public.discover_profiles_ranked(public.profile_type, integer, integer, text)
  to authenticated;

-- ---------------------------------------------------------------------------
-- The screens that draw the badge read these, so they have to carry the field
-- the badge now means. Dropped first: adding an output column changes the
-- return type, which Postgres will not do in place.
-- ---------------------------------------------------------------------------
drop function if exists public.who_liked_me();
drop function if exists public.list_trip_invites();

CREATE OR REPLACE FUNCTION public.who_liked_me()
 RETURNS TABLE(id uuid, full_name text, avatar_url text, profile_type profile_type, trip_title text, phone_verified boolean, id_verified_at timestamp with time zone, liked_at timestamp with time zone)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select p.id, p.full_name, p.avatar_url, p.profile_type, p.trip_title,
         p.phone_verified,
         p.id_verified_at, s.created_at
  from public.swipes s
  join public.profiles p on p.id = s.swiper_id
  where s.target_id = (select auth.uid())
    and s.direction = 'LIKE'
    and public.is_plus((select auth.uid()))
    -- Someone you already answered is not pending.
    and not exists (
      select 1 from public.swipes mine
      where mine.swiper_id = (select auth.uid()) and mine.target_id = s.swiper_id
    )
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = p.id)
         or (b.blocker_id = p.id and b.blocked_id = (select auth.uid()))
    )
  order by s.created_at desc;
$function$;

CREATE OR REPLACE FUNCTION public.list_trip_invites()
 RETURNS TABLE(invite_id uuid, group_id uuid, trip_title text, solo_id uuid, full_name text, avatar_url text, photos text[], age integer, bio text, travel_styles text[], destinations text[], phone_verified boolean, id_verified_at timestamp with time zone, approvals integer, required integer, my_vote boolean, created_at timestamp with time zone, expires_at timestamp with time zone)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select
    i.id, i.group_id, g.trip_title, p.id, p.full_name, p.avatar_url,
    coalesce(p.photos, '{}'), p.age, p.bio, p.travel_styles, p.destinations,
    p.phone_verified,
    p.id_verified_at,
    (select count(*)::integer
       from public.trip_invite_votes v
       join public.trip_members tm
         on tm.member_id = v.voter_id and tm.group_id = i.group_id
      where v.invite_id = i.id and v.approve),
    (select count(*)::integer from public.trip_members tm where tm.group_id = i.group_id),
    (select v.approve from public.trip_invite_votes v
      where v.invite_id = i.id and v.voter_id = (select auth.uid())),
    i.created_at,
    i.expires_at
  from public.trip_invites i
  join public.profiles g on g.id = i.group_id
  join public.profiles p on p.id = i.solo_id
  where i.status = 'PENDING'
    and i.expires_at > now()
    and (i.group_id = (select auth.uid())
         or public.is_trip_member(i.group_id, (select auth.uid())))
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = p.id)
         or (b.blocker_id = p.id and b.blocked_id = (select auth.uid()))
    )
  order by i.created_at asc;
$function$;

grant execute on function public.who_liked_me() to authenticated;
grant execute on function public.list_trip_invites() to authenticated;
