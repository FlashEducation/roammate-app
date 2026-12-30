\set ON_ERROR_STOP on
\pset pager off
reset role; reset app.current_user_id;

-- Migration 32: a block reaches shared trips, a report keeps the conversation
-- it is about, and the organizer's vote counts.

insert into auth.users (id,email)
select ('e3000000-0000-0000-0000-00000000000'||n)::uuid, 'e'||n||'@t' from generate_series(1,7) n;
update public.profiles set full_name='E'||right(id::text,1),profile_type='SOLO',age=30,is_onboarded=true
 where id::text like 'e3000000%';

create temp table e_ctx (k text primary key, v uuid);
grant all on e_ctx to authenticated;
create function pg_temp.u(n int) returns uuid language sql as
  $$ select ('e3000000-0000-0000-0000-00000000000'||n)::uuid $$;
create function pg_temp.x(p text) returns uuid language sql as $$ select v from e_ctx where k=p $$;

-- ---------------------------------------------------------------------------
-- The organizer votes.
-- ---------------------------------------------------------------------------
set app.current_user_id='e3000000-0000-0000-0000-000000000001';
insert into e_ctx select 'vet', public.create_trip('Vet','{Malta}','{}','$$',null,null,6,true,null);

set app.current_user_id='e3000000-0000-0000-0000-000000000002';
select 'E1 the first traveler to ask waits for the organizer' as test,
       (select status='PENDING_VOTE' from public.join_trip(pg_temp.x('vet'))) as passed;
select 'E2 the organizer is told' as test,
       exists (select 1 from public.notification_queue where recipient_id=pg_temp.u(1) and kind='TRIP_INVITE') as passed;

set app.current_user_id='e3000000-0000-0000-0000-000000000001';
select 'E3 the organizer sees one answer is needed, theirs' as test,
       (select required=1 and approvals=0 and my_vote is null from public.list_trip_invites()) as passed;
select 'E4 the organizer''s yes seats them' as test,
       (select public.vote_on_trip_invite(invite_id,true)='APPROVED' from public.list_trip_invites()) as passed;
select 'E5 and they are aboard' as test, public.is_trip_member(pg_temp.x('vet'),pg_temp.u(2)) as passed;

set app.current_user_id='e3000000-0000-0000-0000-000000000003';
select status from public.join_trip(pg_temp.x('vet'));
set app.current_user_id='e3000000-0000-0000-0000-000000000002';
select 'E6 a member''s yes alone does not carry it' as test,
       (select public.vote_on_trip_invite(invite_id,true)='PENDING' from public.list_trip_invites()) as passed;
set app.current_user_id='e3000000-0000-0000-0000-000000000001';
select 'E7 the organizer''s no settles it' as test,
       (select public.vote_on_trip_invite(invite_id,false)='DECLINED' from public.list_trip_invites()) as passed;
select 'E8 and nobody was added' as test, not public.is_trip_member(pg_temp.x('vet'),pg_temp.u(3)) as passed;

insert into e_ctx select 'inv', public.invite_to_trip(pg_temp.x('vet'),pg_temp.u(4));
set app.current_user_id='e3000000-0000-0000-0000-000000000004';
select public.respond_to_trip_invite(pg_temp.x('inv'),true);
set app.current_user_id='e3000000-0000-0000-0000-000000000001';
select 'E9 inviting somebody is already the organizer''s yes' as test,
       (select required=2 and approvals=1 and my_vote from public.list_trip_invites()) as passed;
set app.current_user_id='e3000000-0000-0000-0000-000000000002';
select 'E10 so the last member''s yes carries it' as test,
       (select public.vote_on_trip_invite(invite_id,true)='APPROVED' from public.list_trip_invites()) as passed;

-- ---------------------------------------------------------------------------
-- Blocks, on a trip of 1 (organizer), 2, 4 and 5.
-- ---------------------------------------------------------------------------
reset app.current_user_id;
insert into public.trip_members (group_id,member_id) values (pg_temp.x('vet'),pg_temp.u(5));
insert into public.messages (group_id,sender_id,content)
select pg_temp.x('vet'), pg_temp.u(n), 'from '||n from unnest(array[1,2,4,5]) n;

insert into public.blocks (blocker_id,blocked_id) values (pg_temp.u(2),pg_temp.u(4));
select 'E11 travelers on somebody else''s trip both stay aboard' as test,
       public.is_trip_member(pg_temp.x('vet'),pg_temp.u(2)) and public.is_trip_member(pg_temp.x('vet'),pg_temp.u(4)) as passed;

