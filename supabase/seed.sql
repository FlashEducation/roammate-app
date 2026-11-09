-- Local development seed data.
--
-- 12 group trips and 18 solo travelers — enough to page the deck, exercise
-- both filters and leave plenty left after a long swiping session.
--
-- PHOTOS ARE PLACEHOLDERS FROM THIRD-PARTY SERVICES (picsum.photos for the
-- trip covers, randomuser.me for faces). randomuser.me splits its portraits
-- into women/ and men/ pools, so each face can be chosen to suit the name it
-- sits under — pravatar.cc returns an arbitrary face per index, which is how
-- "Freya" ended up as a bearded man holding a camera. They exist so the deck and the trip
-- roster look like the real thing while developing. They are not licensed as
-- your marketing material and the faces are not your users, so never ship them
-- in App Store screenshots or anywhere they would read as real travelers.
--
-- Trip dates are relative to the day the seed runs, so the deck always shows
-- trips that are still ahead rather than dates that quietly went stale.
--
-- Each profile also gets its own created_at. The discovery feed orders by
-- (created_at desc, id desc), and giving every row the same timestamp — which
-- is what a single transaction does — leaves the tie to the planner.

-- GoTrue scans several of these token columns into non-nullable Go strings, so
-- a hand-written auth.users row has to set them to '' rather than leave them
-- NULL — otherwise every sign-in fails with "Database error querying schema".
insert into auth.users (
  id, instance_id, aud, role, email, encrypted_password, email_confirmed_at,
  created_at, updated_at, raw_app_meta_data, raw_user_meta_data,
  confirmation_token, recovery_token, email_change, email_change_token_new,
  email_change_token_current, phone_change, phone_change_token,
  reauthentication_token,
  -- Seeded travelers arrive already phone-verified, so the deck shows the
  -- verification badge the way it will in production. on_auth_user_phone_changed
  -- mirrors this onto profiles.phone_verified.
  phone, phone_confirmed_at
)
select
  gen_random_uuid(),
  '00000000-0000-0000-0000-000000000000',
  'authenticated',
  'authenticated',
  'seed' || g || '@roammate.test',
  crypt('password123', gen_salt('bf')),
  now(), now(), now(),
  '{"provider":"email","providers":["email"]}'::jsonb,
  '{}'::jsonb,
  '', '', '', '', '', '', '', '',
  '+1555' || lpad(g::text, 7, '0'), now()
from generate_series(1, 30) g
on conflict do nothing;

with ranked as (
  select
    id,
    -- seed2 must sort before seed10, so compare the number, not the text.
    row_number() over (
      order by (regexp_replace(split_part(email, '@', 1), '^seed', ''))::int
    ) as n
  from auth.users
  where email like 'seed%@roammate.test'
)
update public.profiles p
set
  full_name = v.full_name,
  bio = v.bio,
  age = v.age,
  profile_type = v.profile_type::public.profile_type,
  travel_styles = v.travel_styles,
  destinations = v.destinations,
  budget_range = v.budget_range,
  trip_title = v.trip_title,
  trip_start_date = v.trip_start_date,
  trip_end_date = v.trip_end_date,
  -- The one occupancy number a human sets. group_size, spots_available and
  -- member_avatars are counted from trip_members by a trigger; assigning them
  -- here is how the card ended up advertising faces belonging to nobody.
  trip_capacity = v.group_size,
  avatar_url = v.avatar_url,
  -- A small gallery so the card's photo paging has something to page through.
  photos = case
    when v.profile_type = 'GROUP' then array[
      'https://picsum.photos/seed/roammate-' || v.n || '-b/900/800',
      'https://picsum.photos/seed/roammate-' || v.n || '-c/900/800'
    ]
    else array[
      'https://picsum.photos/seed/roammate-' || v.n || '-trip/900/800',
      'https://picsum.photos/seed/roammate-' || v.n || '-trip2/900/800'
    ]
  end,
  is_onboarded = true,
  -- Distinct and descending: row 1 is newest, so the deck order is stable.
  created_at = now() - (v.n || ' minutes')::interval
