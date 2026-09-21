\set ON_ERROR_STOP on
\pset pager off

reset role;
reset app.current_user_id;

-- Deck filters (paid), organizer removal, per-message reports, and analytics.

insert into auth.users (id, email) values
  ('d0d0d0d0-0000-0000-0000-000000000001','fg@t'),
  ('d1d1d1d1-0000-0000-0000-000000000002','free@t2'),
  ('d2d2d2d2-0000-0000-0000-000000000003','plus@t2'),
  ('d3d3d3d3-0000-0000-0000-000000000004','member@t2');
update public.profiles set full_name='Cheap Trip', profile_type='GROUP', group_size=4, spots_available=3,
  trip_title='Cheap Trip', budget_range='$', is_onboarded=true,
  trip_start_date = current_date + 10, trip_end_date = current_date + 20
  where id='d0d0d0d0-0000-0000-0000-000000000001';
update public.profiles set full_name='FreeUser', profile_type='SOLO', age=30, is_onboarded=true where id='d1d1d1d1-0000-0000-0000-000000000002';
update public.profiles set full_name='PlusUser', profile_type='SOLO', age=31, is_onboarded=true where id='d2d2d2d2-0000-0000-0000-000000000003';
update public.profiles set full_name='Member', profile_type='SOLO', age=32, is_onboarded=true where id='d3d3d3d3-0000-0000-0000-000000000004';

insert into public.subscriptions (profile_id, tier, expires_at, store)
values ('d2d2d2d2-0000-0000-0000-000000000003','PLUS', now() + interval '30 days','APPLE');

set role authenticated;

-- A budget filter that excludes the only cheap trip.
set app.current_user_id = 'd2d2d2d2-0000-0000-0000-000000000003';
select 'F1 paid tier: budget filter excludes non-matching trips' as test,
       (select count(*) = 0 from public.discover_profiles('GROUP',20,0,null,null,null,array['$$$$'])
          where trip_title = 'Cheap Trip') as passed;
select 'F2 paid tier: matching budget still comes back' as test,
       (select count(*) = 1 from public.discover_profiles('GROUP',20,0,null,null,null,array['$'])
          where trip_title = 'Cheap Trip') as passed;

-- Dates: a window that ends before the trip starts excludes it.
select 'F3 paid tier: date window excludes a trip outside it' as test,
       (select count(*) = 0
          from public.discover_profiles('GROUP',20,0,null,current_date + 100,current_date + 120,null)
          where trip_title = 'Cheap Trip') as passed;

-- A free traveler sending filters gets the unfiltered deck, not an error.
set app.current_user_id = 'd1d1d1d1-0000-0000-0000-000000000002';
-- The limit is generous on purpose: this is about whether the budget filter
-- was applied, not about where the trip lands in a ranked deck. The suite
-- shares one database, so a page of 20 is not guaranteed to reach it.
select 'F4 free tier: paid filters are ignored, not rejected' as test,
       (select count(*) = 1 from public.discover_profiles('GROUP',200,0,null,null,null,array['$$$$'])
          where trip_title = 'Cheap Trip') as passed;
select 'F5 destination search stays free' as test,
       (select count(*) = 1 from public.discover_profiles('GROUP',200,0,'Cheap',null,null,null)) as passed;

-- Organizer removal.
reset role;
insert into public.swipes (swiper_id, target_id, direction)
values ('d3d3d3d3-0000-0000-0000-000000000004','d0d0d0d0-0000-0000-0000-000000000001','LIKE');

-- Since 31 the trip has to agree before anyone is aboard.
select public.test_trip_accepts('d0d0d0d0-0000-0000-0000-000000000001');
set role authenticated;

set app.current_user_id = 'd1d1d1d1-0000-0000-0000-000000000002';
delete from public.trip_members where group_id='d0d0d0d0-0000-0000-0000-000000000001';