set role authenticated;
set app.current_user_id='e3000000-0000-0000-0000-000000000002';
select 'E12 the blocker no longer reads the other''s messages' as test,
       (select count(*)=3 and bool_and(sender_id<>pg_temp.u(4)) from public.messages where group_id=pg_temp.x('vet')) as passed;
set app.current_user_id='e3000000-0000-0000-0000-000000000004';
select 'E13 nor the other way round' as test,
       (select count(*)=3 and bool_and(sender_id<>pg_temp.u(2)) from public.messages where group_id=pg_temp.x('vet')) as passed;
set app.current_user_id='e3000000-0000-0000-0000-000000000005';
select 'E14 everyone else reads everything' as test,
       (select count(*)=4 from public.messages where group_id=pg_temp.x('vet')) as passed;
reset role;

delete from public.notification_queue;
insert into public.messages (group_id,sender_id,content) values (pg_temp.x('vet'),pg_temp.u(4),'psst');
select 'E15 and a blocked traveler''s message notifies only the others' as test,
       (select array_agg(recipient_id order by recipient_id)=array[pg_temp.u(1),pg_temp.u(5)] from public.notification_queue) as passed;

insert into public.blocks (blocker_id,blocked_id) values (pg_temp.u(5),pg_temp.u(1));
select 'E16 blocking the organizer takes you off their trip' as test,
       not public.is_trip_member(pg_temp.x('vet'),pg_temp.u(5)) as passed;
insert into public.blocks (blocker_id,blocked_id) values (pg_temp.u(1),pg_temp.u(4));
select 'E17 an organizer blocking a traveler takes them off' as test,
       not public.is_trip_member(pg_temp.x('vet'),pg_temp.u(4)) as passed;

-- ---------------------------------------------------------------------------
-- Reports.
-- ---------------------------------------------------------------------------
insert into public.matches (user1_id,user2_id) values (pg_temp.u(6),pg_temp.u(7));
insert into e_ctx select 'match', id from public.matches where user1_id=pg_temp.u(6);
insert into public.messages (match_id,sender_id,content) values
  (pg_temp.x('match'),pg_temp.u(6),'hello'),(pg_temp.x('match'),pg_temp.u(7),'something awful');

set role authenticated;
set app.current_user_id='e3000000-0000-0000-0000-000000000006';
insert into public.reports (reporter_id,reported_id,match_id,reason,conversation)
values (pg_temp.u(6),pg_temp.u(7),pg_temp.x('match'),'HARASSMENT','["forged"]');
insert into public.blocks (blocker_id,blocked_id) values (pg_temp.u(6),pg_temp.u(7));
reset role;
select 'E18 report and block deletes the chat' as test,
       (select count(*)=0 from public.messages where match_id=pg_temp.x('match')) as passed;
select 'E19 and the report still holds the real conversation' as test,
       (select jsonb_array_length(conversation)=2 and conversation->1->>'content'='something awful'
          from public.reports where reporter_id=pg_temp.u(6)) as passed;

set role authenticated;
set app.current_user_id='e3000000-0000-0000-0000-000000000002';
insert into public.reports (reporter_id,reported_id,trip_id,reason)
values (pg_temp.u(2),pg_temp.u(1),pg_temp.x('vet'),'SPAM_OR_SCAM');
set app.current_user_id='e3000000-0000-0000-0000-000000000003';
insert into public.reports (reporter_id,reported_id,trip_id,reason)
values (pg_temp.u(3),pg_temp.u(1),pg_temp.x('vet'),'SPAM_OR_SCAM');
do $$
begin
  perform public.is_blocked_pair(pg_temp.u(6),pg_temp.u(7));
  raise exception 'SHOULD_HAVE_FAILED';
exception when insufficient_privilege then null;
end $$;
reset role;
select 'E20 a trip report holds only the two people''s messages' as test,
       (select jsonb_array_length(conversation)=2 from public.reports where reporter_id=pg_temp.u(2)) as passed;
select 'E21 naming a trip you are not on copies nothing' as test,
       (select conversation is null from public.reports where reporter_id=pg_temp.u(3)) as passed;

select 'E22 a client cannot call the functions that seat a traveler' as test,
       not has_function_privilege('authenticated','public.complete_trip_join(uuid,uuid)','execute')
       and not has_function_privilege('authenticated','public.request_or_join_trip(uuid,uuid,boolean)','execute')
       and not has_function_privilege('authenticated','public.resolve_trip_invite(uuid)','execute') as passed;
