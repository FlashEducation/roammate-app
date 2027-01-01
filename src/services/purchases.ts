import { Platform } from 'react-native';
import * as RNIap from 'react-native-iap';

import { supabase } from '@/lib/supabase';

/**
 * Roamsquad+ purchases.
 *
 * react-native-iap is the standard fit for an Expo dev client: it talks to
 * StoreKit and Play Billing directly, unlike the managed-workflow wrappers
 * that lag store APIs. The library only moves money, though. Entitlement is
 * granted by the validate-receipt edge function after the store itself
 * confirms the purchase, and read back from the database, never decided
 * here.
 */

export const PLUS_PRODUCTS = {
  monthly: 'roammate_plus_monthly',
  yearly: 'roammate_plus_yearly',
} as const;

export type PlusPlan = keyof typeof PLUS_PRODUCTS;

export interface PlusProduct {
  plan: PlusPlan;
  sku: string;
  title: string;
  /** Store-localized price string, ready to show. */
  price: string;
}

export type PurchaseState =
  | { kind: 'verified' }
  | { kind: 'pending' }
  | { kind: 'cancelled' }
  | { kind: 'failed'; message: string };

let connected = false;

async function ensureConnection(): Promise<void> {
  if (connected) return;
  await RNIap.initConnection();
  connected = true;
}

export async function getPlusProducts(): Promise<PlusProduct[]> {
  await ensureConnection();
  const subscriptions = await RNIap.getSubscriptions({
    skus: [PLUS_PRODUCTS.monthly, PLUS_PRODUCTS.yearly],
  });

  return subscriptions.map((subscription) => ({
    plan: (subscription.productId === PLUS_PRODUCTS.yearly
      ? 'yearly'
      : 'monthly') as PlusPlan,
    sku: subscription.productId,
    title: subscription.title,
    // Android subscriptions carry their price inside the first offer's
    // pricing phases; iOS and Amazon put it on the product itself.
    price:
      'subscriptionOfferDetails' in subscription
        ? (subscription.subscriptionOfferDetails[0]?.pricingPhases.pricingPhaseList[0]
            ?.formattedPrice ?? '')
        : subscription.localizedPrice,
  }));
}

/**
 * Sends one purchase to the server for verification. The store receipt is
 * the proof; the function's answer is the entitlement.
 */
async function validatePurchase(purchase: RNIap.ProductPurchase): Promise<void> {
  const { error } = await supabase.functions.invoke('validate-receipt', {
    body: {
      platform: Platform.OS === 'ios' ? 'ios' : 'android',
      productId: purchase.productId,
      transactionId: purchase.transactionId ?? null,
      receiptData: purchase.transactionReceipt ?? null,
      purchaseToken: purchase.purchaseToken ?? null,
    },
  });
  if (error) throw error;
}

function stateFromError(error: unknown): PurchaseState {
  const code = (error as { code?: unknown })?.code;
  if (code === 'E_USER_CANCELLED' || code === 'E_CANCELLED') return { kind: 'cancelled' };
  return {
    kind: 'failed',
    message: error instanceof Error ? error.message : 'The purchase did not go through.',
  };
}

/**
 * Runs one purchase to a settled state.
 *
 * StoreKit and Play both deliver the purchase asynchronously, so this wires
 * the listeners, starts the flow, and reports exactly one outcome: verified
 * (server confirmed and the transaction is finished), pending (the store
 * has it but has not confirmed, e.g. a deferred parental approval),
 * cancelled, or failed. The returned function detaches the listeners.
 */
export function purchasePlus(
  plan: PlusPlan,
  onState: (state: PurchaseState) => void,
): () => void {
  let settled = false;
  const settle = (state: PurchaseState) => {
    if (settled) return;
    settled = true;
    onState(state);
  };

  const updateSubscription = RNIap.purchaseUpdatedListener((purchase) => {
    if (purchase.productId !== PLUS_PRODUCTS[plan]) return;

    void (async () => {
      try {
        await validatePurchase(purchase);
        await RNIap.finishTransaction({ purchase, isConsumable: false });
        settle({ kind: 'verified' });
      } catch (error) {
        settle(stateFromError(error));
      }
    })();
  });

  const errorSubscription = RNIap.purchaseErrorListener((error) => {
    settle(stateFromError(error));
  });

  void (async () => {
    try {
      await ensureConnection();
      const sku = PLUS_PRODUCTS[plan];

      if (Platform.OS === 'android') {
        // Play Billing will not sell a subscription without a chosen offer.
        const subscriptions = await RNIap.getSubscriptions({ skus: [sku] });
        const offer = subscriptions.find(
          (entry) => entry.productId === sku && 'subscriptionOfferDetails' in entry,
        );
        const offerToken =
          offer && 'subscriptionOfferDetails' in offer
            ? offer.subscriptionOfferDetails[0]?.offerToken
            : undefined;
        if (!offerToken) throw new Error('That plan is not available in the store yet.');
        await RNIap.requestSubscription({ subscriptionOffers: [{ sku, offerToken }] });
      } else {
        await RNIap.requestSubscription({
          sku,
          andDangerouslyFinishTransactionAutomaticallyIOS: false,
        });
      }
    } catch (error) {
      settle(stateFromError(error));
    }
  })();

  return () => {
    updateSubscription.remove();
    errorSubscription.remove();
  };
}

/**
 * Restore: ask the store what this account owns, verify each Roamsquad+
 * purchase with the server, and finish what validates. Returns how many
 * purchases were restored.
 */
export async function restorePurchases(): Promise<number> {
  await ensureConnection();
  const purchases = await RNIap.getAvailablePurchases();
  let restored = 0;

  for (const purchase of purchases) {
    if (
      purchase.productId !== PLUS_PRODUCTS.monthly &&
      purchase.productId !== PLUS_PRODUCTS.yearly
    ) {
      continue;
    }
    try {
      await validatePurchase(purchase);
      await RNIap.finishTransaction({ purchase, isConsumable: false });
      restored += 1;
    } catch {
      // A purchase the store no longer honors is skipped, not fatal: the
      // rest of the restore still counts.
    }
  }

  return restored;
}
