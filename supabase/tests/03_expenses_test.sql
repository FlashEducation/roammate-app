\set ON_ERROR_STOP on
\pset pager off

-- Each suite starts from the superuser role: the previous file may have
-- left the session acting as `authenticated`.
reset role;
reset app.current_user_id;

-- Shared costs: even splits, the remainder, netting, and who may see a ledger.

insert into auth.users (id, email) values
  ('eeeeeeee-0000-0000-0000-000000000001','grp2@t'),
  ('ffffffff-0000-0000-0000-000000000002','m1@t'),
  ('99999999-0000-0000-0000-000000000003','m2@t'),
  ('88888888-0000-0000-0000-000000000004','outsider@t');
update public.profiles set full_name='Crew2', profile_type='GROUP', group_size=4, spots_available=3,
  trip_title='Split Trip', is_onboarded=true where id='eeeeeeee-0000-0000-0000-000000000001';
update public.profiles set full_name='M1', profile_type='SOLO', age=30, is_onboarded=true where id='ffffffff-0000-0000-0000-000000000002';
update public.profiles set full_name='M2', profile_type='SOLO', age=31, is_onboarded=true where id='99999999-0000-0000-0000-000000000003';
update public.profiles set full_name='Outsider', profile_type='SOLO', age=32, is_onboarded=true where id='88888888-0000-0000-0000-000000000004';

insert into public.swipes (swiper_id, target_id, direction) values
  ('ffffffff-0000-0000-0000-000000000002','eeeeeeee-0000-0000-0000-000000000001','LIKE'),
  ('99999999-0000-0000-0000-000000000003','eeeeeeee-0000-0000-0000-000000000001','LIKE');

-- Since 31 the trip has to agree before anyone is aboard.
select public.test_trip_accepts('eeeeeeee-0000-0000-0000-000000000001');

set role authenticated;
set app.current_user_id = 'ffffffff-0000-0000-0000-000000000002';

-- 10.00 split three ways does not divide evenly: 334 + 333 + 333.
select public.add_trip_expense(
  'eeeeeeee-0000-0000-0000-000000000001', 'Dinner', 1000,
  array['ffffffff-0000-0000-0000-000000000002','99999999-0000-0000-0000-000000000003','eeeeeeee-0000-0000-0000-000000000001']::uuid[]
) as expense_id \gset

select 'E1 shares add up to the amount charged' as test,
       (select sum(share_cents) = 1000 from public.trip_expense_shares where expense_id = :'expense_id') as passed;
select 'E2 the odd cent goes to one debtor, not nowhere' as test,
       (select count(*) = 1 from public.trip_expense_shares where expense_id = :'expense_id' and share_cents = 334) as passed;

select 'E3 payer is net positive by what the others owe' as test,
       (select net_cents = 666 from public.trip_balances('eeeeeeee-0000-0000-0000-000000000001')
          where profile_id = 'ffffffff-0000-0000-0000-000000000002') as passed;
select 'E4 a debtor who paid nothing is net negative' as test,
       (select net_cents = -333 from public.trip_balances('eeeeeeee-0000-0000-0000-000000000001')
          where profile_id = '99999999-0000-0000-0000-000000000003') as passed;
select 'E5 the ledger nets to zero' as test,
       (select sum(net_cents) = 0 from public.trip_balances('eeeeeeee-0000-0000-0000-000000000001')) as passed;

set app.current_user_id = '88888888-0000-0000-0000-000000000004';
select 'E6 a non-member cannot read the ledger' as test,
       (select count(*) = 0 from public.trip_expenses where group_id='eeeeeeee-0000-0000-0000-000000000001') as passed;

do $$
declare ok boolean := false;
begin
  begin
    perform public.add_trip_expense(
      'eeeeeeee-0000-0000-0000-000000000001', 'Sneaky', 500,
      array['ffffffff-0000-0000-0000-000000000002']::uuid[]);
  exception when others then ok := true;
  end;
  raise notice 'E7 a non-member cannot add an expense | passed=%', ok;
end $$;

set app.current_user_id = 'ffffffff-0000-0000-0000-000000000002';
do $$
declare ok boolean := false;
begin
  begin
    perform public.add_trip_expense(
      'eeeeeeee-0000-0000-0000-000000000001', 'Free lunch', 0,
      array['ffffffff-0000-0000-0000-000000000002']::uuid[]);
  exception when others then ok := true;
  end;
  raise notice 'E8 an expense of zero is rejected | passed=%', ok;
end $$;
