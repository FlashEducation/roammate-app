-- ============================================================================
-- RoamSquad — a shared ledger has to survive someone leaving.
--
-- Both sides of an expense cascaded on profile deletion, which quietly
-- rewrote history for everyone still on the trip:
--
--   * a debtor deleting their account took their share with them, so the
--     shares no longer summed to the amount charged — the remaining
--     travelers' debts shrank and the payer silently absorbed the difference;
--   * a payer deleting their account took the whole expense, erasing a cost
--     the group had actually incurred.
--
-- Money that was really spent should not disappear because someone closed
-- their account. Both columns become nullable and stop cascading, so the
-- amounts stay intact and the row simply stops naming a person — the same
-- treatment reports already get in 03.
-- ============================================================================

alter table public.trip_expenses alter column payer_id drop not null;

alter table public.trip_expenses drop constraint if exists trip_expenses_payer_id_fkey;
alter table public.trip_expenses
  add constraint trip_expenses_payer_id_fkey
  foreign key (payer_id) references public.profiles (id) on delete set null;

-- The primary key cannot contain a nullable column, so identity moves to a
-- surrogate key first; only then can debtor_id be allowed to go null.
-- Uniqueness per debtor is kept by a partial index that does not constrain the
-- departed.
alter table public.trip_expense_shares
  add column if not exists id uuid not null default gen_random_uuid();

alter table public.trip_expense_shares drop constraint if exists trip_expense_shares_pkey;
alter table public.trip_expense_shares add primary key (id);

alter table public.trip_expense_shares alter column debtor_id drop not null;

create unique index if not exists trip_expense_shares_unique_debtor
  on public.trip_expense_shares (expense_id, debtor_id)
  where debtor_id is not null;

alter table public.trip_expense_shares drop constraint if exists trip_expense_shares_debtor_id_fkey;
alter table public.trip_expense_shares
  add constraint trip_expense_shares_debtor_id_fkey
  foreign key (debtor_id) references public.profiles (id) on delete set null;

-- add_trip_expense conflicted on the old primary key, which no longer exists.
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
    on conflict (expense_id, debtor_id) where debtor_id is not null do nothing;
    v_index := v_index + 1;
  end loop;

  return v_expense;
end;
$$;

-- ---------------------------------------------------------------------------
-- What a trip is still owed by people who have left.
--
-- Surfaced rather than hidden: after a departure the members' balances no
-- longer net to zero, and the group deserves to see why instead of watching
-- the numbers drift.
-- ---------------------------------------------------------------------------
create or replace function public.trip_departed_balance(p_group_id uuid)
returns bigint
language sql
stable
security definer
set search_path = public
as $$
  select coalesce(sum(s.share_cents), 0)
  from public.trip_expense_shares s
  join public.trip_expenses e on e.id = s.expense_id
  where e.group_id = p_group_id
    and s.debtor_id is null
    and public.is_trip_member(p_group_id, (select auth.uid()));
$$;

grant execute on function public.trip_departed_balance(uuid) to authenticated;
grant execute on function public.add_trip_expense(uuid, text, bigint, uuid[], text) to authenticated;
