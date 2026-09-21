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

-- Solo joins the trip: an instant match notifies both sides.
insert into public.swipes (swiper_id, target_id, direction)
values ('56785678-0000-0000-0000-000000000002','12341234-0000-0000-0000-000000000001','LIKE');

-- Since 31 the trip has to agree before anyone is aboard.
select public.test_trip_accepts('12341234-0000-0000-0000-000000000001');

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

-- Since 31 the trip has to agree before anyone is aboard.
select public.test_trip_accepts('12341234-0000-0000-0000-000000000001');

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

-- ---------------------------------------------------------------------------
-- Device handover.
--
-- Expo issues one token per install. When a second traveller signs in on the
-- same phone the row already belongs to somebody else, and a plain upsert
-- fails the RLS update check — leaving the token with the previous account,
-- which then keeps receiving the new user's matches.
--
-- Ownership is asserted with `reset role`, not as the signed-in traveller:
-- the SELECT policy hides other people's tokens, so a row that is merely
-- invisible would otherwise read as a row that was deleted.
-- ---------------------------------------------------------------------------
set role authenticated;
set app.current_user_id = '56785678-0000-0000-0000-000000000002';
select public.register_push_token('ExponentPushToken[handoverhandover01]', 'ios');
reset role;

select 'N20 token attaches to the caller' as test,
       (select profile_id = '56785678-0000-0000-0000-000000000002'
        from public.push_tokens
        where token = 'ExponentPushToken[handoverhandover01]') as passed;

-- The same device, now signed in as somebody else.
set role authenticated;
set app.current_user_id = '90129012-0000-0000-0000-000000000003';
select public.register_push_token('ExponentPushToken[handoverhandover01]', 'ios');
reset role;

select 'N21 token follows the new signed-in user' as test,
       (select profile_id = '90129012-0000-0000-0000-000000000003'
        from public.push_tokens
        where token = 'ExponentPushToken[handoverhandover01]') as passed;

select 'N22 handover leaves exactly one row' as test,
       count(*) = 1 as passed
from public.push_tokens
where token = 'ExponentPushToken[handoverhandover01]';

-- The previous owner must not be able to drop a token they no longer hold.
set role authenticated;
set app.current_user_id = '56785678-0000-0000-0000-000000000002';
select public.unregister_push_token('ExponentPushToken[handoverhandover01]');
reset role;

select 'N23 cannot unregister a token you no longer own' as test,
       (select profile_id = '90129012-0000-0000-0000-000000000003'
        from public.push_tokens
        where token = 'ExponentPushToken[handoverhandover01]') as passed;

-- Signing out on the device that actually holds it does detach it.
set role authenticated;
set app.current_user_id = '90129012-0000-0000-0000-000000000003';
select public.unregister_push_token('ExponentPushToken[handoverhandover01]');
reset role;

select 'N24 the owner can unregister' as test,
       not exists (
         select 1 from public.push_tokens
         where token = 'ExponentPushToken[handoverhandover01]'
       ) as passed;

reset app.current_user_id;

-- ---------------------------------------------------------------------------
-- A message notification carries enough to open the conversation.
--
-- Without the partner's identity the client can only drop the reader on the
-- Messages list, which defeats the notification.
-- ---------------------------------------------------------------------------
insert into public.messages (match_id, sender_id, content)
select m.id, '56785678-0000-0000-0000-000000000002', 'Deep link payload check'
from public.matches m
where (m.user1_id = '56785678-0000-0000-0000-000000000002'
    or m.user2_id = '56785678-0000-0000-0000-000000000002')
limit 1;

select 'N30 message payload routes to Chat' as test,
       (select data ->> 'screen' = 'Chat' and data ? 'matchId'
        from public.notification_queue
        where body = 'Deep link payload check' limit 1) as passed;

select 'N31 payload names the partner' as test,
       (select data ->> 'partnerId' = '56785678-0000-0000-0000-000000000002'
               and data ->> 'partnerName' = 'NA'
        from public.notification_queue
        where body = 'Deep link payload check' limit 1) as passed;

select 'N32 the sender is not the recipient' as test,
       (select recipient_id <> '56785678-0000-0000-0000-000000000002'
        from public.notification_queue
        where body = 'Deep link payload check' limit 1) as passed;
