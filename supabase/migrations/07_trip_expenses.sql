-- ============================================================================
-- RoamMate — shared costs.
--
-- "Split the costs" is the tagline, but there was no way to split anything, so
-- the moment a group needed to settle up they left for Splitwise or WhatsApp.
--
-- Money is stored in minor units (cents) as bigint. Floating point money
-- accumulates rounding error, and a travel ledger is exactly where that shows
-- up: three people splitting €10 can otherwise end up owing €3.33 each and
-- losing a cent.
-- ============================================================================

create table if not exists public.trip_expenses (
  id          uuid primary key default gen_random_uuid(),
  group_id    uuid not null references public.profiles (id) on delete cascade,
  payer_id    uuid not null references public.profiles (id) on delete cascade,
  description text not null check (char_length(btrim(description)) between 1 and 120),
  -- Minor units. 12.50 EUR is 1250.
  amount_cents bigint not null check (amount_cents > 0),
  currency    text not null default 'EUR' check (char_length(currency) = 3),
  created_at  timestamptz not null default now()
);

create index if not exists trip_expenses_group_idx
  on public.trip_expenses (group_id, created_at desc);

-- Who a given expense is split between. Kept explicit rather than "everyone on
-- the trip", because people join part-way through and should not inherit a
-- debt for a dinner they were not at.
create table if not exists public.trip_expense_shares (
  expense_id uuid not null references public.trip_expenses (id) on delete cascade,
  debtor_id  uuid not null references public.profiles (id) on delete cascade,
  -- Minor units again; the sum of shares equals the expense exactly.
  share_cents bigint not null check (share_cents >= 0),
  primary key (expense_id, debtor_id)
);

alter table public.trip_expenses       enable row level security;
alter table public.trip_expense_shares enable row level security;

drop policy if exists "members read trip expenses" on public.trip_expenses;
create policy "members read trip expenses"
  on public.trip_expenses for select
  to authenticated
  using (public.is_trip_member(group_id, (select auth.uid())));

drop policy if exists "members add trip expenses" on public.trip_expenses;
create policy "members add trip expenses"
  on public.trip_expenses for insert
  to authenticated
  with check (
    payer_id = (select auth.uid())
    and public.is_trip_member(group_id, (select auth.uid()))
  );

-- Only the person who paid can correct or remove it.
drop policy if exists "payers manage their expenses" on public.trip_expenses;
create policy "payers manage their expenses"
  on public.trip_expenses for delete
  to authenticated
  using (payer_id = (select auth.uid()));

create or replace function public.can_see_expense(p_expense_id uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1
    from public.trip_expenses e
    where e.id = p_expense_id
      and public.is_trip_member(e.group_id, (select auth.uid()))
  );
$$;

drop policy if exists "members read expense shares" on public.trip_expense_shares;
create policy "members read expense shares"
  on public.trip_expense_shares for select
  to authenticated
  using (public.can_see_expense(expense_id));

drop policy if exists "members write expense shares" on public.trip_expense_shares;
create policy "members write expense shares"
  on public.trip_expense_shares for insert
  to authenticated
  with check (public.can_see_expense(expense_id));

-- ---------------------------------------------------------------------------
-- Record an expense split evenly, with the remainder handled explicitly.
--
-- An even split rarely divides exactly. The remaining cents go to the earliest
-- debtors rather than being dropped, so the shares always add up to the amount
-- charged — the ledger never quietly loses money.
-- ---------------------------------------------------------------------------
create or replace function public.add_trip_expense(
  p_group_id    uuid,
  p_description text,
  p_amount_cents bigint,
  p_debtor_ids  uuid[],
  p_currency    text default 'EUR'
)
returns uuid
language plpgsql
security definer
set search_path = public
as $$
declare
  v_user     uuid := (select auth.uid());
  v_expense  uuid;
  v_count    integer := coalesce(array_length(p_debtor_ids, 1), 0);
  v_base     bigint;
  v_leftover bigint;
  v_debtor   uuid;
  v_index    integer := 0;
begin
  if not public.is_trip_member(p_group_id, v_user) then
    raise exception 'Only trip members can add an expense';
  end if;
  if v_count = 0 then
    raise exception 'An expense needs at least one person to split it between';
  end if;
  if p_amount_cents <= 0 then
    raise exception 'An expense must be greater than zero';
  end if;

  insert into public.trip_expenses (group_id, payer_id, description, amount_cents, currency)
  values (p_group_id, v_user, p_description, p_amount_cents, p_currency)
  returning id into v_expense;

  v_base := p_amount_cents / v_count;
  v_leftover := p_amount_cents - (v_base * v_count);

  foreach v_debtor in array p_debtor_ids loop
    insert into public.trip_expense_shares (expense_id, debtor_id, share_cents)
    values (v_expense, v_debtor, v_base + case when v_index < v_leftover then 1 else 0 end)
    on conflict (expense_id, debtor_id) do nothing;
    v_index := v_index + 1;
  end loop;

  return v_expense;
end;
$$;

-- ---------------------------------------------------------------------------
-- Who owes what, netted per person.
--
-- Positive: the trip owes them. Negative: they owe the trip.
-- ---------------------------------------------------------------------------
create or replace function public.trip_balances(p_group_id uuid)
returns table (
  profile_id   uuid,
  full_name    text,
  avatar_url   text,
  paid_cents   bigint,
  owed_cents   bigint,
  net_cents    bigint
)
language sql
stable
security definer
set search_path = public
as $$
  with members as (
    select id, full_name, avatar_url from public.list_trip_members(p_group_id)
  ),
  paid as (
    select e.payer_id as id, sum(e.amount_cents) as total
    from public.trip_expenses e
    where e.group_id = p_group_id
    group by e.payer_id
  ),
  owed as (
    select s.debtor_id as id, sum(s.share_cents) as total
    from public.trip_expense_shares s
    join public.trip_expenses e on e.id = s.expense_id
    where e.group_id = p_group_id
    group by s.debtor_id
  )
  select
    m.id,
    m.full_name,
    m.avatar_url,
    coalesce(p.total, 0),
    coalesce(o.total, 0),
    coalesce(p.total, 0) - coalesce(o.total, 0)
  from members m
  left join paid p on p.id = m.id
  left join owed o on o.id = m.id
  order by 6 desc;
$$;

grant select, insert, delete on public.trip_expenses to authenticated;
grant select, insert on public.trip_expense_shares to authenticated;
grant execute on function public.add_trip_expense(uuid, text, bigint, uuid[], text) to authenticated;
grant execute on function public.trip_balances(uuid) to authenticated;
grant execute on function public.can_see_expense(uuid) to authenticated;