from ranked r
join (
  values
    (1, 'Greek Islands Crew', 'Six of us island hopping through the Cyclades. Good people, great places.', null::int, 'GROUP', 6, array['Island Hopping','Beaches','Local Culture','Foodie'], array['Santorini','Naxos','Paros'], '$$', 'Greek Islands Adventure', current_date + 21, current_date + 28, 8, 'https://picsum.photos/seed/roammate-santorini-blue/900/800'),
    (2, 'Croatia Trekking Crew', 'Hiking the Dalmatian coast and swimming after every summit.', null::int, 'GROUP', 5, array['Hiking','Nature','Adventure','Social Vibes'], array['Split','Hvar','Dubrovnik'], '$$', 'Trekking in Croatia', current_date + 45, current_date + 52, 3, 'https://picsum.photos/seed/roammate-dalmatian-coast/900/800'),
    (3, 'Lisbon Food Week', 'Eating our way across Lisbon and Porto. Pastel de nata count: high.', null::int, 'GROUP', 4, array['Foodie','Nightlife','Local Culture'], array['Lisbon','Porto'], '$$$', 'Lisbon Food Week', current_date + 80, current_date + 87, 2, 'https://picsum.photos/seed/roammate-lisbon-tram/900/800'),
    (4, 'Iceland Ring Road', 'Campervans, waterfalls and absolutely no sleep schedule.', null::int, 'GROUP', 4, array['Adventure','Nature','Hiking'], array['Reykjavik','Vik','Akureyri'], '$$$', 'Iceland Ring Road', current_date + 30, current_date + 40, 2, 'https://picsum.photos/seed/roammate-iceland-falls/900/800'),
    (5, 'Morocco Desert Run', 'Marrakech markets then two nights under the stars in Merzouga.', null::int, 'GROUP', 7, array['Adventure','Local Culture','Budget'], array['Marrakech','Fes','Merzouga'], '$$', 'Sahara & Souks', current_date + 60, current_date + 70, 3, 'https://picsum.photos/seed/roammate-sahara-dunes/900/800'),
    (6, 'Japan Cherry Blossom', 'Tokyo to Kyoto by rail, chasing sakura and ramen.', null::int, 'GROUP', 6, array['Local Culture','Foodie','Nature'], array['Tokyo','Kyoto','Osaka'], '$$$', 'Japan in Bloom', current_date + 120, current_date + 134, 1, 'https://picsum.photos/seed/roammate-kyoto-blossom/900/800'),
    (7, 'Vietnam Coast Riders', 'Motorbiking Hanoi to Ho Chi Minh. Helmets provided, nerves not.', null::int, 'GROUP', 5, array['Adventure','Budget','Backpacking'], array['Hanoi','Hue','Ho Chi Minh City'], '$', 'Vietnam Coast to Coast', current_date + 95, current_date + 112, 4, 'https://picsum.photos/seed/roammate-halong-bay/900/800'),
    (8, 'Peru Inca Trail', 'Four day trek to Machu Picchu with a rest day in Cusco.', null::int, 'GROUP', 8, array['Hiking','Adventure','Nature'], array['Cusco','Machu Picchu'], '$$', 'Inca Trail Trek', current_date + 75, current_date + 84, 2, 'https://picsum.photos/seed/roammate-machu-picchu/900/800'),
    (9, 'Norway Fjords', 'Chasing aurora above the Arctic Circle in February.', null::int, 'GROUP', 4, array['Nature','Adventure','Luxury'], array['Tromso','Lofoten'], '$$$$', 'Fjords & Northern Lights', current_date + 150, current_date + 160, 2, 'https://picsum.photos/seed/roammate-lofoten-aurora/900/800'),
    (10, 'Thailand Island Hop', 'Full moon party then somewhere much quieter to recover.', null::int, 'GROUP', 6, array['Beaches','Nightlife','Budget'], array['Koh Phangan','Koh Tao','Krabi'], '$', 'Thai Island Hopping', current_date + 40, current_date + 55, 5, 'https://picsum.photos/seed/roammate-krabi-longtail/900/800'),
    (11, 'Colombia Coffee Run', 'Medellin, Salento and every finca in between.', null::int, 'GROUP', 5, array['Foodie','Local Culture','Budget'], array['Medellin','Salento','Cartagena'], '$$', 'Colombia Coffee Trail', current_date + 65, current_date + 78, 3, 'https://picsum.photos/seed/roammate-salento-valley/900/800'),
    (12, 'Italy Amalfi Crew', 'Boats, lemons and far too much pasta.', null::int, 'GROUP', 6, array['Beaches','Foodie','Luxury'], array['Naples','Positano','Capri'], '$$$', 'Amalfi Coast Summer', current_date + 50, current_date + 58, 2, 'https://picsum.photos/seed/roammate-amalfi-cliffs/900/800'),
    (13, 'Alex', 'Solo traveler, 3 continents this year. Always up for a sunrise hike.', 28, 'SOLO', null, array['Backpacking','Budget','Adventure'], array['Greece','Croatia','Albania'], '$', null, null, null, null, 'https://randomuser.me/api/portraits/men/11.jpg'),
    (14, 'Maya', 'Photographer chasing good light and better street food.', 31, 'SOLO', null, array['Foodie','Local Culture','Luxury'], array['Japan','Vietnam','Portugal'], '$$$', null, null, null, null, 'https://randomuser.me/api/portraits/women/12.jpg'),
    (15, 'Sam', 'Remote worker splitting long stays. Looking for people to share costs with.', 26, 'SOLO', null, array['Budget','Backpacking','Nightlife'], array['Mexico','Colombia','Portugal'], '$', null, null, null, null, 'https://randomuser.me/api/portraits/men/13.jpg'),
    (16, 'Priya', 'Climber and coffee snob. Will detour for good bouldering.', 29, 'SOLO', null, array['Adventure','Hiking','Foodie'], array['Spain','Greece','Thailand'], '$$', null, null, null, null, 'https://randomuser.me/api/portraits/women/14.jpg'),
    (17, 'Tom', 'Two weeks off a year and I intend to use them properly.', 34, 'SOLO', null, array['Luxury','Beaches','Foodie'], array['Italy','Croatia','Greece'], '$$$$', null, null, null, null, 'https://randomuser.me/api/portraits/men/15.jpg'),
    (18, 'Yuki', 'First big solo trip. Nervous but going anyway.', 25, 'SOLO', null, array['Budget','Local Culture','Nature'], array['Vietnam','Thailand','Indonesia'], '$', null, null, null, null, 'https://randomuser.me/api/portraits/women/16.jpg'),
    (19, 'Lena', 'Diving instructor between contracts. Ask me about wrecks.', 30, 'SOLO', null, array['Beaches','Adventure','Nature'], array['Indonesia','Philippines','Egypt'], '$$', null, null, null, null, 'https://randomuser.me/api/portraits/women/17.jpg'),
    (20, 'Marco', 'Chef. I plan trips entirely around markets.', 27, 'SOLO', null, array['Foodie','Local Culture','Nightlife'], array['Peru','Mexico','Japan'], '$$', null, null, null, null, 'https://randomuser.me/api/portraits/men/18.jpg'),
    (21, 'Aisha', 'Slow travel only. One city, one month, no rush.', 32, 'SOLO', null, array['Local Culture','Budget','Foodie'], array['Morocco','Turkey','Portugal'], '$$', null, null, null, null, 'https://randomuser.me/api/portraits/women/19.jpg'),
    (22, 'Ben', 'Just finished uni, have a rail pass and no plan.', 24, 'SOLO', null, array['Backpacking','Budget','Nightlife'], array['Germany','Czechia','Poland'], '$', null, null, null, null, 'https://randomuser.me/api/portraits/men/20.jpg'),
    (23, 'Sofia', 'Trail runner. Happiest at altitude.', 33, 'SOLO', null, array['Hiking','Nature','Adventure'], array['Peru','Nepal','Norway'], '$$', null, null, null, null, 'https://randomuser.me/api/portraits/women/21.jpg'),
    (24, 'Kwame', 'Music festivals across three continents this year.', 29, 'SOLO', null, array['Nightlife','Social Vibes','Budget'], array['Spain','Netherlands','Brazil'], '$$', null, null, null, null, 'https://randomuser.me/api/portraits/men/22.jpg'),
    (25, 'Elena', 'Architect. I travel for buildings and stay for the food.', 35, 'SOLO', null, array['Local Culture','Foodie','Luxury'], array['Italy','Japan','Spain'], '$$$', null, null, null, null, 'https://randomuser.me/api/portraits/women/23.jpg'),
    (26, 'Diego', 'Surf, sleep, repeat. Cheapest possible everything.', 22, 'SOLO', null, array['Beaches','Budget','Backpacking'], array['Portugal','Morocco','Indonesia'], '$', null, null, null, null, 'https://randomuser.me/api/portraits/men/24.jpg'),
    (27, 'Hannah', 'Wildlife vet. Safaris are work but I never say no.', 28, 'SOLO', null, array['Nature','Adventure','Local Culture'], array['Kenya','South Africa','Namibia'], '$$$', null, null, null, null, 'https://randomuser.me/api/portraits/women/25.jpg'),
    (28, 'Omar', 'Long distance cyclist. Panniers, not suitcases.', 31, 'SOLO', null, array['Adventure','Budget','Nature'], array['Turkey','Georgia','Iran'], '$', null, null, null, null, 'https://randomuser.me/api/portraits/men/26.jpg'),
    (29, 'Freya', 'Yoga teacher doing retreats and cheap flights.', 26, 'SOLO', null, array['Nature','Beaches','Social Vibes'], array['India','Thailand','Greece'], '$$', null, null, null, null, 'https://randomuser.me/api/portraits/women/27.jpg'),
    (30, 'Luca', 'Ski bum in winter, island hopper in summer.', 30, 'SOLO', null, array['Adventure','Beaches','Nightlife'], array['Austria','Greece','Croatia'], '$$', null, null, null, null, 'https://randomuser.me/api/portraits/men/28.jpg')
) as v (n, full_name, bio, age, profile_type, group_size, travel_styles, destinations, budget_range, trip_title, trip_start_date, trip_end_date, spots_available, avatar_url)
  on v.n = r.n
