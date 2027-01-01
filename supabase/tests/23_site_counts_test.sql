\set ON_ERROR_STOP on
\pset pager off
reset role; reset app.current_user_id;
delete from public.site_counts;

set role anon;
select public.count_site_event('home', 'a', 'visit'), public.count_site_event('home', 'a', 'visit'),
       public.count_site_event('home', 'b', 'signup');
select public.count_site_event('home', 'c', 'visit'), public.count_site_event('home', 'a', 'other'),
       public.count_site_event('A page!', 'a', 'visit'), public.count_site_event(null, null, null);
select 'W1 a visitor cannot read the counts' as test,
       not has_table_privilege('anon', 'public.site_counts', 'select') as passed;
select 'W2 nor write them directly' as test,
       not has_table_privilege('anon', 'public.site_counts', 'insert, update, delete') as passed;
select 'W3 nor can a signed-in traveler' as test,
       not has_table_privilege('authenticated', 'public.site_counts', 'select, insert, update, delete') as passed;
reset role;
select 'W4 visits add up' as test, (select n = 2 from public.site_counts where design = 'a') as passed;
select 'W5 anything unexpected is ignored' as test, (select count(*) = 2 from public.site_counts) as passed;
select public.count_site_event('home', 'a', 'new');
select 'W8 a first visit is counted apart from visits' as test,
       (select n = 1 from public.site_counts where event = 'new')
       and (select n = 2 from public.site_counts where design = 'a' and event = 'visit') as passed;
select count(public.count_site_event('p' || g, 'a', 'visit')) from generate_series(1, 700) g;
select 'W6 a day cannot grow without end' as test, (select count(*) = 600 from public.site_counts) as passed;
select public.count_site_event('home', 'a', 'visit');
select 'W7 and known pages still count when it is full' as test,
       (select n = 3 from public.site_counts where page = 'home' and design = 'a' and event = 'visit') as passed;
delete from public.site_counts;
