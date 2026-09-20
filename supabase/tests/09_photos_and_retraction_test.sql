\set ON_ERROR_STOP on
\pset pager off

reset role;
reset app.current_user_id;

-- A gallery with a ceiling, and taking a message back without erasing it from
-- the moderation queue.

insert into auth.users (id, email) values
  ('e1e1e1e1-0000-0000-0000-000000000001','ph1@t'),
  ('e2e2e2e2-0000-0000-0000-000000000002','ph2@t');
update public.profiles set full_name='Shooter', profile_type='SOLO', age=30, is_onboarded=true where id='e1e1e1e1-0000-0000-0000-000000000001';
update public.profiles set full_name='Other', profile_type='SOLO', age=31, is_onboarded=true where id='e2e2e2e2-0000-0000-0000-000000000002';

do $$
declare ok boolean := false;
begin
  begin
    update public.profiles
    set photos = array['1','2','3','4','5','6','7']
    where id='e1e1e1e1-0000-0000-0000-000000000001';
  exception when check_violation then ok := true;
  end;
  raise notice 'P1 a gallery cannot exceed six photos | passed=%', ok;
end $$;

update public.profiles set photos = array['a','b','c'] where id='e1e1e1e1-0000-0000-0000-000000000001';
select 'P2 a gallery within the limit is kept in order' as test,
       (select photos = array['a','b','c'] from public.profiles
          where id='e1e1e1e1-0000-0000-0000-000000000001') as passed;

-- Two travelers match so they can talk.
insert into public.swipes (swiper_id, target_id, direction) values
  ('e1e1e1e1-0000-0000-0000-000000000001','e2e2e2e2-0000-0000-0000-000000000002','LIKE'),
  ('e2e2e2e2-0000-0000-0000-000000000002','e1e1e1e1-0000-0000-0000-000000000001','LIKE');

set role authenticated;
set app.current_user_id = 'e1e1e1e1-0000-0000-0000-000000000001';
insert into public.messages (match_id, sender_id, content)
select id, 'e1e1e1e1-0000-0000-0000-000000000001', 'regrettable thing'
from public.matches
where user1_id = least('e1e1e1e1-0000-0000-0000-000000000001'::uuid,'e2e2e2e2-0000-0000-0000-000000000002'::uuid)
  and user2_id = greatest('e1e1e1e1-0000-0000-0000-000000000001'::uuid,'e2e2e2e2-0000-0000-0000-000000000002'::uuid);

-- The other person reports it before it is taken back.
set app.current_user_id = 'e2e2e2e2-0000-0000-0000-000000000002';
insert into public.reports (reporter_id, reported_id, reason, message_id, reported_text)
select 'e2e2e2e2-0000-0000-0000-000000000002','e1e1e1e1-0000-0000-0000-000000000001','HARASSMENT',
       m.id, m.content
from public.messages m where m.content = 'regrettable thing';

do $$
declare ok boolean := false;
begin
  begin
    perform public.retract_message((select id from public.messages limit 1));
  exception when others then ok := true;
  end;
  raise notice 'P3 you cannot take back somebody else message | passed=%', ok;
end $$;

set app.current_user_id = 'e1e1e1e1-0000-0000-0000-000000000001';
select public.retract_message((select id from public.messages where content = 'regrettable thing'));

reset role;
select 'P4 the message row survives, emptied and marked' as test,
       (select count(*) = 1 from public.messages
          where deleted_at is not null and content = '') as passed;
select 'P5 the report keeps what was actually said' as test,
       (select count(*) = 1 from public.reports
          where reported_text = 'regrettable thing') as passed;

do $$
declare ok boolean := false;
begin
  begin
    -- Direct deletes are no longer granted; retracting is the only route.
    set local role authenticated;
    perform set_config('app.current_user_id','e1e1e1e1-0000-0000-0000-000000000001', true);
    delete from public.messages;
  exception when insufficient_privilege then ok := true;
  end;
  raise notice 'P6 a message cannot be deleted outright | passed=%', ok;
end $$;
reset role;