where p.id = r.id;

-- ---------------------------------------------------------------------------
-- A shared vocabulary for destinations.
--
-- The picker offers countries, so a trip created in the app carries countries
-- and overlaps a traveler's list. The fixture wrote evocative city names, which
-- overlap nothing a traveler can pick — so the deck's destination ranking was
-- invisible here however well it worked. The cities stay on the card; the
-- country joins them so the two sides can actually meet.
-- ---------------------------------------------------------------------------
update public.profiles p
set destinations = p.destinations || c.country
from (values
  ('Greek Islands Adventure', 'Greece'),
  ('Trekking in Croatia',     'Croatia'),
  ('Japan in Bloom',          'Japan'),
  ('Iceland Ring Road',       'Iceland'),
  ('Vietnam Coast to Coast', 'Vietnam'),
  ('Sahara & Souks',         'Morocco'),
  ('Inca Trail Trek',        'Peru'),
  ('Lisbon Food Week',        'Portugal'),
  ('Fjords & Northern Lights','Norway'),
  ('Thai Island Hopping',     'Thailand'),
  ('Colombia Coffee Trail',   'Colombia'),
  ('Amalfi Coast Summer',     'Italy')
) as c (title, country)
where p.trip_title = c.title
  and not (c.country = any (p.destinations));

