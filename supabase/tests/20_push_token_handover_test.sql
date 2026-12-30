\set ON_ERROR_STOP on
\pset pager off

reset role;
reset app.current_user_id;

-- A push token names a phone. Whoever is signed in on it must be the one who
-- gets its notifications, even if the last person never signed out properly.

insert into auth.users (id, email) values
  ('f4000000-0000-0000-0000-000000000001','ta@t'),
  ('f4000000-0000-0000-0000-000000000002','tb@t');

set role authenticated;
set app.current_user_id = 'f4000000-0000-0000-0000-000000000001';
select public.claim_push_token('ExponentPushToken[handover]', 'ios');
select 'T1 signing in registers the phone' as test,
       (select count(*) = 1 from public.push_tokens
          where token = 'ExponentPushToken[handover]') as passed;

set app.current_user_id = 'f4000000-0000-0000-0000-000000000002';
select 'T2 a token is not visible to anybody else' as test,
       (select count(*) = 0 from public.push_tokens
          where token = 'ExponentPushToken[handover]') as passed;
select public.claim_push_token('ExponentPushToken[handover]', 'ios');
select 'T3 the next person to sign in takes the phone over' as test,
       (select count(*) = 1 from public.push_tokens
          where token = 'ExponentPushToken[handover]') as passed;

set app.current_user_id = 'f4000000-0000-0000-0000-000000000001';
select 'T4 and the previous one no longer has it' as test,
       (select count(*) = 0 from public.push_tokens
          where token = 'ExponentPushToken[handover]') as passed;

do $$
begin
  perform public.claim_push_token('not a token', 'ios');
  raise exception 'SHOULD_HAVE_FAILED';
exception when invalid_parameter_value then null;
end $$;
reset role;
reset app.current_user_id;
select 'T5 something that is not a token is refused' as test,
       (select count(*) = 0 from public.push_tokens where token = 'not a token') as passed;
select 'T6 nobody can claim a phone while signed out' as test,
       not has_function_privilege('anon', 'public.claim_push_token(text, text)', 'execute') as passed;
