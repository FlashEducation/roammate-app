-- Sample world for the App Review demo account.
--
-- Unlike seed.sql this is meant for the hosted project, so nobody here can sign
-- in: no passwords, and addresses that cannot receive mail. Photos are scenery
-- from picsum.photos, never faces, because these are not real people.
--
-- Replace __DEMO_ID__ with the demo account's id, then run it with the service
-- role (`supabase db query --linked -f`). It is one block: all of it lands or
-- none does. Re-running replaces its own rows and refreshes the dates. It sends
-- no notifications and no email.
--
-- To remove every sample row (trips, chats, matches and costs go with them):
--   delete from public.trips where id = '5eed0000-0000-4000-8000-000000000101';
--   delete from auth.users where id::text like '5eed0000-0000-4000-8000-%';
do $seed$
declare
  v_demo  uuid := '__DEMO_ID__';
  v_queue bigint;
  v_id    uuid;
  r       record;
  -- One statement cannot call a helper that does not exist yet, so ids are
  -- built from this prefix: 1-12 travelers, 21-26 groups, 101-104 trips.
  c       constant text := '5eed0000-0000-4000-8000-000000000';
  pic     constant text := 'https://picsum.photos/id/';
begin
  if not exists (select 1 from public.profiles where id = v_demo and is_onboarded) then
    raise exception 'The demo account is missing or has not finished setup';
  end if;
  select coalesce(max(id), 0) into v_queue from public.notification_queue;

  delete from public.trips where id = (c || '101')::uuid;
  delete from auth.users where id::text like '5eed0000-0000-4000-8000-%';

  insert into auth.users (
    id, instance_id, aud, role, email, encrypted_password, email_confirmed_at,
    created_at, updated_at, raw_app_meta_data, raw_user_meta_data,
    confirmation_token, recovery_token, email_change, email_change_token_new,
    email_change_token_current, phone_change, phone_change_token,
    reauthentication_token)
  select (c || lpad(n::text, 3, '0'))::uuid, '00000000-0000-0000-0000-000000000000',
         'authenticated', 'authenticated', 'review-sample-' || n || '@roamsquad.invalid', '',
         now(), now(), now(), '{"provider":"email","providers":["email"]}'::jsonb, '{}'::jsonb,
         '', '', '', '', '', '', '', ''
  from (select generate_series(1, 12) union all select generate_series(21, 26)) g(n);

  -- Travelers.
  for r in select * from (values
    (1,  'Hana',   29, 'Planning trips around temples, trains and noodle bars.',  '{Japan,Portugal}',   '{Foodie,"Local Culture"}',    '$$',  142, 57),
    (2,  'Leo',    33, 'Long walks, small towns and one very good camera.',       '{Portugal,Spain}',   '{Hiking,"Local Culture"}',    '$$',  76, 17),
    (3,  'Priya',  27, 'Teacher with a free summer and a list of beaches.',       '{Portugal,Greece}',  '{Beaches,"Social Vibes"}',    '$$',  12, 100),
    (4,  'Tomas',  31, 'I do the driving if someone else does the playlist.',     '{Iceland,Norway}',   '{Adventure,Nature}',          '$$$', 11, 166),
    (5,  'Amira',  35, 'Markets in the morning, museums after lunch.',            '{Morocco,Italy}',    '{Foodie,"Local Culture"}',    '$$$', 78, 42),
    (6,  'Jonah',  26, 'Hostels, night buses and a deck of cards.',               '{Vietnam,Thailand}', '{Backpacking,Budget}',        '$',   155, 77),
    (7,  'Sofia',  30, 'Will hike anything with a view at the top.',              '{Peru,Portugal}',    '{Hiking,Adventure}',          '$$',  29, 28),
    (8,  'Kwame',  38, 'Two weeks off and a list far too long for it.',           '{Portugal,Morocco}', '{Foodie,Beaches}',            '$$$', 37, 16),
    (9,  'Elin',   28, 'Cold water swimmer. Yes, really.',                        '{Iceland,Norway}',   '{Nature,Adventure}',          '$$',  15, 13),
    (10, 'Mateo',  32, 'Happy to share costs, stories and snacks.',               '{Peru,Mexico}',      '{Backpacking,Foodie}',        '$',   110, 103),
    (11, 'Noor',   34, 'Ferries over flights whenever there is a choice.',        '{Greece,Croatia}',   '{"Island Hopping",Beaches}',  '$$',  124, 14),
    (12, 'Caleb',  29, 'Remote worker, one carry-on, always near a cafe.',        '{Portugal,Vietnam}', '{Budget,"Social Vibes"}',     '$$',  42, 164)
  ) v(n, name, age, bio, places, styles, budget, p1, p2) loop
    update public.profiles set
      full_name = r.name, age = r.age, bio = r.bio, profile_type = 'SOLO',
      destinations = r.places::text[], travel_styles = r.styles::text[], budget_range = r.budget,
      available_from = current_date + 20, available_to = current_date + 200,
      avatar_url = pic || r.p1 || '/900/900', photos = array[pic || r.p2 || '/900/900'],
      is_onboarded = true, created_at = now() - make_interval(days => r.n)
    where id = (c || lpad(r.n::text, 3, '0'))::uuid;
  end loop;

  -- Group trips: the Discover deck.
  for r in select * from (values
    (21, 'Cyclades Crew',     'Cyclades by Ferry',        'Four islands, slow boats, no early mornings.',               '{Santorini,Naxos,Greece}',     '{"Island Hopping",Beaches}',  '$$',  6, 75, 11, 49,  16, '{3,11}'),
    (22, 'Ring Road Crew',    'Iceland Ring Road',        'One car, ten days, and a hot spring most evenings.',         '{Reykjavik,Vik,Iceland}',      '{Adventure,Nature}',          '$$$', 5, 95, 10, 15,  11, '{4,9}'),
    (23, 'Andes Hikers',      'High Trails of Peru',      'Two days to adjust to the altitude, then four on the trail.', '{Cusco,"Sacred Valley",Peru}', '{Hiking,Adventure}',         '$$',  8, 120, 12, 29, 166, '{7,10}'),
    (24, 'Canal Towns Club',  'Canals and Castles',       'Boats, bikes and one castle a day.',                         '{Bruges,Ghent,Belgium}',       '{"Local Culture",Foodie}',    '$$',  6, 60, 6,  164, 142, '{5}'),
    (25, 'Tuscany Table',     'Tuscany, Slowly',          'A farmhouse, a long table and a cooking class.',             '{Siena,Florence,Italy}',       '{Foodie,"Local Culture"}',    '$$$', 7, 140, 8, 116, 165, '{1,5,8}'),
    (26, 'Lake District Few', 'Lakes and Mountain Huts',  'Easy hiking by day, board games by night.',                  '{Bled,Bohinj,Slovenia}',       '{Hiking,Nature}',             '$$',  5, 160, 7, 128, 10,  '{2}')
  ) v(n, name, title, bio, places, styles, budget, seats, starts, nights, p1, p2, crew) loop
    v_id := (c || lpad(r.n::text, 3, '0'))::uuid;
    update public.profiles set
      full_name = r.name, bio = r.bio, profile_type = 'GROUP', trip_title = r.title,
      destinations = r.places::text[], travel_styles = r.styles::text[], budget_range = r.budget,
      trip_capacity = r.seats, trip_start_date = current_date + r.starts,
      trip_end_date = current_date + r.starts + r.nights,
      avatar_url = pic || r.p1 || '/900/900', photos = array[pic || r.p2 || '/900/900'],
      is_onboarded = true, created_at = now() - make_interval(hours => r.n)
    where id = v_id;
    insert into public.trip_members (group_id, member_id)
    select v_id, (c || lpad(m::text, 3, '0'))::uuid from unnest(r.crew::int[]) m;
  end loop;

  -- Trips run by travelers: one the demo account organizes, three to join.
  for r in select * from (values
    (101, 0,  'Algarve Road Trip',    '{Lagos,Faro,Portugal}',        '{Beaches,Foodie}',           '$$',  6, 50, 8,  12,  true,  '{2,3}'),
    (102, 6,  'Hanoi to Hoi An',      '{Hanoi,"Hoi An",Vietnam}',     '{Backpacking,Budget}',       '$',   6, 80, 14, 77,  false, '{12}'),
    (103, 9,  'Fjords by Kayak',      '{Bergen,Flam,Norway}',         '{Nature,Adventure}',         '$$$', 5, 150, 7, 128, true,  '{4}'),
    (104, 1,  'Rail and Ramen',       '{Kyoto,Osaka,Japan}',          '{Foodie,"Local Culture"}',   '$$',  6, 100, 9, 155, false, '{5}')
  ) v(n, org, title, places, styles, budget, seats, starts, nights, p1, vet, crew) loop
    insert into public.trips (id, organizer_id, title, avatar_url, destinations, travel_styles,
                              budget_range, start_date, end_date, capacity, vet_new_joiners)
    values ((c || r.n)::uuid,
            case when r.org = 0 then v_demo else (c || lpad(r.org::text, 3, '0'))::uuid end,
            r.title, pic || r.p1 || '/900/900', r.places::text[], r.styles::text[], r.budget,
            current_date + r.starts, current_date + r.starts + r.nights, r.seats, r.vet);
    insert into public.trip_members (group_id, member_id)
    select (c || r.n)::uuid, (c || lpad(m::text, 3, '0'))::uuid from unnest(r.crew::int[]) m;
  end loop;

  -- The demo account's own card, wherever it is still blank.
  update public.profiles set
    avatar_url     = coalesce(avatar_url, pic || '58/900/900'),
    photos         = case when coalesce(array_length(photos, 1), 0) = 0
                          then array[pic || '37/900/900'] else photos end,
    available_from = coalesce(available_from, current_date + 20),
    available_to   = coalesce(available_to, current_date + 200)
  where id = v_demo;

  -- It is already aboard one group trip...
  insert into public.trip_members (group_id, member_id) values ((c || '021')::uuid, v_demo);
  -- ...and matched with that trip, its own crew and one more traveler.
  insert into public.matches (user1_id, user2_id)
  select least(v_demo, o), greatest(v_demo, o)
  from (select (c || x)::uuid o from unnest(array['021', '002', '003', '012']) x) q
  on conflict do nothing;

  insert into public.messages (match_id, sender_id, content, created_at)
  select m.id, case when v.mine then v_demo else o.id end, v.body, now() - v.ago
  from (values
    ('002', false, 'I found a place in Lagos with a kitchen and a roof terrace.',  interval '26 hours'),
    ('002', true,  'That looks perfect. Is it walkable to the beach?',             interval '25 hours'),
    ('002', false, 'Ten minutes down the hill. The way back up is the hard part.', interval '24 hours'),
    ('012', false, 'Hey! I saw Lisbon is next for you. When are you thinking?',    interval '9 hours'),
    ('012', true,  'Late winter, before it gets busy. You?',                       interval '8 hours'),
    ('012', false, 'Same. I can work from anywhere, so I am flexible on dates.',   interval '3 hours')
  ) v(who, mine, body, ago)
  cross join lateral (select (c || v.who)::uuid id) o
  join public.matches m on m.user1_id = least(v_demo, o.id) and m.user2_id = greatest(v_demo, o.id);

  insert into public.messages (group_id, sender_id, content, created_at)
  select (c || v.trip)::uuid, case when v.who = '' then v_demo else (c || v.who)::uuid end, v.body, now() - v.ago
  from (values
    ('101', '002', 'Car is booked. Small, but it has air conditioning.',           interval '2 days'),
    ('101', '003', 'I made a list of beaches. It is a long list.',                 interval '47 hours'),
    ('101', '',    'Send it over. We can pick one a day.',                         interval '46 hours'),
    ('101', '003', 'Also, Sofia asked to join us. I think we would get on well.',  interval '5 hours'),
    ('021', '011', 'Ferry times are out. The afternoon boat to Naxos works best.', interval '30 hours'),
    ('021', '003', 'Afternoon is good. No early mornings, as promised.',           interval '29 hours'),
    ('021', '021', 'Welcome aboard! We are choosing a guesthouse this week.',      interval '6 hours')
  ) v(trip, who, body, ago);

  -- Shared costs, split evenly.
  for r in select * from (values
    ('101', '002', 'Rental car deposit',  18000, '{002,003,}'),
    ('101', '',    'First night in Lagos', 24000, '{002,003,}'),
    ('021', '011', 'Ferry tickets',        21600, '{003,011,021,}')
  ) v(trip, payer, what, cents, among) loop
    insert into public.trip_expenses (group_id, payer_id, description, amount_cents, currency)
    values ((c || r.trip)::uuid, case when r.payer = '' then v_demo else (c || r.payer)::uuid end,
            r.what, r.cents, 'USD') returning id into v_id;
    insert into public.trip_expense_shares (expense_id, debtor_id, share_cents)
    select v_id, case when x = '' then v_demo else (c || x)::uuid end,
           r.cents / cardinality(string_to_array(btrim(r.among, '{}'), ','))
    from unnest(string_to_array(btrim(r.among, '{}'), ',')) x;
  end loop;

  -- Sofia is waiting on the demo account: the crew has already said yes.
  insert into public.trip_invites (group_id, solo_id, expires_at)
  values ((c || '101')::uuid, (c || '007')::uuid, now() + interval '60 days') returning id into v_id;
  insert into public.trip_invite_votes (invite_id, voter_id, approve)
  values (v_id, (c || '002')::uuid, true), (v_id, (c || '003')::uuid, true);

  -- An invitation in the inbox. Raised as REVOKED first: only a new PENDING one
  -- is emailed.
  insert into public.trip_personal_invites (trip_id, invitee_id, invited_by, status, message, expires_at)
  values ((c || '104')::uuid, v_demo, (c || '001')::uuid, 'REVOKED',
          'We have a spot, and you look like you enjoy a good noodle bar.', now() + interval '60 days')
  returning id into v_id;
  update public.trip_personal_invites set status = 'PENDING' where id = v_id;

  -- These travelers already like the demo account, so liking back is a match.
  insert into public.swipes (swiper_id, target_id, direction)
  select (c || x)::uuid, v_demo, 'LIKE' from unnest(array['001', '008', '010']) x;

  -- The other groups have liked the demo account too, so its right swipe on one
  -- is a match there and then (a trip has to like you back, 35).
  insert into public.trip_invites (group_id, solo_id, status, resolved_at, expires_at)
  select (c || x)::uuid, v_demo, 'APPROVED', now(), now() + interval '60 days'
  from unnest(array['022', '023', '024', '025', '026']) x;

  -- Already met, so not dealt again. Backdated, to leave today's likes alone.
  -- The trip is a PASS because a like would ask to join it a second time.
  insert into public.swipes (swiper_id, target_id, direction, created_at)
  select v_demo, (c || x)::uuid,
         (case when x = '021' then 'PASS' else 'LIKE' end)::public.swipe_direction,
         now() - interval '3 days'
  from unnest(array['021', '002', '003', '012']) x;

  -- Keep this world to itself: real travelers are never dealt any of it (34).
  update public.profiles set is_sample = true
  where id = v_demo or id::text like '5eed0000-0000-4000-8000-%';

  -- None of this is news to anybody's phone.
  delete from public.notification_queue
  where id > v_queue
    and (recipient_id = v_demo or recipient_id::text like '5eed0000-0000-4000-8000-%');
end
$seed$;
