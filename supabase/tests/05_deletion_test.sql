\set ON_ERROR_STOP on
\pset pager off

-- Each suite starts from the superuser role: the previous file may have
-- left the session acting as `authenticated`.
reset role;
reset app.current_user_id;

-- Account deletion (Guideline 5.1.1) against everything a traveler touches,
-- including a shared ledger that other people still depend on.

insert into auth.users (id, email) values
  ('aaaa1111-0000-0000-0000-000000000001','g@t'),
  ('bbbb2222-0000-0000-0000-000000000002','payer@t'),
  ('cccc3333-0000-0000-0000-000000000003','debtor@t');
update public.profiles set full_name='Crew', profile_type='GROUP', group_size=4, spots_available=3,
  trip_title='T', is_onboarded=true where id='aaaa1111-0000-0000-0000-000000000001';
update public.profiles set full_name='Payer', profile_type='SOLO', age=30, is_onboarded=true where id='bbbb2222-0000-0000-0000-000000000002';
update public.profiles set full_name='Debtor', profile_type='SOLO', age=31, is_onboarded=true where id='cccc3333-0000-0000-0000-000000000003';

insert into public.swipes (swiper_id, target_id, direction) values
  ('bbbb2222-0000-0000-0000-000000000002','aaaa1111-0000-0000-0000-000000000001','LIKE'),
  ('cccc3333-0000-0000-0000-000000000003','aaaa1111-0000-0000-0000-000000000001','LIKE');

-- Since 31 the trip has to agree before anyone is aboard.
select public.test_trip_accepts('aaaa1111-0000-0000-0000-000000000001');

set role authenticated;
set app.current_user_id = 'bbbb2222-0000-0000-0000-000000000002';
select public.add_trip_expense('aaaa1111-0000-0000-0000-000000000001','Ferry',3000,
  array['bbbb2222-0000-0000-0000-000000000002','cccc3333-0000-0000-0000-000000000003','aaaa1111-0000-0000-0000-000000000001']::uuid[]);

-- Posted by the debtor, so act as them: RLS requires sender_id = auth.uid().
set app.current_user_id = 'cccc3333-0000-0000-0000-000000000003';
insert into public.messages (group_id, sender_id, content)
values ('aaaa1111-0000-0000-0000-000000000001','cccc3333-0000-0000-0000-000000000003','see you there');
set app.current_user_id = 'bbbb2222-0000-0000-0000-000000000002';

select 'D0 ledger nets to zero before anyone leaves' as test,
       (select sum(net_cents) = 0 from public.trip_balances('aaaa1111-0000-0000-0000-000000000001')) as passed;

set app.current_user_id = 'cccc3333-0000-0000-0000-000000000003';
select public.delete_my_account();
reset role;

select 'D1 the profile is gone' as test,
       (select count(*) = 0 from public.profiles where id='cccc3333-0000-0000-0000-000000000003') as passed;
select 'D2 their swipes are gone' as test,
       (select count(*) = 0 from public.swipes where swiper_id='cccc3333-0000-0000-0000-000000000003') as passed;
select 'D3 their messages are gone' as test,
       (select count(*) = 0 from public.messages where sender_id='cccc3333-0000-0000-0000-000000000003') as passed;
select 'D4 their trip membership is gone' as test,
       (select count(*) = 0 from public.trip_members where member_id='cccc3333-0000-0000-0000-000000000003') as passed;
select 'D5 their subscription is gone' as test,
       (select count(*) = 0 from public.subscriptions where profile_id='cccc3333-0000-0000-0000-000000000003') as passed;

-- The part that matters to everyone else: a cost the group really incurred
-- must not shrink because one person closed their account.
select 'D6 the expense survives' as test,
       (select count(*) = 1 from public.trip_expenses where group_id='aaaa1111-0000-0000-0000-000000000001') as passed;
select 'D7 shares still sum to the amount charged' as test,
       (select coalesce(sum(s.share_cents),0) = max(e.amount_cents)
          from public.trip_expenses e left join public.trip_expense_shares s on s.expense_id=e.id
          where e.group_id='aaaa1111-0000-0000-0000-000000000001') as passed;
select 'D8 the departed share is unattributed, not deleted' as test,
       (select count(*) = 1 from public.trip_expense_shares where debtor_id is null) as passed;

set role authenticated;
set app.current_user_id = 'bbbb2222-0000-0000-0000-000000000002';
select 'D9 the group can see what a departed traveler still owed' as test,
       (select public.trip_departed_balance('aaaa1111-0000-0000-0000-000000000001') = 1000) as passed;
reset role;
