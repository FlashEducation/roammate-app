\set ON_ERROR_STOP on
\pset pager off

reset role;
reset app.current_user_id;

-- Notifications are queued by triggers, so the thing that causes them cannot
-- be rolled back by a slow push service.

insert into auth.users (id, email) values
  ('12341234-0000-0000-0000-000000000001','ng@t'),
  ('56785678-0000-0000-0000-000000000002','na@t'),
  ('90129012-0000-0000-0000-000000000003','nb@t');
update public.profiles set full_name='NCrew', profile_type='GROUP', group_size=4, spots_available=3,
  trip_title='Notify Trip', is_onboarded=true where id='12341234-0000-0000-0000-000000000001';
update public.profiles set full_name='NA', profile_type='SOLO', age=30, is_onboarded=true where id='56785678-0000-0000-0000-000000000002';
update public.profiles set full_name='NB', profile_type='SOLO', age=31, is_onboarded=true where id='90129012-0000-0000-0000-000000000003';

-- Solo joins the trip: a match notifies both sides.
insert into public.swipes (swiper_id, target_id, direction)
values ('56785678-0000-0000-0000-000000000002','12341234-0000-0000-0000-000000000001','LIKE');
select test_support.like_back();

-- Scoped to this suite's participants: earlier suites queue notifications too,
-- so a global count would depend on what ran before.
select 'N1 a match queues a notification for both sides' as test,
       (select count(*) = 2 from public.notification_queue
          where kind='MATCH'
            and recipient_id in ('56785678-0000-0000-0000-000000000002',
                                 '12341234-0000-0000-0000-000000000001')) as passed;
select 'N2 the match notification says who it was with' as test,
       (select count(*) = 1 from public.notification_queue
          where kind='MATCH' and recipient_id='56785678-0000-0000-0000-000000000002'
            and body like '%Notify Trip%') as passed;

-- A second traveler joins, then posts in the trip thread.
insert into public.swipes (swiper_id, target_id, direction)
values ('90129012-0000-0000-0000-000000000003','12341234-0000-0000-0000-000000000001','LIKE');
select test_support.like_back();

set role authenticated;
set app.current_user_id = '90129012-0000-0000-0000-000000000003';
insert into public.messages (group_id, sender_id, content)
values ('12341234-0000-0000-0000-000000000001','90129012-0000-0000-0000-000000000003','hello trip');
reset role;

select 'N3 a trip message notifies the other member and the organizer' as test,
       (select count(*) = 2 from public.notification_queue
          where kind='TRIP_MESSAGE'
            and data->>'groupId' = '12341234-0000-0000-0000-000000000001') as passed;
select 'N4 the sender is never notified of their own message' as test,
       (select count(*) = 0 from public.notification_queue
          where kind='TRIP_MESSAGE' and recipient_id='90129012-0000-0000-0000-000000000003') as passed;
select 'N5 the notification carries where to land' as test,
       (select count(*) = 2 from public.notification_queue
          where kind='TRIP_MESSAGE'
            and data->>'screen' = 'Trip'
            and data->>'groupId' = '12341234-0000-0000-0000-000000000001') as passed;

-- The queue belongs to the service role alone. `authenticated` has no grant
-- on it at all, so the attempt is refused outright rather than quietly
-- returning nothing.
set role authenticated;
set app.current_user_id = '56785678-0000-0000-0000-000000000002';
do $$
declare ok boolean := false;
begin
  begin
    perform count(*) from public.notification_queue;
  exception when insufficient_privilege then ok := true;
  end;
  raise notice 'N6 the queue is unreadable by travelers | passed=%', ok;
end $$;

-- Push tokens are private to their owner.
insert into public.push_tokens (token, profile_id, platform)
values ('ExponentPushToken[aaa]', '56785678-0000-0000-0000-000000000002', 'ios');

set app.current_user_id = '90129012-0000-0000-0000-000000000003';
select 'N7 a traveler cannot read another traveler push token' as test,
       (select count(*) = 0 from public.push_tokens) as passed;

do $$
declare ok boolean := false;
begin
  begin
    insert into public.push_tokens (token, profile_id, platform)
    values ('ExponentPushToken[bbb]', '56785678-0000-0000-0000-000000000002', 'ios');
  exception when others then ok := true;
  end;
  raise notice 'N8 a traveler cannot register a token for someone else | passed=%', ok;
end $$;
reset role;
