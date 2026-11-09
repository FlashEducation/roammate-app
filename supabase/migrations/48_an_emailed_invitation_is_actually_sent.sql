-- ============================================================================
-- RoamSquad — an emailed invitation that is actually sent.
--
-- 36 built the whole email invitation except the email. `invite_to_trip_by_email`
-- recorded a row and minted a token, `accept_trip_email_invite` redeemed it,
-- and in between there was nothing: no provider, no queue, no delivery. The
-- invite sheet told the organizer "it is waiting on them to open it" about a
-- message that had never been sent.
--
-- That gap mattered more than a missing feature. A trip's crew can only be
-- assembled two ways — from people the organizer already matched with, or by
-- email — and the first requires your friends to have found each other in the
-- deck. For the ordinary case, four people who already decided to go to
-- Lisbon together, email was the only road, and it was closed.
--
-- This follows the path 28 and 29 laid down for push: the trigger enqueues,
-- a drain delivers, and nothing is attempted inside the transaction that
-- caused it. An invitation must not fail because an email provider is slow.
--
-- Also closes a hole 36 left open: the token had no expiry. 36's own comment
-- said it was "single-use and expires anyway" — it was single-use, and it
-- expired never. A link sitting in a mailbox forever is a way onto a trip
-- forever.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- An invitation stops working eventually.
--
-- Existing rows get the same fourteen days from now rather than from when they
-- were created: they were never delivered, so nobody has had a chance to use
-- one, and dating them from creation would expire them all on sight.
-- ---------------------------------------------------------------------------
alter table public.trip_email_invites
  add column if not exists expires_at timestamptz not null default now() + interval '14 days';

comment on column public.trip_email_invites.expires_at is
  'After this the token is refused. Fourteen days from the invitation.';

-- ---------------------------------------------------------------------------
-- The outbox.
--
-- Deliberately not notification_queue: that one is addressed to a profile and
-- delivered to a device, and an email invitation has neither — the whole point
-- is that the recipient does not have an account yet.
-- ---------------------------------------------------------------------------
create table if not exists public.email_queue (
  id          bigserial primary key,
  to_email    text not null check (position('@' in to_email) > 1),
  subject     text not null,
  body_text   text not null,
  body_html   text not null,
  created_at  timestamptz not null default now(),
  sent_at     timestamptz,
  attempts    integer not null default 0,
  last_error  text
);

create index if not exists email_queue_unsent_idx
  on public.email_queue (created_at) where sent_at is null;

-- Nobody reads this table from the app. It holds invitation links in plain
-- text, addressed to people who are not users, so it stays service-role only:
-- RLS on with no policy denies every authenticated request.
alter table public.email_queue enable row level security;

-- ---------------------------------------------------------------------------
-- What the invitation says.
--
-- The organizer's name and the trip's title, because an invitation from
-- "RoamSquad" to join "a trip" is indistinguishable from spam, and the person
-- receiving it has no account and no reason to trust the sender yet.
-- ---------------------------------------------------------------------------
create or replace function public.enqueue_trip_email_invite()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_trip      text;
  v_inviter   text;
  v_base      text;
  v_link      text;
  v_subject   text;
begin
  select coalesce(trip_title, full_name, 'a trip') into v_trip
  from public.profiles where id = new.group_id;

  select coalesce(full_name, 'A traveler') into v_inviter
  from public.profiles where id = new.invited_by;

  -- Set once per environment. Without it the link would be broken, so the
  -- invitation is not queued at all rather than sent half-formed.
  begin
    select decrypted_secret into v_base
    from vault.decrypted_secrets where name = 'roammate_invite_base_url';
  exception when others then
    v_base := null;
  end;

  if v_base is null or btrim(v_base) = '' then
    raise warning '[invite] roammate_invite_base_url is not set; nothing queued for %', new.email;
    return new;
  end if;

  v_link := rtrim(v_base, '/') || '/' || new.token;
  v_subject := v_inviter || ' invited you to ' || v_trip;

  insert into public.email_queue (to_email, subject, body_text, body_html)
  values (
    new.email,
    v_subject,
    v_inviter || ' invited you to join "' || v_trip || '" on RoamSquad.' || E'\n\n'
      || 'Open this link to accept:' || E'\n' || v_link || E'\n\n'
      || 'The invitation expires in 14 days. If you were not expecting this, ignore it.',
    '<p>' || v_inviter || ' invited you to join <strong>' || v_trip
      || '</strong> on RoamSquad.</p>'
      || '<p><a href="' || v_link || '">Accept the invitation</a></p>'
      || '<p style="color:#64748b;font-size:12px">The invitation expires in 14 days. '
      || 'If you were not expecting this, ignore it.</p>'
  );

  return new;
