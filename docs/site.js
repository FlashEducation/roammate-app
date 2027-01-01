// When the app is on the App Store, set this to true: every page then leads to the download.
const LIVE = false;
// Until then the pages don't mention a download at all, because search engines and AI readers see hidden buttons too.
if (LIVE) {
  const STORE = 'https://apps.apple.com/app/id6846638082';
  document.querySelectorAll('[data-soon]').forEach((e) => (e.hidden = true));
  document.querySelectorAll('[data-store]').forEach((e) => {
    if ('web' in e.dataset) {
      const web = Object.assign(document.createElement('a'), { className: 'btn line', href: e.href, textContent: 'Use it in your browser' });
      web.dataset.go = '';
      e.after(web);
    }
    Object.assign(e, { href: STORE, textContent: e.dataset.store });
  });
}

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

// Adds one to today's count of visits, of first visits, or of people who pressed
// a button to start. Sends the page, and nothing about the person.
{
  const API = 'https://byangzcqvhoqmscsfflt.supabase.co/rest/v1/rpc/count_site_event';
  const KEY = 'sb_publishable_sCwlCtwl8dBDcaOgMhbQJw_khIEoANA';
  const page = location.pathname.split('/').filter((p) => p && p !== 'index.html')[0] || 'home';
  // Design b of the home page was dropped, so every visit counts as a.
  const design = 'a';
  // Our own checks are counted under 'ours', apart from real visits. Opening any page once with
  // ?ours marks that browser, and ?ours=no unmarks it. Claude's built-in browser is always ours.
  let ours = / (Claude|Electron)\//.test(navigator.userAgent);
  try {
    const mark = new URLSearchParams(location.search).get('ours');
    if (mark === 'no') localStorage.removeItem('rm-ours');
    else if (mark !== null) localStorage.setItem('rm-ours', '1');
    if (localStorage.getItem('rm-ours')) ours = true;
  } catch {
    // Storage is switched off, so nothing is counted from this browser anyway.
  }
  const once = (event) => {
    try {
      if (sessionStorage.getItem('rm-' + event)) return;
      sessionStorage.setItem('rm-' + event, '1');
      // A browser with neither note has not been here before. rm-landing came first, and a sign-up removes it.
      const first = event === 'visit' && !localStorage.getItem('rm-seen') && !localStorage.getItem('rm-landing');
      // The app reads this when a profile is finished, to count a sign-up for the page that led to it.
      if (event === 'visit') localStorage.setItem('rm-landing', (ours ? 'ours' : page) + '/' + design);
      const [p_page, p_design] = ours ? ['ours', design] : (localStorage.getItem('rm-landing') || page + '/' + design).split('/');
      // Search engines run the page too, and they are not visitors.
      const robot = navigator.webdriver || /bot|crawl|spider|google-|lighthouse|headless|facebookexternal|preview/i.test(navigator.userAgent);
      if (location.hostname !== 'roamsquad.app' || robot || document.documentElement.className === 'embed') return;
      const send = (p_event) =>
        fetch(API, {
          method: 'POST',
          keepalive: true,
          headers: { apikey: KEY, 'Content-Type': 'application/json' },
          body: JSON.stringify({ p_page, p_design, p_event }),
        }).catch(() => {});
      send(event);
      if (first) send('new');
      localStorage.setItem('rm-seen', '1');
    } catch {
      // Storage is switched off in this browser. Leave the visit uncounted.
    }
  };
  once('visit');
  document.querySelectorAll('[data-go]').forEach((e) => e.addEventListener('click', () => once('start')));
}

// Plain links, so no social network's code runs here and nobody is followed.
// The addresses are filled in from the page's own title and canonical link.
document.querySelectorAll('[data-share]').forEach((box) => {
  const url = document.querySelector('link[rel=canonical]').href;
  const title = document.querySelector('meta[property="og:title"]').content;
  const said = box.querySelector('[role=status]');
  box.querySelectorAll('[data-to]').forEach((a) => {
    a.href = a.dataset.to.replace('%t', encodeURIComponent(title)).replace('%u', encodeURIComponent(url));
    if (!a.href.startsWith('mailto:')) Object.assign(a, { target: '_blank', rel: 'noopener' });
  });
  const native = box.querySelector('[data-native]');
  if (navigator.share && matchMedia('(pointer: coarse)').matches) {
    native.hidden = false;
    native.onclick = () => navigator.share({ title, url }).catch(() => {});
  }
  box.querySelector('[data-copy]').onclick = () =>
    navigator.clipboard.writeText(url).then(
      () => (said.textContent = 'Link copied.'),
      () => (said.textContent = url),
    );
});

// Packing lists and checklists keep their ticks in this browser. Nothing is sent.
document.querySelectorAll('form[data-keep]').forEach((form) => {
  const key = 'rm-list-' + location.pathname.split('/').filter(Boolean)[0];
  const ticks = [...form.querySelectorAll('input[type=checkbox]')];
  const date = form.querySelector('input[type=date]');
  try {
    const kept = JSON.parse(localStorage.getItem(key));
    if (kept && kept.ticks.length === ticks.length) {
      ticks.forEach((t, i) => (t.checked = kept.ticks[i] === 1));
      if (date && /^\d{4}-\d\d-\d\d$/.test(kept.date)) {
        date.value = kept.date;
        date.dispatchEvent(new Event('change'));
      }
    }
  } catch {
    // Nothing kept, or storage is switched off.
  }
  const again = Object.assign(document.createElement('button'), { type: 'button', className: 'del', textContent: 'Untick everything' });
  const save = () => {
    again.hidden = !ticks.some((t) => t.checked);
    try {
      localStorage.setItem(key, JSON.stringify({ ticks: ticks.map((t) => +t.checked), date: date ? date.value : '' }));
    } catch {
      // The list still works, it just starts fresh next time.
    }
  };
  again.hidden = !ticks.some((t) => t.checked);
  again.onclick = () => {
    ticks.forEach((t) => (t.checked = false));
    save();
  };
  [...form.querySelectorAll('.acts')].pop().append(again);
  form.addEventListener('change', save);
});
