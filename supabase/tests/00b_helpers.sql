-- ============================================================================
-- Test helpers. Loaded after the migrations, before the test files.
--
-- Since 31 a solo's swipe on a trip is a request, so a test that just wants a
-- traveler aboard has to answer as the trip. That is three statements of
-- ceremony at every call site, and it is not what most of these files are
-- testing — so it lives here once.
-- ============================================================================

-- Approve every request waiting on a trip, as its organizer. The organizer is
-- a Navigator of their own trip, so one yes settles each one.
create or replace function public.test_trip_accepts(p_group uuid)
returns integer
language plpgsql
as $$
declare
  v_prev text := coalesce(current_setting('app.current_user_id', true), '');
  v_who  uuid;
  v_id   uuid;
  v_n    integer := 0;
begin
  select coalesce(organizer_id, id) into v_who
  from public.profiles where id = p_group;

  perform set_config('app.current_user_id', coalesce(v_who, p_group)::text, false);

  for v_id in
    select id from public.trip_invites
    where group_id = p_group and status = 'PENDING'
  loop
    perform public.vote_on_trip_invite(v_id, true);
    v_n := v_n + 1;
  end loop;

  perform set_config('app.current_user_id', v_prev, false);
  return v_n;
end;
$$;

-- Same, but declining.
create or replace function public.test_trip_declines(p_group uuid)
returns integer
language plpgsql
as $$
declare
  v_prev text := coalesce(current_setting('app.current_user_id', true), '');
  v_who  uuid;
  v_id   uuid;
  v_n    integer := 0;
begin
  select coalesce(organizer_id, id) into v_who
  from public.profiles where id = p_group;

  perform set_config('app.current_user_id', coalesce(v_who, p_group)::text, false);

  for v_id in
    select id from public.trip_invites
    where group_id = p_group and status = 'PENDING'
  loop
    perform public.vote_on_trip_invite(v_id, false);
    v_n := v_n + 1;
  end loop;

  perform set_config('app.current_user_id', v_prev, false);
  return v_n;
end;
$$;
