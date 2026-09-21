\set ON_ERROR_STOP on
\pset pager off
reset role; reset app.current_user_id;

insert into auth.users (id,email) values
  ('f1000000-0000-0000-0000-000000000001','fullcrew@t'),
  ('f2000000-0000-0000-0000-000000000002','fa@t'),
  ('f3000000-0000-0000-0000-000000000003','fb@t'),
  ('f4000000-0000-0000-0000-000000000004','fc@t'),
  ('f5000000-0000-0000-0000-000000000005','fd@t');
-- A hung vote only exists when the bar is everyone, so this trip asks for
-- unanimity. The bar is clamped to the people who can answer.
update public.profiles set full_name='FullCrew',profile_type='GROUP',trip_capacity=2,trip_title='Full Trip',is_onboarded=true,approvals_required=50 where id='f1000000-0000-0000-0000-000000000001';
update public.profiles set full_name='FA',profile_type='SOLO',age=30,is_onboarded=true where id='f2000000-0000-0000-0000-000000000002';
update public.profiles set full_name='FB',profile_type='SOLO',age=30,is_onboarded=true where id='f3000000-0000-0000-0000-000000000003';
update public.profiles set full_name='FC',profile_type='SOLO',age=30,is_onboarded=true where id='f4000000-0000-0000-0000-000000000004';
update public.profiles set full_name='FD',profile_type='SOLO',age=30,is_onboarded=true where id='f5000000-0000-0000-0000-000000000005';

-- One seat beside the organizer. FA takes it.
insert into public.swipes(swiper_id,target_id,direction) values ('f2000000-0000-0000-0000-000000000002','f1000000-0000-0000-0000-000000000001','LIKE');

-- The trip has to agree before a seat is taken.
select public.test_trip_accepts('f1000000-0000-0000-0000-000000000001');
select 'F1 the last seat is taken' as test,
       (select spots_available = 0 from public.profiles where id='f1000000-0000-0000-0000-000000000001') as passed;

set role authenticated; set app.current_user_id='f3000000-0000-0000-0000-000000000003';
select 'F2 a full trip is not in the deck' as test,
       (select count(*) = 0 from public.discover_profiles('GROUP',50,0) where id='f1000000-0000-0000-0000-000000000001') as passed;
reset role;

do $$
begin
  begin
    insert into public.swipes(swiper_id,target_id,direction) values ('f3000000-0000-0000-0000-000000000003','f1000000-0000-0000-0000-000000000001','LIKE');
    raise exception 'JOIN_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm <> 'This trip is full' then raise; end if;
  end;
end $$;
select 'F3 a full trip refuses a join, and says so' as test,
       (select count(*) = 1 from public.trip_members where group_id='f1000000-0000-0000-0000-000000000001') as passed;

do $$
begin
  begin
    insert into public.swipes(swiper_id,target_id,direction) values ('f1000000-0000-0000-0000-000000000001','f4000000-0000-0000-0000-000000000004','LIKE');
    raise exception 'PROPOSE_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm <> 'This trip is full' then raise; end if;
  end;
end $$;
-- Scoped to the traveler just proposed: since 31 an ordinary join leaves an
-- approved invite behind, so "no invites at all" is no longer the question.
select 'F4 a full trip cannot propose anyone either' as test,
       (select count(*) = 0 from public.trip_invites
         where group_id='f1000000-0000-0000-0000-000000000001'
           and solo_id='f4000000-0000-0000-0000-000000000004') as passed;

-- A seat frees; the trip is back in the deck and joinable.
update public.profiles set trip_capacity = 4 where id='f1000000-0000-0000-0000-000000000001';
set role authenticated; set app.current_user_id='f3000000-0000-0000-0000-000000000003';
select 'F5 freeing a seat puts the trip back in the deck' as test,
       (select count(*) = 1 from public.discover_profiles('GROUP',50,0) where id='f1000000-0000-0000-0000-000000000001') as passed;
reset role;
insert into public.swipes(swiper_id,target_id,direction) values ('f3000000-0000-0000-0000-000000000003','f1000000-0000-0000-0000-000000000001','LIKE');

-- The trip has to agree before a seat is taken.
select public.test_trip_accepts('f1000000-0000-0000-0000-000000000001');
select 'F6 and the join goes through' as test,
       (select count(*) = 2 from public.trip_members where group_id='f1000000-0000-0000-0000-000000000001') as passed;

