import type { ReactNode } from 'react';

/** The website's header and page width around the screens; see SiteFrame.web.tsx. */
export function SiteFrame({ children }: { gate: string | null; children: ReactNode }): ReactNode {
  return children;
}
