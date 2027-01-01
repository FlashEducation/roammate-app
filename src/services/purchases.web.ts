import type { PlusPlan, PlusProduct, PurchaseState } from './purchases';

/** Roamsquad+ is sold by the App Store, so the browser has nothing to sell. */
export async function getPlusProducts(): Promise<PlusProduct[]> {
  return [];
}

export function purchasePlus(
  _plan: PlusPlan,
  onState: (state: PurchaseState) => void,
): () => void {
  const timer = setTimeout(() => onState({ kind: 'cancelled' }), 0);
  return () => clearTimeout(timer);
}

export async function restorePurchases(): Promise<number> {
  return 0;
}