-- ---------------------------------------------------------------------------
-- Hung votes. Two aboard (FA, FB). Organizer proposes FC.
-- ---------------------------------------------------------------------------
insert into public.swipes(swiper_id,target_id,direction) values ('f1000000-0000-0000-0000-000000000001','f4000000-0000-0000-0000-000000000004','LIKE');

set role authenticated; set app.current_user_id='f2000000-0000-0000-0000-000000000002';
select public.vote_on_trip_invite((select id from public.trip_invites where solo_id='f4000000-0000-0000-0000-000000000004'),true) into temp hv1;
reset role;
select 'H1 one of two yeses: still pending' as test,
       (select status='PENDING' from public.trip_invites where solo_id='f4000000-0000-0000-0000-000000000004') as passed;

-- FB, who never voted, leaves. Every traveler remaining has agreed — but since
-- 32 the organizer counts too, so the question is theirs to close.
delete from public.trip_members where member_id='f3000000-0000-0000-0000-000000000003';
select 'H2 a non-voter leaving is not enough on its own' as test,
       (select status='PENDING' from public.trip_invites where solo_id='f4000000-0000-0000-0000-000000000004') as passed;

set role authenticated; set app.current_user_id='f1000000-0000-0000-0000-000000000001';
select public.vote_on_trip_invite((select id from public.trip_invites where solo_id='f4000000-0000-0000-0000-000000000004'), true) into temp hv2;
reset role; reset app.current_user_id;

select 'H2b the organizer closes it' as test,
       (select status='APPROVED' from public.trip_invites where solo_id='f4000000-0000-0000-0000-000000000004') as passed;

-- The organizer can withdraw a proposal; nobody else can.
insert into public.swipes(swiper_id,target_id,direction) values ('f1000000-0000-0000-0000-000000000001','f5000000-0000-0000-0000-000000000005','LIKE');

set role authenticated; set app.current_user_id='f2000000-0000-0000-0000-000000000002';
do $$
begin
  begin
    perform public.cancel_trip_invite((select id from public.trip_invites where solo_id='f5000000-0000-0000-0000-000000000005'));
    raise exception 'CANCEL_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm = 'CANCEL_SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
select 'H3 a traveler cannot withdraw the organizer''s proposal' as test, true as passed;
set app.current_user_id='f1000000-0000-0000-0000-000000000001';
select public.cancel_trip_invite((select id from public.trip_invites where solo_id='f5000000-0000-0000-0000-000000000005'));
reset role;
select 'H4 the organizer can' as test,
       (select status='CANCELLED' from public.trip_invites where solo_id='f5000000-0000-0000-0000-000000000005') as passed;

-- A proposal nobody answers lapses instead of blocking the trip forever. FB
-- left above, so the trip reopens the question — the earlier swipe row is
-- still there, so the invite is recreated directly rather than re-swiped.
delete from public.trip_invites where solo_id='f3000000-0000-0000-0000-000000000003';
insert into public.trip_invites (group_id, solo_id)
values ('f1000000-0000-0000-0000-000000000001','f3000000-0000-0000-0000-000000000003');

update public.trip_invites set expires_at = now() - interval '1 minute' where solo_id='f3000000-0000-0000-0000-000000000003' and status='PENDING';
set role authenticated; set app.current_user_id='f2000000-0000-0000-0000-000000000002';
select 'H5 a lapsed proposal is not shown as something to decide' as test,
       (select count(*) = 0 from public.list_trip_invites() where full_name='FB') as passed;
do $$
begin
  begin
    perform public.vote_on_trip_invite((select id from public.trip_invites where solo_id='f3000000-0000-0000-0000-000000000003' and status in ('PENDING','EXPIRED')),true);
    raise exception 'VOTE_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm = 'VOTE_SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
reset role;
-- The refusal above aborts its own subtransaction, so it cannot be the thing
-- that persists the status. What must be durably true is that nobody joined on
-- a lapsed proposal, and that the housekeeping sweep — which runs where it can
-- commit — settles the row when it is next called.
select 'H6 a lapsed proposal never puts anyone aboard' as test,
       (select count(*) = 0 from public.trip_members
         where group_id='f1000000-0000-0000-0000-000000000001'
           and member_id='f3000000-0000-0000-0000-000000000003') as passed;

select public.expire_stale_trip_invites() into temp hv_sweep;
select 'H7 the sweep settles it as EXPIRED' as test,
       (select status='EXPIRED' from public.trip_invites
         where solo_id='f3000000-0000-0000-0000-000000000003') as passed;
select 'H8 and the sweep leaves live proposals alone' as test,
       (select count(*) = 0 from public.trip_invites
         where status='EXPIRED' and expires_at > now()) as passed;
reset role;
