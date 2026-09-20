\set ON_ERROR_STOP on
\pset pager off
reset role; reset app.current_user_id;

-- The organizer's deck should lead with people the trip actually fits.

insert into auth.users (id,email) values
  ('e0000000-0000-0000-0000-000000000001','rankcrew@t'),
  ('e0000000-0000-0000-0000-000000000002','fits@t'),
  ('e0000000-0000-0000-0000-000000000003','wrongplace@t'),
  ('e0000000-0000-0000-0000-000000000004','wrongtime@t'),
  ('e0000000-0000-0000-0000-000000000005','boosted@t');

update public.profiles set full_name='RankCrew', profile_type='GROUP', trip_capacity=8,
  trip_title='Rank Trip', is_onboarded=true, budget_range='$$',
  destinations=array['Greece','Italy'],
  trip_start_date=current_date + 30, trip_end_date=current_date + 44
  where id='e0000000-0000-0000-0000-000000000001';

-- Same places, overlapping window, same budget.
update public.profiles set full_name='Fits', profile_type='SOLO', age=30, is_onboarded=true,
  destinations=array['Greece','Spain'], budget_range='$$',
  available_from=current_date + 35, available_to=current_date + 50
  where id='e0000000-0000-0000-0000-000000000002';
-- Right window, nowhere in common.
update public.profiles set full_name='WrongPlace', profile_type='SOLO', age=30, is_onboarded=true,
  destinations=array['Peru','Chile'], budget_range='$$',
  available_from=current_date + 35, available_to=current_date + 50
  where id='e0000000-0000-0000-0000-000000000003';
-- Right places, window nowhere near the trip.
update public.profiles set full_name='WrongTime', profile_type='SOLO', age=30, is_onboarded=true,
  destinations=array['Greece','Italy'], budget_range='$$',
  available_from=current_date + 300, available_to=current_date + 320
  where id='e0000000-0000-0000-0000-000000000004';
-- Boosted, but fits nothing.
update public.profiles set full_name='BoostedMisfit', profile_type='SOLO', age=30, is_onboarded=true,
  destinations=array['Peru'], budget_range='$$$$'
  where id='e0000000-0000-0000-0000-000000000005';
update public.profiles set boosted_until = now() + interval '1 day'
  where id='e0000000-0000-0000-0000-000000000005';

set role authenticated;
set app.current_user_id = 'e0000000-0000-0000-0000-000000000001';

-- The suite shares one database, so these compare the four travelers this
-- file created against each other rather than assuming they are the only ones.
create temp view rank_deck as
  select full_name, row_number() over () as ord
  from public.discover_profiles('SOLO', 500, 0)
  where full_name in ('Fits','WrongPlace','WrongTime','BoostedMisfit');

select 'K1 the best fit leads the four' as test,
       (select full_name = 'Fits' from rank_deck order by ord limit 1) as passed;

select 'K2 shared destinations outrank a boost that fits nothing' as test,
       (select (select ord from rank_deck where full_name='WrongTime')
             < (select ord from rank_deck where full_name='BoostedMisfit')) as passed;

select 'K3 matching dates break the tie on destinations' as test,
       (select (select ord from rank_deck where full_name='Fits')
             < (select ord from rank_deck where full_name='WrongTime')) as passed;

select 'K4 a traveler who fits nothing is still shown, not hidden' as test,
       (select count(*) = 4 from rank_deck) as passed;
reset role;

-- Symmetric: a traveler with a window sees the trips that fit it first.
set role authenticated;
set app.current_user_id = 'e0000000-0000-0000-0000-000000000002';
select 'K5 a traveler sees the trip their window fits' as test,
       (select count(*) = 1 from public.discover_profiles('GROUP', 500, 0)
         where full_name = 'RankCrew') as passed;
reset role;

-- A trip has trip dates, never a traveller availability window.
update public.profiles set available_from = current_date, available_to = current_date + 5
  where id='e0000000-0000-0000-0000-000000000001';
select 'K6 a trip cannot carry a traveler availability window' as test,
       (select available_from is null and available_to is null
          from public.profiles where id='e0000000-0000-0000-0000-000000000001') as passed;
reset role;
