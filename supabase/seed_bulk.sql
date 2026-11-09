-- Bulk local development seed — 220 generated travelers on top of seed.sql's 30.
--
-- seed.sql writes 30 hand-written profiles with real names and bios; those stay
-- the ones you sign in as, and the Dev sign-in sheet lists them. This file adds
-- volume around them so the deck pages properly, the filters have something to
-- cut, and date-overlap ranking has enough rows to actually rank.
--
-- LOCAL ONLY. Like seed.sql it writes straight into auth.users with a known
-- password, which is a sign-in bypass anywhere that is not your own machine.
-- `supabase db reset` runs seed.sql; run this one after it.
--
-- PHOTOS ARE PLACEHOLDERS from picsum.photos and randomuser.me, same as seed.sql.
-- Not licensed as marketing material, and the faces are not your users — never
-- ship them in App Store screenshots.
--
-- Everything is derived from the row number, so a re-run produces identical
-- data rather than a second random set.

-- ---------------------------------------------------------------------------
-- 1. Auth users: bulk1..bulk220@roammate.test
-- ---------------------------------------------------------------------------
-- GoTrue scans several token columns into non-nullable Go strings, so these
-- must be '' rather than NULL or every sign-in fails with
-- "Database error querying schema". Same reason as seed.sql.
insert into auth.users (
  id, instance_id, aud, role, email, encrypted_password, email_confirmed_at,
  created_at, updated_at, raw_app_meta_data, raw_user_meta_data,
  confirmation_token, recovery_token, email_change, email_change_token_new,
  email_change_token_current, phone_change, phone_change_token,
  reauthentication_token, phone, phone_confirmed_at
)
select
  gen_random_uuid(),
  '00000000-0000-0000-0000-000000000000',
  'authenticated',
  'authenticated',
  'bulk' || g || '@roammate.test',
  crypt('password123', gen_salt('bf')),
  now(), now(), now(),
  '{"provider":"email","providers":["email"]}'::jsonb,
  '{}'::jsonb,
  '', '', '', '', '', '', '', '',
  -- A distinct, obviously fake number each, so phone_verified mirrors true the
  -- way it does for the curated rows. Offset past seed.sql's block, which
  -- already holds +15550000001 upward — auth.users.phone is unique.
  '+1555' || lpad((1000 + g)::text, 7, '0'),
  now()
from generate_series(1, 220) as g
where not exists (
  select 1 from auth.users u where u.email = 'bulk' || g || '@roammate.test'
);

