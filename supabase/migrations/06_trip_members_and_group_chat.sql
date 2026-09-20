-- ============================================================================
-- RoamMate — turn a matched trip into a group people actually join.
--
-- Matching is pairwise: a solo traveller who joins a six-person trip gets a
-- 1:1 thread with the organiser and never meets the other five. Six travellers
-- who all joined the same trip end up in six unconnected conversations, so the
-- group moves to WhatsApp on day one and the trip leaves the app with them.
--
-- A GROUP profile already *is* the trip — it carries the title, the dates and
-- the spots — so this adds membership and a shared thread around it rather
-- than introducing a second trip entity to keep in sync.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- Membership
-- ---------------------------------------------------------------------------
create table if not exists public.trip_members (
  group_id  uuid not null references public.profiles (id) on delete cascade,
  member_id uuid not null references public.profiles (id) on delete cascade,
  joined_at timestamptz not null default now(),
  primary key (group_id, member_id),
  constraint trip_members_not_self check (group_id <> member_id)
);

create index if not exists trip_members_member_idx on public.trip_members (member_id);

alter table public.trip_members enable row level security;

-- ---------------------------------------------------------------------------
-- Who may see and post in a trip thread.
--
-- Security definer so the messages policies can ask the question without
-- re-triggering RLS on trip_members itself.
-- ---------------------------------------------------------------------------
create or replace function public.is_trip_member(p_group_id uuid, p_user_id uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select
    p_group_id = p_user_id  -- the organiser's own GROUP profile
    or exists (
      select 1 from public.trip_members tm
      where tm.group_id = p_group_id and tm.member_id = p_user_id
    );
$$;

drop policy if exists "members read the roster" on public.trip_members;
create policy "members read the roster"
  on public.trip_members for select
  to authenticated
  using (public.is_trip_member(group_id, (select auth.uid())));

-- Rows are written by the swipe trigger, never by the client: joining is
-- something you earn by matching, not something you can insert yourself.
drop policy if exists "members can leave" on public.trip_members;
create policy "members can leave"
  on public.trip_members for delete
  to authenticated
  using (member_id = (select auth.uid()));

-- ---------------------------------------------------------------------------
-- Messages can now belong to a trip thread instead of a pair.
-- ---------------------------------------------------------------------------
alter table public.messages
  add column if not exists group_id uuid references public.profiles (id) on delete cascade;

alter table public.messages alter column match_id drop not null;

alter table public.messages drop constraint if exists messages_one_thread;
alter table public.messages
  add constraint messages_one_thread
  check (num_nonnulls(match_id, group_id) = 1);

create index if not exists messages_group_idx on public.messages (group_id, created_at asc);

drop policy if exists "participants read match messages" on public.messages;
create policy "participants read match messages"
  on public.messages for select
  to authenticated
  using (
    (match_id is not null and public.is_match_participant(match_id, (select auth.uid())))
    or (group_id is not null and public.is_trip_member(group_id, (select auth.uid())))
  );

drop policy if exists "participants send match messages" on public.messages;
create policy "participants send match messages"
  on public.messages for insert
  to authenticated
  with check (
    sender_id = (select auth.uid())
    and (
      (match_id is not null and public.is_match_participant(match_id, (select auth.uid())))
      or (group_id is not null and public.is_trip_member(group_id, (select auth.uid())))
    )
  );

-- ---------------------------------------------------------------------------
-- Joining a trip is a side effect of matching with it.
-- ---------------------------------------------------------------------------
create or replace function public.handle_swipe()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_swiper_type public.profile_type;
  v_target_type public.profile_type;
  v_reciprocal  boolean;
  v_user1       uuid;
  v_user2       uuid;
begin
  select profile_type into v_swiper_type from public.profiles where id = new.swiper_id;
  select profile_type into v_target_type from public.profiles where id = new.target_id;

  if v_swiper_type is null or v_target_type is null then
    raise exception 'Both swiper and target must have a profile';
  end if;

  if v_swiper_type = 'GROUP' then
    raise exception 'Group profiles cannot swipe; solo travellers initiate matches';
  end if;

  if new.direction <> 'LIKE' then
    return new;
  end if;

  if v_target_type = 'SOLO' then
    select exists (
      select 1
      from public.swipes s
      where s.swiper_id = new.target_id
        and s.target_id = new.swiper_id
        and s.direction = 'LIKE'
    ) into v_reciprocal;

    if not v_reciprocal then
      return new;
    end if;
  end if;

  v_user1 := least(new.swiper_id, new.target_id);
  v_user2 := greatest(new.swiper_id, new.target_id);

  insert into public.matches (user1_id, user2_id)
  values (v_user1, v_user2)
  on conflict (user1_id, user2_id) do nothing;

  -- Joining the trip is what the right swipe actually meant.
  if v_target_type = 'GROUP' then
    insert into public.trip_members (group_id, member_id)
    values (new.target_id, new.swiper_id)
    on conflict do nothing;

    -- One fewer seat, never below zero.
    update public.profiles
    set spots_available = greatest(coalesce(spots_available, 0) - 1, 0)
    where id = new.target_id and spots_available is not null;
  end if;

  return new;
end;
$$;

-- ---------------------------------------------------------------------------
-- The roster, with the organiser first.
-- ---------------------------------------------------------------------------
create or replace function public.list_trip_members(p_group_id uuid)
returns table (
  id             uuid,
  full_name      text,
  avatar_url     text,
  phone_verified boolean,
  is_organiser   boolean,
  joined_at      timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  select p.id, p.full_name, p.avatar_url, p.phone_verified, true, p.created_at
  from public.profiles p
  where p.id = p_group_id
    and public.is_trip_member(p_group_id, (select auth.uid()))

  union all

  select p.id, p.full_name, p.avatar_url, p.phone_verified, false, tm.joined_at
  from public.trip_members tm
  join public.profiles p on p.id = tm.member_id
  where tm.group_id = p_group_id
    and public.is_trip_member(p_group_id, (select auth.uid()))

  -- Positional: a UNION's ORDER BY cannot see the function's output names.
  order by 5 desc, 6 asc;
$$;

-- ---------------------------------------------------------------------------
-- Trips this traveller belongs to, with the last thing said in each.
-- ---------------------------------------------------------------------------
create or replace function public.list_my_trips()
returns table (
  group_id        uuid,
  trip_title      text,
  avatar_url      text,
  destinations    text[],
  trip_start_date date,
  trip_end_date   date,
  member_count    integer,
  joined_at       timestamptz,
  last_message    text,
  last_message_at timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  select
    g.id,
    coalesce(g.trip_title, g.full_name),
    g.avatar_url,
    g.destinations,
    g.trip_start_date,
    g.trip_end_date,
    (select count(*)::int + 1 from public.trip_members t2 where t2.group_id = g.id),
    tm.joined_at,
    lm.content,
    lm.created_at
  from public.trip_members tm
  join public.profiles g on g.id = tm.group_id
  left join lateral (
    select m.content, m.created_at
    from public.messages m
    where m.group_id = g.id
    order by m.created_at desc
    limit 1
  ) lm on true
  where tm.member_id = (select auth.uid())
  order by coalesce(lm.created_at, tm.joined_at) desc;
$$;

grant select, delete on public.trip_members to authenticated;
grant execute on function public.is_trip_member(uuid, uuid) to authenticated;
grant execute on function public.list_trip_members(uuid) to authenticated;
grant execute on function public.list_my_trips() to authenticated;

do $$
begin
  begin
    alter publication supabase_realtime add table public.trip_members;
  exception when duplicate_object then null;
  end;
end
$$;
