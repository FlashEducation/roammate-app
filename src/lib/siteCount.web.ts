import { supabase } from '@/lib/supabase';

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