-- ---------------------------------------------------------------------------
-- Travel windows.
--
-- The deck ranks on whether a traveler is free while a trip is running, so a
-- demo where nobody has said when they travel ranks on nothing. Spread across
-- the next few months, with a couple left blank on purpose: somebody who has
-- not said should still appear, just lower.
-- ---------------------------------------------------------------------------
with ranked as (
  select id, row_number() over (order by full_name) as n
  from public.profiles where profile_type = 'SOLO'
)
update public.profiles p
set available_from = current_date + (((r.n % 6) * 15)::int),
    available_to   = current_date + (((r.n % 6) * 15)::int) + 30
from ranked r
where p.id = r.id and r.n % 7 <> 0;

-- ---------------------------------------------------------------------------
-- Real rosters.
--
-- The avatar stack on a trip card, its traveler count and its spots left are
-- all counted from `trip_members`, so a demo with an empty membership table
-- shows every trip as empty however many faces the fixture claimed.
--
-- This used to join people by inserting a right swipe, on the grounds that it
-- exercised the same triggers a real user does. That stopped being true. A
-- solo swiping right on a trip now opens a join poll (migrations 20, 21, 33)
-- instead of joining them, and the poll waits on the crew — so the swipes
-- produced 41 pending invites and nobody aboard, which is exactly the empty
-- roster this block exists to prevent. There is no way for a fixture to clear
-- the poll either: the only eligible voter on a fresh trip is the organizer,
-- and acting as them needs an auth context a seed does not have.
--
-- So membership is written directly, and the invite path is left to the app.
-- Two other things this gets right that the old block did not:
--
--   * it selects trips by title rather than by row_number(). The old version
--     numbered every GROUP profile in the table, so once seed_bulk.sql added
--     seventy more trips the numbers pointed at the wrong rows and the twelve
--     trips below — the ones the deck shows first, being newest — were the
--     only ones left empty.
--   * it leaves at least one seat free on every trip, so each card reads
--     "N spots left" rather than "Trip full".
-- ---------------------------------------------------------------------------
with showcase as (
  select p.id, p.trip_capacity, row_number() over (order by p.trip_title) as t
  from public.profiles p
  where p.profile_type = 'GROUP'
    and p.trip_title = any (array[
      'Greek Islands Adventure','Trekking in Croatia','Lisbon Food Week',
      'Iceland Ring Road','Sahara & Souks','Japan in Bloom',
      'Vietnam Coast to Coast','Inca Trail Trek','Fjords & Northern Lights',
      'Thai Island Hopping','Colombia Coffee Trail','Amalfi Coast Summer'])
),
travelers as (
  -- Keyed on the seeded sign-in addresses rather than on a window over every
  -- SOLO profile, for the same reason as above: bulk data must not shift it.
  select p.id, row_number() over (order by u.email) as s, count(*) over () as total
  from public.profiles p
  join auth.users u on u.id = p.id
  where p.profile_type = 'SOLO' and u.email like 'seed%@roammate.test'
)
insert into public.trip_members (group_id, member_id)
select sc.id, picked.id
from showcase sc
cross join lateral (
  -- Rotated by trip so no two trips show the same four faces.
  select tv.id from travelers tv
  order by (tv.s + sc.t * 5) % tv.total, tv.s
  limit least(greatest(sc.trip_capacity - 2, 2), 5)
) as picked
on conflict do nothing;

