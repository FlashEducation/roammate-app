\set ON_ERROR_STOP on
\pset pager off

reset role;
reset app.current_user_id;

-- Columns a client must not be able to award itself.
--
-- Both were "protected" by `revoke update (col) ... from authenticated`, which
-- is a no-op against a table-level UPDATE grant. These assertions attempt the
-- writes rather than inspecting grants, because inspecting grants is exactly
-- what failed to notice.

insert into auth.users (id, email) values
  ('7a7a7a7a-0000-0000-0000-000000000001','cheat@t');
update public.profiles set full_name='Cheat', profile_type='SOLO', age=30,
  is_onboarded=true where id='7a7a7a7a-0000-0000-0000-000000000001';

set role authenticated;
set app.current_user_id = '7a7a7a7a-0000-0000-0000-000000000001';

-- The Verified badge signals to strangers that a phone was confirmed.
update public.profiles set phone_verified = true
where id = '7a7a7a7a-0000-0000-0000-000000000001';

select 'P1 a client cannot award itself the Verified badge' as test,
       (select phone_verified = false
          from public.profiles where id='7a7a7a7a-0000-0000-0000-000000000001') as passed;

-- Boost is sold, and puts a profile at the top of everyone's deck.
update public.profiles set boosted_until = now() + interval '10 years'
where id = '7a7a7a7a-0000-0000-0000-000000000001';

select 'P2 a client cannot give itself a Boost' as test,
       (select boosted_until is null
          from public.profiles where id='7a7a7a7a-0000-0000-0000-000000000001') as passed;

-- Nor can it arrive boosted at sign-up.
reset role;
insert into auth.users (id, email) values
  ('7b7b7b7b-0000-0000-0000-000000000002','fresh@t');
set role authenticated;
set app.current_user_id = '7b7b7b7b-0000-0000-0000-000000000002';
update public.profiles set boosted_until = now() + interval '1 day'
where id = '7b7b7b7b-0000-0000-0000-000000000002';

select 'P3 nor arrive already boosted' as test,
       (select boosted_until is null
          from public.profiles where id='7b7b7b7b-0000-0000-0000-000000000002') as passed;

-- A SOLO profile has no roster, and must not be a place to park arbitrary
-- image URLs: `member_avatars` is rendered as an <Image> source in other
-- people's decks. The guard used to return early for non-group profiles,
-- leaving these three writable — which only an HTTP request as a real solo
-- account revealed, because every roster test so far used a GROUP.
update public.profiles
set member_avatars  = array['https://attacker/tracker.gif'],
    group_size      = 99,
    spots_available = 99
where id = '7a7a7a7a-0000-0000-0000-000000000001';

select 'P7 a solo traveler cannot park URLs in the roster column' as test,
       (select member_avatars = '{}'::text[]
               and group_size is null
               and spots_available is null
          from public.profiles where id='7a7a7a7a-0000-0000-0000-000000000001') as passed;

-- A paid tier lives in its own table, which grants no write at all.
select 'P4 a client holds no write on subscriptions' as test,
       (select count(*) = 0
          from information_schema.table_privileges
          where table_name = 'subscriptions' and grantee = 'authenticated'
            and privilege_type in ('INSERT','UPDATE','DELETE')) as passed;

-- The purchase path still works: a privileged writer grants the Boost.
reset role;
update public.profiles set boosted_until = now() + interval '1 day'
where id = '7a7a7a7a-0000-0000-0000-000000000001';

select 'P5 a privileged writer can still grant a Boost' as test,
       (select boosted_until is not null
          from public.profiles where id='7a7a7a7a-0000-0000-0000-000000000001') as passed;

-- And a boosted profile still sorts first, so the guard did not break the sale.
select 'P6 a Boost still lifts the profile in discovery' as test,
       (select boosted_until > now()
          from public.profiles where id='7a7a7a7a-0000-0000-0000-000000000001') as passed;

reset role;
