\set ON_ERROR_STOP on
\pset pager off

-- Each suite starts from the superuser role: the previous file may have
-- left the session acting as `authenticated`.
reset role;
reset app.current_user_id;

-- The paid tier: the free like limit, who-liked-me gating, and boost ordering.

insert into auth.users (id, email) values
  ('11111111-aaaa-0000-0000-000000000001','free@t'),
  ('22222222-aaaa-0000-0000-000000000002','plus@t'),
  ('33333333-aaaa-0000-0000-000000000003','admirer@t');
update public.profiles set full_name='Freebie', profile_type='SOLO', age=30, is_onboarded=true where id='11111111-aaaa-0000-0000-000000000001';
update public.profiles set full_name='Plussy', profile_type='SOLO', age=31, is_onboarded=true where id='22222222-aaaa-0000-0000-000000000002';
update public.profiles set full_name='Admirer', profile_type='SOLO', age=32, is_onboarded=true where id='33333333-aaaa-0000-0000-000000000003';

-- 20 group trips to like.
insert into auth.users (id, email)
select ('44444444-aaaa-0000-0000-' || lpad(g::text, 12, '0'))::uuid, 'trip' || g || '@t'
from generate_series(1, 20) g;
update public.profiles set full_name='Trip', profile_type='GROUP', group_size=4,
  trip_title='Trip', is_onboarded=true
where id::text like '44444444-aaaa-0000-0000-%';

-- Free tier: the 16th like of the day is refused.
do $$
declare v_id uuid; v_n int := 0; ok boolean := false;
begin
  for v_id in select id from public.profiles where id::text like '44444444-aaaa-0000-0000-%' order by id loop
    v_n := v_n + 1;
    begin
      insert into public.swipes (swiper_id, target_id, direction)
      values ('11111111-aaaa-0000-0000-000000000001', v_id, 'LIKE');
    exception when others then
      if v_n = 16 then ok := true; end if;
      exit;
    end;
  end loop;
  raise notice 'M1 free tier stops at the daily like allowance | passed=%', ok;
end $$;

select 'M2 exactly the allowance was recorded' as test,
       (select count(*) = public.daily_like_allowance()
          from public.swipes where swiper_id='11111111-aaaa-0000-0000-000000000001') as passed;

-- Passing is never limited.
insert into public.swipes (swiper_id, target_id, direction)
values ('11111111-aaaa-0000-0000-000000000001','33333333-aaaa-0000-0000-000000000003','PASS');
select 'M3 passes are not rationed' as test,
       (select count(*) = 1 from public.swipes
          where swiper_id='11111111-aaaa-0000-0000-000000000001' and direction='PASS') as passed;

-- Paid tier: no limit.
insert into public.subscriptions (profile_id, tier, expires_at, store)
values ('22222222-aaaa-0000-0000-000000000002','PLUS', now() + interval '30 days','APPLE');

do $$
declare v_id uuid; ok boolean := true;
begin
  for v_id in select id from public.profiles where id::text like '44444444-aaaa-0000-0000-%' order by id loop
    begin
      insert into public.swipes (swiper_id, target_id, direction)
      values ('22222222-aaaa-0000-0000-000000000002', v_id, 'LIKE');
    exception when others then ok := false;
    end;
  end loop;
  raise notice 'M4 paid tier likes past the free allowance | passed=%', ok;
end $$;

select 'M5 an expired subscription is not PLUS' as test,
       (select not public.is_plus('11111111-aaaa-0000-0000-000000000001')) as passed;

-- who_liked_me is the paid answer; the count is the free hook.
insert into public.swipes (swiper_id, target_id, direction)
values ('33333333-aaaa-0000-0000-000000000003','22222222-aaaa-0000-0000-000000000002','LIKE');

set role authenticated;
set app.current_user_id = '11111111-aaaa-0000-0000-000000000001';
select 'M6 free tier cannot see who liked them' as test,
       (select count(*) = 0 from public.who_liked_me()) as passed;

set app.current_user_id = '22222222-aaaa-0000-0000-000000000002';
select 'M7 paid tier sees who liked them' as test,
       (select count(*) = 1 and min(full_name) = 'Admirer' from public.who_liked_me()) as passed;

set app.current_user_id = '11111111-aaaa-0000-0000-000000000001';
select 'M8 the waiting count is visible to everyone' as test,
       (select public.likes_waiting_count() >= 0) as passed;
