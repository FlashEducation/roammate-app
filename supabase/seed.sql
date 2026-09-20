-- Local development seed data.
--
-- 12 group trips and 18 solo travellers — enough to page the deck, exercise
-- both filters and leave plenty left after a long swiping session.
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
  -- Seeded travellers arrive already phone-verified, so the deck shows the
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
  group_size = v.group_size,
  travel_styles = v.travel_styles,
  destinations = v.destinations,
  budget_range = v.budget_range,
  trip_title = v.trip_title,
  trip_start_date = v.trip_start_date,
  trip_end_date = v.trip_end_date,
  spots_available = v.spots_available,
  is_onboarded = true,
  -- Distinct and descending: row 1 is newest, so the deck order is stable.
  created_at = now() - (v.n || ' minutes')::interval
from ranked r
join (
  values
    (1, 'Greek Islands Crew', 'Six of us island hopping through the Cyclades. Good people, great places.', null::int, 'GROUP', 6, array['Island Hopping','Beaches','Local Culture','Foodie'], array['Santorini','Naxos','Paros'], '$$', 'Greek Islands Adventure', current_date + 21, current_date + 28, 8),
    (2, 'Croatia Trekking Crew', 'Hiking the Dalmatian coast and swimming after every summit.', null::int, 'GROUP', 5, array['Hiking','Nature','Adventure','Social Vibes'], array['Split','Hvar','Dubrovnik'], '$$', 'Trekking in Croatia', current_date + 45, current_date + 52, 3),
    (3, 'Lisbon Food Week', 'Eating our way across Lisbon and Porto. Pastel de nata count: high.', null::int, 'GROUP', 4, array['Foodie','Nightlife','Local Culture'], array['Lisbon','Porto'], '$$$', 'Lisbon Food Week', current_date + 80, current_date + 87, 2),
    (4, 'Iceland Ring Road', 'Campervans, waterfalls and absolutely no sleep schedule.', null::int, 'GROUP', 4, array['Adventure','Nature','Hiking'], array['Reykjavik','Vik','Akureyri'], '$$$', 'Iceland Ring Road', current_date + 30, current_date + 40, 2),
    (5, 'Morocco Desert Run', 'Marrakech markets then two nights under the stars in Merzouga.', null::int, 'GROUP', 7, array['Adventure','Local Culture','Budget'], array['Marrakech','Fes','Merzouga'], '$$', 'Sahara & Souks', current_date + 60, current_date + 70, 3),
    (6, 'Japan Cherry Blossom', 'Tokyo to Kyoto by rail, chasing sakura and ramen.', null::int, 'GROUP', 6, array['Local Culture','Foodie','Nature'], array['Tokyo','Kyoto','Osaka'], '$$$', 'Japan in Bloom', current_date + 120, current_date + 134, 1),
    (7, 'Vietnam Coast Riders', 'Motorbiking Hanoi to Ho Chi Minh. Helmets provided, nerves not.', null::int, 'GROUP', 5, array['Adventure','Budget','Backpacking'], array['Hanoi','Hue','Ho Chi Minh City'], '$', 'Vietnam Coast to Coast', current_date + 95, current_date + 112, 4),
    (8, 'Peru Inca Trail', 'Four day trek to Machu Picchu with a rest day in Cusco.', null::int, 'GROUP', 8, array['Hiking','Adventure','Nature'], array['Cusco','Machu Picchu'], '$$', 'Inca Trail Trek', current_date + 75, current_date + 84, 2),
    (9, 'Norway Fjords', 'Chasing aurora above the Arctic Circle in February.', null::int, 'GROUP', 4, array['Nature','Adventure','Luxury'], array['Tromso','Lofoten'], '$$$$', 'Fjords & Northern Lights', current_date + 150, current_date + 160, 2),
    (10, 'Thailand Island Hop', 'Full moon party then somewhere much quieter to recover.', null::int, 'GROUP', 6, array['Beaches','Nightlife','Budget'], array['Koh Phangan','Koh Tao','Krabi'], '$', 'Thai Island Hopping', current_date + 40, current_date + 55, 5),
    (11, 'Colombia Coffee Run', 'Medellin, Salento and every finca in between.', null::int, 'GROUP', 5, array['Foodie','Local Culture','Budget'], array['Medellin','Salento','Cartagena'], '$$', 'Colombia Coffee Trail', current_date + 65, current_date + 78, 3),
    (12, 'Italy Amalfi Crew', 'Boats, lemons and far too much pasta.', null::int, 'GROUP', 6, array['Beaches','Foodie','Luxury'], array['Naples','Positano','Capri'], '$$$', 'Amalfi Coast Summer', current_date + 50, current_date + 58, 2),
    (13, 'Alex', 'Solo traveller, 3 continents this year. Always up for a sunrise hike.', 28, 'SOLO', null, array['Backpacking','Budget','Adventure'], array['Greece','Croatia','Albania'], '$', null, null, null, null),
    (14, 'Maya', 'Photographer chasing good light and better street food.', 31, 'SOLO', null, array['Foodie','Local Culture','Luxury'], array['Japan','Vietnam','Portugal'], '$$$', null, null, null, null),
    (15, 'Sam', 'Remote worker splitting long stays. Looking for people to share costs with.', 26, 'SOLO', null, array['Budget','Backpacking','Nightlife'], array['Mexico','Colombia','Portugal'], '$', null, null, null, null),
    (16, 'Priya', 'Climber and coffee snob. Will detour for good bouldering.', 29, 'SOLO', null, array['Adventure','Hiking','Foodie'], array['Spain','Greece','Thailand'], '$$', null, null, null, null),
    (17, 'Tom', 'Two weeks off a year and I intend to use them properly.', 34, 'SOLO', null, array['Luxury','Beaches','Foodie'], array['Italy','Croatia','Greece'], '$$$$', null, null, null, null),
    (18, 'Yuki', 'First big solo trip. Nervous but going anyway.', 25, 'SOLO', null, array['Budget','Local Culture','Nature'], array['Vietnam','Thailand','Indonesia'], '$', null, null, null, null),
    (19, 'Lena', 'Diving instructor between contracts. Ask me about wrecks.', 30, 'SOLO', null, array['Beaches','Adventure','Nature'], array['Indonesia','Philippines','Egypt'], '$$', null, null, null, null),
    (20, 'Marco', 'Chef. I plan trips entirely around markets.', 27, 'SOLO', null, array['Foodie','Local Culture','Nightlife'], array['Peru','Mexico','Japan'], '$$', null, null, null, null),
    (21, 'Aisha', 'Slow travel only. One city, one month, no rush.', 32, 'SOLO', null, array['Local Culture','Budget','Foodie'], array['Morocco','Turkey','Portugal'], '$$', null, null, null, null),
    (22, 'Ben', 'Just finished uni, have a rail pass and no plan.', 24, 'SOLO', null, array['Backpacking','Budget','Nightlife'], array['Germany','Czechia','Poland'], '$', null, null, null, null),
    (23, 'Sofia', 'Trail runner. Happiest at altitude.', 33, 'SOLO', null, array['Hiking','Nature','Adventure'], array['Peru','Nepal','Norway'], '$$', null, null, null, null),
    (24, 'Kwame', 'Music festivals across three continents this year.', 29, 'SOLO', null, array['Nightlife','Social Vibes','Budget'], array['Spain','Netherlands','Brazil'], '$$', null, null, null, null),
    (25, 'Elena', 'Architect. I travel for buildings and stay for the food.', 35, 'SOLO', null, array['Local Culture','Foodie','Luxury'], array['Italy','Japan','Spain'], '$$$', null, null, null, null),
    (26, 'Diego', 'Surf, sleep, repeat. Cheapest possible everything.', 22, 'SOLO', null, array['Beaches','Budget','Backpacking'], array['Portugal','Morocco','Indonesia'], '$', null, null, null, null),
    (27, 'Hannah', 'Wildlife vet. Safaris are work but I never say no.', 28, 'SOLO', null, array['Nature','Adventure','Local Culture'], array['Kenya','South Africa','Namibia'], '$$$', null, null, null, null),
    (28, 'Omar', 'Long distance cyclist. Panniers, not suitcases.', 31, 'SOLO', null, array['Adventure','Budget','Nature'], array['Turkey','Georgia','Iran'], '$', null, null, null, null),
    (29, 'Freya', 'Yoga teacher doing retreats and cheap flights.', 26, 'SOLO', null, array['Nature','Beaches','Social Vibes'], array['India','Thailand','Greece'], '$$', null, null, null, null),
    (30, 'Luca', 'Ski bum in winter, island hopper in summer.', 30, 'SOLO', null, array['Adventure','Beaches','Nightlife'], array['Austria','Greece','Croatia'], '$$', null, null, null, null)
) as v (n, full_name, bio, age, profile_type, group_size, travel_styles, destinations, budget_range, trip_title, trip_start_date, trip_end_date, spots_available)
  on v.n = r.n
where p.id = r.id;
