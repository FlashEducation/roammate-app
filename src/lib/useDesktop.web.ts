import { useSyncExternalStore } from 'react';

/** Matches the desktop rules in public/index.html. */
const wide = window.matchMedia('(min-width: 768px)');

function subscribe(onChange: () => void) {
  wide.addEventListener('change', onChange);
  return () => wide.removeEventListener('change', onChange);
}

/** Whether to lay out as a website on a computer rather than an app on a phone. */
export function useDesktop(): boolean {
  return useSyncExternalStore(subscribe, () => wide.matches);
}
