import { FunctionsHttpError } from '@supabase/supabase-js';

import { supabase } from '@/lib/supabase';

/**
 * The wording a traveler agreed to, stored with their request. Change it
 * whenever the consent text in VerificationScreen changes.
 */
export const CONSENT_VERSION = '2026-12-31';

/** A clear registry check says less with every month, so it stops showing. */
const REGISTRY_VALID_MS = 365 * 24 * 60 * 60 * 1000;

export interface VerificationStatus {
  /** Whether the server has a provider to send anybody to. */
  identityAvailable: boolean;
  registryAvailable: boolean;
  /** The latest request, or null if there has never been one. */
  status: 'started' | 'processing' | 'retry' | 'passed' | 'refused' | null;
  reason: string | null;
  wantsRegistry: boolean;
  registry: 'clear' | 'review' | 'declined' | 'unsupported' | 'failed' | null;
}

async function call<T>(body: Record<string, unknown>): Promise<T> {
  const { data, error } = await supabase.functions.invoke<T>('verify-identity', { body });
  if (error) {
    // The function explains itself in the body; the client's own message is
    // only ever "non-2xx status code".
    if (error instanceof FunctionsHttpError) {
      const detail = await (error.context as Response).json().catch(() => null);
      if (typeof detail?.error === 'string') throw new Error(detail.error);
    }
    throw new Error('Could not reach verification. Please try again.');
  }
  return data as T;
}

export function getVerificationStatus(): Promise<VerificationStatus> {
  return call<VerificationStatus>({ action: 'status' });
}

/** Records consent and returns the Stripe page that takes the ID and selfie. */
export async function startVerification(registry: boolean): Promise<string> {
  const { url } = await call<{ url: string | null }>({
    action: 'start',
    registry,
    consentVersion: CONSENT_VERSION,
  });
  if (!url) throw new Error('Could not start the check. Please try again.');
  return url;
}

export function isRegistryCheckCurrent(checkedAt: string | null | undefined): boolean {
  return Boolean(checkedAt) && Date.now() - Date.parse(checkedAt!) < REGISTRY_VALID_MS;
}

/** What to tell somebody whose check did not go through. */
export function explainRetry(reason: string | null): string {
  switch (reason) {
    case 'consent_declined':
      return 'You chose not to share your ID, so nothing was checked.';
    case 'document_expired':
      return 'That ID has expired. Please use one that is still valid.';
    case 'document_type_not_supported':
    case 'document_type_not_allowed':
      return 'That kind of ID is not accepted. Use a passport, driving license or ID card.';
    case 'selfie_document_missing_photo':
      return 'That ID has no photo to compare your selfie with. Please use another one.';
    case 'selfie_face_mismatch':
    case 'selfie_manipulated':
    case 'selfie_unverified_other':
      return 'Your selfie could not be matched to your ID. Try again somewhere brighter.';
    case 'country_not_supported':
      return 'IDs from that country are not supported yet.';
    case 'canceled':
      return 'The last check was not finished.';
    default:
      return 'Your ID could not be read. Try again with a clear photo and no glare.';
  }
}
