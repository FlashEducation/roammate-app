-- ============================================================================
-- Roamsquad: how many of the website's visits are someone's first.
--
-- Adds one more kind of count, 'new', next to 'visit'. The browser decides: it
-- keeps a note that it has been here, and sends 'new' only when there is none.
-- Nothing about the person is sent or stored, so this is still only a count.
--
-- A page can now fill two rows a day where it filled one, so a day may hold
-- twice as many rows.
-- ============================================================================

create or replace function public.count_site_event(p_page text, p_design text, p_event text)
returns void
language plpgsql
security definer
set search_path = public
as $$
begin
  if p_page is null or p_page !~ '^[a-z0-9-]{1,60}$'
     or p_design is null or p_design not in ('a', 'b')
     or p_event is null or p_event not in ('visit', 'new', 'start', 'signup') then
    return;
  end if;

  update public.site_counts set n = n + 1
   where day = current_date and page = p_page and design = p_design and event = p_event;
  if found then return; end if;

  if (select count(*) from public.site_counts where day = current_date) >= 600 then
    return;
  end if;

  insert into public.site_counts as c (page, design, event, n)
  values (p_page, p_design, p_event, 1)
  on conflict (day, page, design, event) do update set n = c.n + 1;
end;
$$;