-- Counted as the superuser: an outsider cannot see the roster either, so
-- asking them how many rows survived would pass for the wrong reason.
reset role;
select 'M1 an outsider cannot remove anyone from a trip' as test,
       (select count(*) = 1 from public.trip_members
          where group_id='d0d0d0d0-0000-0000-0000-000000000001') as passed;
set role authenticated;

set app.current_user_id = 'd0d0d0d0-0000-0000-0000-000000000001';
delete from public.trip_members
where group_id='d0d0d0d0-0000-0000-0000-000000000001'
  and member_id='d3d3d3d3-0000-0000-0000-000000000004';

reset role;
select 'M2 the organizer can remove a member from their own trip' as test,
       (select count(*) = 0 from public.trip_members
          where group_id='d0d0d0d0-0000-0000-0000-000000000001') as passed;
set role authenticated;

-- A report about one message keeps the text even after the message goes.
reset role;
insert into public.swipes (swiper_id, target_id, direction)
values ('d1d1d1d1-0000-0000-0000-000000000002','d2d2d2d2-0000-0000-0000-000000000003','LIKE'),
       ('d2d2d2d2-0000-0000-0000-000000000003','d1d1d1d1-0000-0000-0000-000000000002','LIKE');

-- Since 31 the trip has to agree before anyone is aboard.
select public.test_trip_accepts('d0d0d0d0-0000-0000-0000-000000000001');
set role authenticated;
set app.current_user_id = 'd2d2d2d2-0000-0000-0000-000000000003';
insert into public.messages (match_id, sender_id, content)
select id, 'd2d2d2d2-0000-0000-0000-000000000003', 'send me money'
from public.matches
where user1_id = least('d1d1d1d1-0000-0000-0000-000000000002'::uuid,'d2d2d2d2-0000-0000-0000-000000000003'::uuid)
  and user2_id = greatest('d1d1d1d1-0000-0000-0000-000000000002'::uuid,'d2d2d2d2-0000-0000-0000-000000000003'::uuid);

set app.current_user_id = 'd1d1d1d1-0000-0000-0000-000000000002';
insert into public.reports (reporter_id, reported_id, reason, message_id, reported_text)
select 'd1d1d1d1-0000-0000-0000-000000000002','d2d2d2d2-0000-0000-0000-000000000003','SPAM_OR_SCAM',
       m.id, m.content
from public.messages m where m.content = 'send me money';

select 'R1 a report can name the message it is about' as test,
       (select count(*) = 1 from public.reports where message_id is not null) as passed;

-- Travelers can no longer delete a message outright (15); they retract it,
-- and the row survives. A hard delete now only happens with the service role,
-- for instance when an account is removed — which is the path this checks.
reset role;
delete from public.messages where content = 'send me money';

select 'R2 the report outlives the message it was about' as test,
       (select count(*) = 1 from public.reports where reported_text = 'send me money') as passed;
select 'R3 and the message link is cleared rather than the report deleted' as test,
       (select message_id is null from public.reports where reported_text = 'send me money') as passed;

-- Analytics: write-only for travelers.
set role authenticated;
set app.current_user_id = 'd1d1d1d1-0000-0000-0000-000000000002';
insert into public.analytics_events (profile_id, name, props)
values ('d1d1d1d1-0000-0000-0000-000000000002','swipe','{"direction":"LIKE"}'::jsonb);

do $$
declare ok boolean := false;
begin
  begin
    perform count(*) from public.analytics_events;
  exception when insufficient_privilege then ok := true;
  end;
  raise notice 'A1 analytics is write-only for travelers | passed=%', ok;
end $$;

do $$
declare ok boolean := false;
begin
  begin
    insert into public.analytics_events (profile_id, name)
    values ('d2d2d2d2-0000-0000-0000-000000000003','swipe');
  exception when others then ok := true;
  end;
  raise notice 'A2 nobody can record events as someone else | passed=%', ok;
end $$;

reset role;
select 'A3 the event was recorded for the service role to read' as test,
       (select count(*) = 1 from public.analytics_events where name='swipe') as passed;