end;
$$;

drop trigger if exists trip_email_invites_enqueue on public.trip_email_invites;
create trigger trip_email_invites_enqueue
  after insert on public.trip_email_invites
  for each row execute function public.enqueue_trip_email_invite();

-- ---------------------------------------------------------------------------
-- Redemption now checks the clock, and says which of the two it is.
--
-- "No longer valid" covered expired, revoked, already accepted and never
-- existed alike, which left somebody holding a link they were sent yesterday
-- with nothing to act on.
-- ---------------------------------------------------------------------------
create or replace function public.accept_trip_email_invite(p_token text)
returns uuid
language plpgsql
security definer
set search_path = public
as $$
declare
  v_me  uuid := (select auth.uid());
  v_inv public.trip_email_invites;
begin
  if v_me is null then
    raise exception 'Not authenticated';
  end if;

  select * into v_inv from public.trip_email_invites where token = p_token;

  if v_inv.id is null then
    raise exception 'That invitation is not valid';
  end if;

  if v_inv.status = 'ACCEPTED' then
    -- Re-opening the link you already used lands you on the trip rather than
    -- on an error, which is what a traveler expects it to do.
    if exists (select 1 from public.trip_members
               where group_id = v_inv.group_id and member_id = v_me) then
      return v_inv.group_id;
    end if;
    raise exception 'That invitation has already been used';
  end if;

  if v_inv.status = 'REVOKED' then
    raise exception 'That invitation was withdrawn';
  end if;

  if v_inv.expires_at <= now() then
    raise exception 'That invitation has expired';
  end if;

  if not public.trip_has_seat(v_inv.group_id) then
    raise exception 'This trip is full';
  end if;

  insert into public.trip_members (group_id, member_id)
  values (v_inv.group_id, v_me)
  on conflict do nothing;

  update public.trip_email_invites
  set status = 'ACCEPTED', accepted_by = v_me, accepted_at = now()
  where id = v_inv.id;

  return v_inv.group_id;
end;
$$;

grant execute on function public.accept_trip_email_invite(text) to authenticated;

-- ---------------------------------------------------------------------------
-- Reading an invitation before signing in to accept it.
--
-- Somebody who follows the link has no account yet, so they cannot read
-- trip_email_invites — and being asked to sign up before being told what for
-- is how an invitation looks like a phishing attempt. This answers the token
-- with the trip's name and who asked, and nothing else about either.
-- ---------------------------------------------------------------------------
create or replace function public.peek_trip_email_invite(p_token text)
returns table (trip_title text, invited_by text, status text, expires_at timestamptz)
language sql
stable
security definer
set search_path = public
as $$
  select coalesce(g.trip_title, g.full_name, 'a trip'),
         coalesce(i.full_name, 'A traveler'),
         case
           when e.status <> 'PENDING' then e.status::text
           when e.expires_at <= now() then 'EXPIRED'
           else 'PENDING'
         end,
         e.expires_at
  from public.trip_email_invites e
  join public.profiles g on g.id = e.group_id
  join public.profiles i on i.id = e.invited_by
  where e.token = p_token;
$$;

grant execute on function public.peek_trip_email_invite(text) to anon, authenticated;

-- ---------------------------------------------------------------------------
-- Draining the outbox, exactly as 29 drains the push queue.
-- ---------------------------------------------------------------------------
create or replace function private.drain_emails()
returns void
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_url text;
  v_key text;
begin
  select decrypted_secret into v_url
  from vault.decrypted_secrets where name = 'roammate_email_function_url';

  select decrypted_secret into v_key
  from vault.decrypted_secrets where name = 'roammate_drain_secret';

  if v_url is null or v_key is null then
    return;
  end if;

  perform net.http_post(
    url := v_url,
    headers := jsonb_build_object(
      'Content-Type', 'application/json',
      'Authorization', 'Bearer ' || v_key
    ),
    body := '{}'::jsonb,
    timeout_milliseconds := 10000
  );
exception
  when others then
    raise warning '[invite] email drain failed: %', sqlerrm;
end;
$$;

do $$
begin
  perform cron.schedule('roammate-emails', '* * * * *', 'select private.drain_emails()');
exception when others then
  raise notice '[invite] could not schedule the email drain (%); run private.drain_emails() yourself.', sqlerrm;
end
$$;