-- ---------------------------------------------------------------------------
-- 2. Profiles
-- ---------------------------------------------------------------------------
-- The handle_new_user trigger has already made an empty profile row for each;
-- this fills it in. Rows 1-70 are trips, 71-220 are solo travelers — solos
-- outnumber trips, which is the shape the real marketplace takes.
with vocab as (
  select
    -- Split by presentation so each face can match the name above it.
    -- randomuser.me serves women/0-99 and men/0-99; pravatar.cc, which this
    -- used before, returns an arbitrary face per index, so names and portraits
    -- disagreed on every card.
    array['Maya','Zara','Ivy','Nora','Ruby','Luna','Iris','Esme','Wren','Freya',
          'Sana','Nadia','Yara','Lila','Amira','Suki','Rhea','Ines','Elsa','Priya'
    ] as women,
    array['Noah','Finn','Leo','Kai','Ezra','Arlo','Milo','Rowan','Otto','Jude',
          'Theo','Felix','Hugo','Oscar','Dmitri','Mateo','Anders','Tomas','Kofi','Rafa'
    ] as men,
    array['Portugal','Japan','Vietnam','Peru','Morocco','Iceland','Greece','Croatia',
          'Thailand','Colombia','Italy','Norway','Mexico','Indonesia','Spain','Georgia',
          'Kenya','Nepal','Turkey','Albania'
    ] as places,
    array['Backpacking','Budget','Adventure','Foodie','Local Culture','Luxury',
          'Hiking','Nature','Beaches','Nightlife','Social Vibes'
    ] as styles,
    array['$','$$','$$$','$$$$'] as budgets,
    array['Coast Run','Ridge Trek','Slow Week','Market Crawl','Island Hop',
          'Rail Loop','Desert Nights','Lake Circuit','Old Town Week','Surf Camp'
    ] as trips
),
ranked as (
  select
    u.id,
    (regexp_replace(u.email, '\D', '', 'g'))::int as n
  from auth.users u
  where u.email like 'bulk%@roammate.test'
)
update public.profiles p
set
  full_name = case
    when r.n <= 70
      then v.places[1 + (r.n * 7) % 20] || ' ' || v.trips[1 + (r.n * 3) % 10]
    -- Even rows are drawn from the women list, odd from the men list, and the
    -- avatar below uses the same parity — so the face always suits the name.
    when r.n % 2 = 0 then v.women[1 + (r.n * 11) % 20]
    else v.men[1 + (r.n * 11) % 20]
  end,
  bio = case
    when r.n <= 70
      then 'A few spots left. We book together and split everything down the middle.'
    else 'Travelling on my own and happy to join a squad that will have me.'
  end,
  age = case when r.n <= 70 then null else 21 + (r.n * 13) % 20 end,
  profile_type = (case when r.n <= 70 then 'GROUP' else 'SOLO' end)::public.profile_type,
  travel_styles = array[
    v.styles[1 + (r.n * 5) % 11],
    v.styles[1 + (r.n * 5 + 3) % 11],
    v.styles[1 + (r.n * 5 + 7) % 11]
  ],
  destinations = array[
    v.places[1 + (r.n * 7) % 20],
    v.places[1 + (r.n * 7 + 5) % 20]
  ],
  budget_range = v.budgets[1 + r.n % 4],
  trip_title = case
    when r.n <= 70
      then v.places[1 + (r.n * 7) % 20] || ' ' || v.trips[1 + (r.n * 3) % 10]
    else null
  end,
  -- Spread across the next six months so date-overlap ranking has range, and
  -- always in the future so the deck never shows a trip that already left.
  trip_start_date = case
    when r.n <= 70 then current_date + (14 + (r.n * 17) % 160) else null
  end,
  trip_end_date = case
    when r.n <= 70 then current_date + (14 + (r.n * 17) % 160) + (5 + r.n % 10) else null
  end,
  -- Only trip_capacity is set by hand; group_size, spots_available and
  -- member_avatars are counted from trip_members by a trigger.
  trip_capacity = case when r.n <= 70 then 4 + r.n % 6 else null end,
  avatar_url = case
    when r.n <= 70 then 'https://picsum.photos/seed/roambulk-' || r.n || '/900/800'
    when r.n % 2 = 0
      then 'https://randomuser.me/api/portraits/women/' || (r.n % 100) || '.jpg'
    else 'https://randomuser.me/api/portraits/men/' || (r.n % 100) || '.jpg'
  end,
  photos = array[
    'https://picsum.photos/seed/roambulk-' || r.n || '-b/900/800',
    'https://picsum.photos/seed/roambulk-' || r.n || '-c/900/800'
  ],
  is_onboarded = true,
  -- Behind the curated 30 (which use minutes), so hand-written rows stay on
  -- top of the deck and the generated volume fills in underneath.
  created_at = now() - ((r.n + 60) || ' minutes')::interval
from ranked r, vocab v
where p.id = r.id;

-- ---------------------------------------------------------------------------
-- 3. Put travelers aboard the generated trips
-- ---------------------------------------------------------------------------
-- Without members a trip card shows an empty roster, and the vote mechanic has
-- nobody to ask. Each generated trip gets 2-4 of the generated solos aboard.
insert into public.trip_members (group_id, member_id)
select g.id, s.id
from (
  select id, (regexp_replace(email, '\D', '', 'g'))::int as n
  from auth.users where email like 'bulk%@roammate.test'
    and (regexp_replace(email, '\D', '', 'g'))::int <= 70
) g
cross join lateral (
  select id, (regexp_replace(email, '\D', '', 'g'))::int as n
  from auth.users
  where email like 'bulk%@roammate.test'
    and (regexp_replace(email, '\D', '', 'g'))::int > 70
  order by ((regexp_replace(email, '\D', '', 'g'))::int * 31 + g.n * 17) % 150
  limit 2 + (g.n % 3)
) s
on conflict do nothing;

-- ---------------------------------------------------------------------------
-- What you should see
-- ---------------------------------------------------------------------------
--   select profile_type, count(*) from public.profiles group by profile_type;
--     GROUP  82   (12 curated + 70 generated)
--     SOLO  168   (18 curated + 150 generated)
--   select count(*) from public.trip_members;   -- roughly 210
