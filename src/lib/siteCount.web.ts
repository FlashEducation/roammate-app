import { supabase } from '@/lib/supabase';

const GUIDE_DESTINATIONS: Record<string, string> = {
  bali: 'Indonesia',
  'costa-rica': 'Costa Rica',
  greece: 'Greece',
  iceland: 'Iceland',
  japan: 'Japan',
  morocco: 'Morocco',
  'new-zealand': 'New Zealand',
  portugal: 'Portugal',
  thailand: 'Thailand',
  vietnam: 'Vietnam',
};

/** Somebody who came from the Greece guide starts with Greece picked. They can take it off. */
export function landingDestinations(): string[] {
  try {
    const page = window.localStorage.getItem('rm-landing')?.split('/')[0] ?? '';
    const found = GUIDE_DESTINATIONS[page.replace('travel-buddy-for-', '')];
    return found ? [found] : [];
  } catch {
    return [];
  }
}

/** Adds one sign-up to the website page and design this browser arrived on (docs/site.js). */
export function countSiteSignup(): void {
  try {
    const landing = window.localStorage.getItem('rm-landing');
    if (!landing) return;
    window.localStorage.removeItem('rm-landing');
    const [page = '', design = ''] = landing.split('/');
    void supabase
      .rpc('count_site_event', { p_page: page, p_design: design, p_event: 'signup' })
      .then(() => undefined);
  } catch {
    // A missing count is not worth interrupting somebody's sign-up.
  }
}