-- ---------------------------------------------------------------------------
-- Trip cover photos — the one place to change before App Store screenshots.
--
-- Everything above ships picsum.photos covers, which are fine for development
-- and must never appear in a store listing: they are not licensed as your
-- marketing material, and they are random, so a trekking trip is as likely to
-- be illustrated by a close-up of gravel as by a mountain. A reviewer reading
-- a listing illustrated that way sees an unfinished app, which is the
-- impression Guideline 4.3 punishes.
--
-- Replace the URLs below with your own licensed images — anything publicly
-- reachable works, including a public Supabase Storage bucket — and re-run
-- this file. Leave a row out and that trip keeps its placeholder.
-- ---------------------------------------------------------------------------
update public.profiles p
set photos = array[c.cover] || coalesce(array_remove(p.photos, c.cover), '{}')
from (values
  ('Greek Islands Adventure',  null::text),
  ('Trekking in Croatia',      null),
  ('Lisbon Food Week',         null),
  ('Iceland Ring Road',        null),
  ('Sahara & Souks',           null),
  ('Japan in Bloom',           null),
  ('Vietnam Coast to Coast',   null),
  ('Inca Trail Trek',          null),
  ('Fjords & Northern Lights', null),
  ('Thai Island Hopping',      null),
  ('Colombia Coffee Trail',    null),
  ('Amalfi Coast Summer',      null)
) as c (title, cover)
where p.trip_title = c.title and c.cover is not null;
