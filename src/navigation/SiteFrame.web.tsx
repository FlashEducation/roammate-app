import { useNavigation } from '@react-navigation/native';
import { useEffect, useRef, useState, type ReactNode, type WheelEvent } from 'react';

import { LogoMark } from '@/components/ui/Logo';
import { useDesktop } from '@/lib/useDesktop';

const TABS = ['Discover', 'Trips', 'Messages', 'Profile'] as const;

/** How wide each page runs on a computer; anything else is a reading column. */
const WIDTHS: Record<string, number | undefined> = {
  Login: Infinity,
  Discover: 1040,
  Onboarding: 680,
  SetNewPassword: 560,
  Paywall: 680,
};

/**
 * On a computer, Roamsquad is a website: its header and links across the top,
 * and pages the width of a page. On a phone this draws nothing of its own.
 */
export function SiteFrame({ gate, children }: { gate: string | null; children: ReactNode }) {
  const navigation = useNavigation<any>();
  const desktop = useDesktop();
  const page = useRef<HTMLDivElement>(null);
  const [route, setRoute] = useState('');
  // Nothing has moved yet when the site first opens.
  const current = gate ?? (route || 'Discover');

  useEffect(() => {
    const read = () => {
      const state = navigation.getState();
      const top = state?.routes[state.index ?? 0];
      const tab = top?.state?.routes[top.state.index ?? 0]?.name ?? top?.params?.screen;
      setRoute(top?.name === 'Main' ? (tab ?? 'Discover') : (top?.name ?? ''));
    };
    const first = setTimeout(read, 0);
    const stop = navigation.addListener('state', read);
    return () => {
      clearTimeout(first);
      stop();
    };
  }, [navigation, gate]);

  // The margins belong to the page: a wheel turned over them scrolls it.
  const scrollPage = (event: WheelEvent) => {
    if (page.current?.contains(event.target as Node)) return;
    const box = Array.from(page.current?.querySelectorAll<HTMLElement>('div') ?? [])
      .filter(
        (el) =>
          el.scrollHeight > el.clientHeight + 1 &&
          /auto|scroll/.test(getComputedStyle(el).overflowY) &&
          el.checkVisibility(),
      )
      .pop();
    box?.scrollBy({ top: event.deltaY });
  };

  // One tree for both layouts, so resizing a window never restarts a screen.
  return (
    <div className="site" onWheel={desktop ? scrollPage : undefined}>
      {desktop ? (
        <header className="site-head">
          <nav aria-label="Main">
            <a className="site-logo" href="/">
              <LogoMark size={36} />
              Roamsquad
            </a>
            {gate === null ? (
              <>
                {TABS.map((tab) => (
                  <button
                    key={tab}
                    type="button"
                    aria-current={current === tab ? 'page' : undefined}
                    onClick={() => navigation.navigate('Main', { screen: tab })}
                  >
                    {tab}
                  </button>
                ))}
                <button
                  type="button"
                  className="site-cta"
                  onClick={() => navigation.navigate('CreateTrip')}
                >
                  Post a trip
                </button>
              </>
            ) : (
              <>
                <a href="/#how">How it works</a>
                <a href="/#guides">Travel guides</a>
                <a href="/#questions">Questions</a>
              </>
            )}
          </nav>
        </header>
      ) : null}
      <div
        className={`site-page ${current === 'Login' || current === 'Discover' ? '' : 'spaced'}`}
        ref={page}
        style={desktop ? { maxWidth: WIDTHS[current] ?? 820 } : undefined}
      >
        {children}
      </div>
    </div>
  );
}
