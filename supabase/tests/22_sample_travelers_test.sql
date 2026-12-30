\set ON_ERROR_STOP on
\pset pager off
reset role; reset app.current_user_id;

create function pg_temp.u(n int) returns uuid language sql immutable as
$$ select ('5a3b0000-0000-0000-0000-' || lpad(n::text, 12, '0'))::uuid $$;
insert into auth.users (id, email) select pg_temp.u(n), 'sm' || n || '@t' from generate_series(1, 6) n;
update public.profiles set full_name = 'SM', profile_type = 'SOLO', age = 30, is_onboarded = true
  where id in (select pg_temp.u(n) from generate_series(1, 4) n);
update public.profiles set full_name = 'SMCrew', profile_type = 'GROUP', trip_capacity = 5, trip_title = 'SM Trip', is_onboarded = true
  where id in (pg_temp.u(5), pg_temp.u(6));
-- 1 demo, 2 sample, 5 sample group; 3 and 4 real, 6 real group.
update public.profiles set is_sample = true where id in (pg_temp.u(1), pg_temp.u(2), pg_temp.u(5));
insert into public.trips (id, organizer_id, title, capacity) values
  (pg_temp.u(11), pg_temp.u(2), 'Sample run', 5), (pg_temp.u(12), pg_temp.u(4), 'Real run', 5);

set role authenticated;
set app.current_user_id = '5a3b0000-0000-0000-0000-000000000003';
select 'D1 a real traveler is dealt no sample travelers' as test,
       (select count(*) filter (where id = pg_temp.u(4)) = 1 and count(*) filter (where is_sample) = 0
          from public.discover_profiles('SOLO', 500, 0)) as passed;
select 'D2 nor sample groups' as test,
       (select count(*) filter (where id = pg_temp.u(6)) = 1 and count(*) filter (where is_sample) = 0
          from public.discover_profiles('GROUP', 500, 0)) as passed;
select 'D3 nor sample trips' as test,
       (select count(*) filter (where trip_id = pg_temp.u(12)) = 1
           and count(*) filter (where trip_id in (pg_temp.u(11), pg_temp.u(5))) = 0
          from public.discover_trips(500, 0)) as passed;
update public.profiles set is_sample = true, bio = 'edited' where id = pg_temp.u(3);
select 'D4 a client edit goes through without changing sides' as test,
       (select bio = 'edited' and not is_sample from public.profiles where id = pg_temp.u(3)) as passed;

set app.current_user_id = '5a3b0000-0000-0000-0000-000000000001';
select 'D5 the demo account is dealt the sample travelers and only those' as test,
       (select count(*) = 1 and bool_and(id = pg_temp.u(2)) from public.discover_profiles('SOLO', 500, 0)) as passed;
select 'D6 and the sample trips, however they are run' as test,
       (select array_agg(trip_id order by trip_id) = array[pg_temp.u(5), pg_temp.u(11)] from public.discover_trips(500, 0)) as passed;
update public.profiles set is_sample = false, bio = 'edited' where id = pg_temp.u(1);
select 'D7 the demo account stays in the sample world after an edit' as test,
       (select bio = 'edited' and is_sample from public.profiles where id = pg_temp.u(1)) as passed;
reset role; reset app.current_user_id;
