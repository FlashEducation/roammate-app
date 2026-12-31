-- ============================================================================
-- RoamMate: how many people the website turns into travelers.
--
-- One row per day, page, home page design and event, holding a count. Nothing
-- in it says who: no account, address, device or time of day. It answers which
-- page and which design lead to sign-ups, and cannot answer anything else.
--
-- The website is signed out, so anyone may add to a count. Nobody may read the
-- counts or write a row directly, and a day holds a bounded number of rows.
-- ============================================================================

create table if not exists public.site_counts (
  day date not null default current_date,
  page text not null,
  design text not null,
  event text not null,
  n integer not null default 0,
  primary key (day, page, design, event)
);

alter table public.site_counts enable row level security;
revoke all on public.site_counts from anon, authenticated;

create or replace function public.count_site_event(p_page text, p_design text, p_event text)
returns void
language plpgsql
security definer
set search_path = public
as $$
begin
  if p_page is null or p_page !~ '^[a-z0-9-]{1,60}$'
     or p_design is null or p_design not in ('a', 'b')
     or p_event is null or p_event not in ('visit', 'start', 'signup') then
    return;
  end if;

  update public.site_counts set n = n + 1
   where day = current_date and page = p_page and design = p_design and event = p_event;
  if found then return; end if;

  if (select count(*) from public.site_counts where day = current_date) >= 300 then
    return;
  end if;

  insert into public.site_counts as c (page, design, event, n)
  values (p_page, p_design, p_event, 1)
  on conflict (day, page, design, event) do update set n = c.n + 1;
end;
$$;

revoke all on function public.count_site_event(text, text, text) from public;
grant execute on function public.count_site_event(text, text, text) to anon, authenticated;
