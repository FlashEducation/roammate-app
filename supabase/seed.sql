-- Local development seed data.
-- Trip dates are relative to the day the seed runs, so the deck always shows
-- trips that are still ahead rather than dates that quietly went stale.
-- Creates a handful of auth users (handle_new_user fills in profiles) and then
-- dresses them up as group trips and solo travellers.

-- GoTrue scans several of these token columns into non-nullable Go strings, so
-- a hand-written auth.users row has to set them to '' rather than leave them
-- NULL — otherwise every sign-in fails with "Database error querying schema".
insert into auth.users (
  id, instance_id, aud, role, email, encrypted_password, email_confirmed_at,
  created_at, updated_at, raw_app_meta_data, raw_user_meta_data,
  confirmation_token, recovery_token, email_change, email_change_token_new,
  email_change_token_current, phone_change, phone_change_token,
  reauthentication_token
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
  '', '', '', '', '', '', '', ''
from generate_series(1, 6) g
on conflict do nothing;

with ranked as (
  select id, row_number() over (order by email) as n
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
  is_onboarded = true
from ranked r
join (
  values
    (1, 'Greek Islands Crew', 'Six of us island hopping through the Cyclades. Good people, great places.', null::int, 'GROUP', 6, array['Island Hopping','Beaches','Local Culture','Foodie'], array['Santorini','Naxos','Paros'], '$$', 'Greek Islands Adventure', current_date + 21, current_date + 28, 8),
    (2, 'Croatia Trekking Crew', 'Hiking the Dalmatian coast and swimming after every summit.', null::int, 'GROUP', 5, array['Hiking','Nature','Adventure','Social Vibes'], array['Split','Hvar','Dubrovnik'], '$$', 'Trekking in Croatia', current_date + 45, current_date + 52, 3),
    (3, 'Lisbon Food Week', 'Eating our way across Lisbon and Porto. Pastel de nata count: high.', null::int, 'GROUP', 4, array['Foodie','Nightlife','Local Culture'], array['Lisbon','Porto'], '$$$', 'Lisbon Food Week', current_date + 80, current_date + 87, 2),
    (4, 'Alex', 'Solo traveller, 3 continents this year. Always up for a sunrise hike.', 28, 'SOLO', null, array['Backpacking','Budget','Adventure'], array['Greece','Croatia','Albania'], '$', null, null, null, null),
    (5, 'Maya', 'Photographer chasing good light and better street food.', 31, 'SOLO', null, array['Foodie','Local Culture','Luxury'], array['Japan','Vietnam','Portugal'], '$$$', null, null, null, null),
    (6, 'Sam', 'Remote worker splitting long stays. Looking for people to share costs with.', 26, 'SOLO', null, array['Budget','Backpacking','Nightlife'], array['Mexico City','Medellin','Lisbon'], '$', null, null, null, null)
) as v (n, full_name, bio, age, profile_type, group_size, travel_styles, destinations, budget_range, trip_title, trip_start_date, trip_end_date, spots_available)
  on v.n = r.n
where p.id = r.id;
