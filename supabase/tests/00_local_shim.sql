-- Minimal stand-ins for the parts of a Supabase database the migrations touch.
create extension if not exists pgcrypto;

create schema if not exists auth;
create schema if not exists storage;

do $$ begin
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then create role authenticated; end if;
  if not exists (select 1 from pg_roles where rolname = 'anon') then create role anon; end if;
  if not exists (select 1 from pg_roles where rolname = 'service_role') then create role service_role; end if;
end $$;

create table if not exists auth.users (
  id uuid primary key default gen_random_uuid(),
  instance_id uuid,
  aud text,
  role text,
  email text,
  encrypted_password text,
  email_confirmed_at timestamptz,
  created_at timestamptz default now(),
  updated_at timestamptz default now(),
  raw_app_meta_data jsonb default '{}'::jsonb,
  raw_user_meta_data jsonb default '{}'::jsonb,
  -- The verification mirror in 05 reads these.
  phone text,
  phone_confirmed_at timestamptz
);

-- Test harness stands in for the JWT claim.
create or replace function auth.uid() returns uuid language sql stable as $$
  select nullif(current_setting('app.current_user_id', true), '')::uuid;
$$;

-- Supabase grants these; without them auth.uid() is unreachable from a policy
-- evaluated as `authenticated`, and RLS silently behaves differently here than
-- it does in production — which is worse than no test at all.
grant usage on schema auth to anon, authenticated, service_role;
grant execute on function auth.uid() to anon, authenticated, service_role;

create table if not exists storage.buckets (
  id text primary key,
  name text,
  public boolean default false
);

create table if not exists storage.objects (
  id uuid primary key default gen_random_uuid(),
  bucket_id text,
  name text,
  owner uuid
);

create or replace function storage.foldername(name text) returns text[] language sql immutable as $$
  select (string_to_array(name, '/'))[1:greatest(array_length(string_to_array(name, '/'), 1) - 1, 0)];
$$;

create publication supabase_realtime;

-- Joining takes the trip's like as well (migration 35). Suites that only need
-- somebody aboard call this after the swipe: every organizer whose answer is
-- the only one missing says yes.
create schema if not exists test_support;
create or replace function test_support.like_back() returns void
language plpgsql security definer set search_path = public as $$
declare v_invite record;
begin
  for v_invite in
    select i.id, t.organizer_id from public.trip_invites i
    join public.trips t on t.id = i.group_id
    where i.status = 'PENDING' and not t.vet_new_joiners
    order by i.created_at, i.id
  loop
    insert into public.trip_invite_votes (invite_id, voter_id, approve)
    values (v_invite.id, v_invite.organizer_id, true) on conflict do nothing;
    perform public.resolve_trip_invite(v_invite.id);
  end loop;
end $$;
grant usage on schema test_support to authenticated;
