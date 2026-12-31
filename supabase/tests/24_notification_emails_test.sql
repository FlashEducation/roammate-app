\set ON_ERROR_STOP on
\pset pager off
reset role; reset app.current_user_id;
delete from public.notification_queue;

insert into auth.users (id, email, email_confirmed_at) values
  ('f6000000-0000-0000-0000-000000000001','ea@t', now()),
  ('f6000000-0000-0000-0000-000000000002','eb@t', now()),
  ('f6000000-0000-0000-0000-000000000003','ec@t', null);
insert into public.profiles (id, full_name) values
  ('f6000000-0000-0000-0000-000000000001','Ana'),
  ('f6000000-0000-0000-0000-000000000002','Ben'),
  ('f6000000-0000-0000-0000-000000000003','Cy')
  on conflict (id) do update set full_name = excluded.full_name;

-- Ben's swipe makes the match, so only Ana needs telling.
set app.current_user_id = 'f6000000-0000-0000-0000-000000000002';
insert into public.matches (id, user1_id, user2_id) values
  ('f6000000-0000-0000-0000-0000000000aa','f6000000-0000-0000-0000-000000000001','f6000000-0000-0000-0000-000000000002');
select 'E1 nothing is sent straight away' as test,
       (select count(*) = 0 from public.claim_notification_emails()) as passed;
update public.notification_queue set created_at = now() - interval '3 minutes';
create temp table got as select * from public.claim_notification_emails();
select 'E2 a match emails the other person, not whoever just swiped' as test,
       (select count(*) = 1 and min(email) = 'ea@t' from got) as passed;
select 'E3 and is not claimed twice' as test,
       (select count(*) = 0 from public.claim_notification_emails()) as passed;
delete from public.notification_queue;

-- Two messages, one email; a push token makes no difference.
insert into public.push_tokens (token, profile_id, platform)
  values ('ExponentPushToken[email]', 'f6000000-0000-0000-0000-000000000001', 'ios');
create or replace function pg_temp.say(p_from uuid, p_text text, p_ago interval) returns void language plpgsql as $$
begin
  perform set_config('app.current_user_id', p_from::text, false);
  insert into public.messages (match_id, sender_id, content, created_at)
    values ('f6000000-0000-0000-0000-0000000000aa', p_from, p_text, now() - p_ago);
  update public.notification_queue set created_at = now() - p_ago
    where body = left(p_text, 120);
end $$;
select pg_temp.say('f6000000-0000-0000-0000-000000000002', 'one', '7 minutes');
select pg_temp.say('f6000000-0000-0000-0000-000000000002', 'two', '4 minutes');
truncate got; insert into got select * from public.claim_notification_emails();
select 'E4 two messages make one email, on a phone too' as test,
       (select count(*) = 1 and min(jsonb_array_length(items)) = 2 from got) as passed;
update public.notification_queue set email_state = 'SENT' where email_state = 'SENDING';

update public.notification_queue set emailed_at = now() - interval '1 hour' where emailed_at is not null;
select pg_temp.say('f6000000-0000-0000-0000-000000000002', 'three', '6 minutes');
select 'E5 an unopened chat is not emailed about again the same day' as test,
       (select count(*) = 0 from public.claim_notification_emails()) as passed;

-- Opened, then a new message.
set role authenticated; set app.current_user_id = 'f6000000-0000-0000-0000-000000000001';
select public.mark_thread_seen('f6000000-0000-0000-0000-0000000000aa');
reset role;
update public.thread_seen set seen_at = now() - interval '30 minutes';
select pg_temp.say('f6000000-0000-0000-0000-000000000002', 'four', '6 minutes');
select 'E6 once opened, the next message is' as test,
       (select count(*) = 1 from public.claim_notification_emails()) as passed;
delete from public.notification_queue;
select pg_temp.say('f6000000-0000-0000-0000-000000000002', 'five', '6 minutes');
update public.thread_seen set seen_at = now();
select 'E7 a message already read is not' as test,
       (select count(*) = 0 from public.claim_notification_emails()) as passed;
delete from public.thread_seen; delete from public.notification_queue;

select pg_temp.say('f6000000-0000-0000-0000-000000000002', 'oops', '6 minutes');
update public.messages set content = '', deleted_at = now() where content = 'oops';
select 'E8 nor one that was taken back' as test,
       (select count(*) = 0 from public.claim_notification_emails()) as passed;
delete from public.notification_queue;

-- Preferences.
set role authenticated; set app.current_user_id = 'f6000000-0000-0000-0000-000000000001';
select public.set_my_email_preferences(false, true);
select 'E9 a traveler cannot read the table of tokens' as test,
       not has_table_privilege('authenticated', 'public.email_preferences', 'select') as passed;
reset role;
select pg_temp.say('f6000000-0000-0000-0000-000000000002', 'six', '6 minutes');
select 'E10 message emails can be turned off' as test,
       (select count(*) = 0 from public.claim_notification_emails()) as passed;
select token as tok from public.email_preferences
  where profile_id = 'f6000000-0000-0000-0000-000000000001' \gset
set role anon;
select 'E11 the link in an email works signed out' as test,
       public.set_email_preferences_by_token(:'tok', true, false) as passed;
select 'E12 and a made-up one does nothing' as test,
       not public.set_email_preferences_by_token(gen_random_uuid(), false, false) as passed;
reset role;
select 'E13 and it changed only that person' as test,
       (select count(*) = 1 from public.email_preferences where not activity and messages) as passed;
delete from public.notification_queue;

-- Limits, blocks and unconfirmed addresses.
select pg_temp.say('f6000000-0000-0000-0000-000000000002', 'seven', '6 minutes');
select 'E14 the daily ceiling holds, and keeps it for later' as test,
       (select count(*) = 0 from public.claim_notification_emails(20, 0))
       and (select count(*) = 1 from public.notification_queue where email_state = 'DUE') as passed;
insert into public.blocks (blocker_id, blocked_id)
  values ('f6000000-0000-0000-0000-000000000001','f6000000-0000-0000-0000-000000000002');
select 'E15 nothing from somebody you blocked' as test,
       (select count(*) = 0 from public.claim_notification_emails()) as passed;
delete from public.notification_queue;
reset app.current_user_id;
insert into public.notification_queue (recipient_id, kind, title, body, created_at)
  values ('f6000000-0000-0000-0000-000000000003', 'MATCH', 't', 'b', now() - interval '1 hour');
select 'E16 nothing to an address nobody confirmed' as test,
       (select count(*) = 0 from public.claim_notification_emails()) as passed;
select 'E17 only the server can claim' as test,
       not has_function_privilege('authenticated', 'public.claim_notification_emails(integer, integer)', 'execute') as passed;
select 'E18 no chat of somebody else can be marked' as test, (
  select count(*) = 0 from public.thread_seen) as passed;
delete from public.notification_queue;
delete from auth.users where id::text like 'f6000000%';
