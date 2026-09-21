-- ============================================================================
-- RoamSquad — the app prices in dollars.
--
-- Expenses defaulted to EUR. Only the default changes here; existing rows keep
-- whatever currency they were recorded in, because relabelling an amount that
-- was really spent in one currency as another would change what people owe
-- each other. A ledger may hold both — the column exists per expense for
-- exactly that reason.
-- ============================================================================

alter table public.trip_expenses alter column currency set default 'USD';

create or replace function public.add_trip_expense(
  p_group_id    uuid,
  p_description text,
  p_amount_cents bigint,
  p_debtor_ids  uuid[],
  p_currency    text default 'USD'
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

grant execute on function public.add_trip_expense(uuid, text, bigint, uuid[], text) to authenticated;
