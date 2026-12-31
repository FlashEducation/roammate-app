// When the app is on the App Store, set this to true: every page then leads to the download.
const LIVE = false;
document.querySelectorAll('[data-live]').forEach((e) => (e.hidden = !LIVE));
document.querySelectorAll('[data-soon]').forEach((e) => (e.hidden = LIVE));
if (LIVE) document.querySelectorAll('.pick a').forEach((e) => (e.href = 'https://apps.apple.com/app/id6846638082'));

// On phones, the bar at the bottom steps aside while another sign-up button is in view.
{
  const bar = document.querySelector('.stick');
  const seen = new Set();
  const watch = new IntersectionObserver((list) => {
    list.forEach((i) => (i.isIntersecting ? seen.add(i.target) : seen.delete(i.target)));
    bar.classList.toggle('away', seen.size > 0);
  });
  document.querySelectorAll('main [data-go], .hero .split [data-go]').forEach((e) => watch.observe(e));
}

// Adds one to today's count of visits, or of people who pressed a button to
// start. Sends the page and the home page design, and nothing about the person.
{
  const API = 'https://byangzcqvhoqmscsfflt.supabase.co/rest/v1/rpc/count_site_event';
  const KEY = 'sb_publishable_sCwlCtwl8dBDcaOgMhbQJw_khIEoANA';
  const page = location.pathname.split('/').filter((p) => p && p !== 'index.html')[0] || 'home';
  const design = page === 'home' ? document.documentElement.dataset.design || 'a' : 'a';
  const once = (event) => {
    try {
      if (sessionStorage.getItem('rm-' + event)) return;
      sessionStorage.setItem('rm-' + event, '1');
      // The app reads this when a profile is finished, to count a sign-up for the page that led to it.
      if (event === 'visit') localStorage.setItem('rm-landing', page + '/' + design);
      const [p_page, p_design] = (localStorage.getItem('rm-landing') || page + '/' + design).split('/');
      if (location.hostname !== 'roamsquad.app' || navigator.webdriver) return;
      fetch(API, {
        method: 'POST',
        keepalive: true,
        headers: { apikey: KEY, 'Content-Type': 'application/json' },
        body: JSON.stringify({ p_page, p_design, p_event: event }),
      }).catch(() => {});
    } catch {
      // Storage is switched off in this browser. Leave the visit uncounted.
    }
  };
  once('visit');
  document.querySelectorAll('[data-go]').forEach((e) => e.addEventListener('click', () => once('start')));
}
