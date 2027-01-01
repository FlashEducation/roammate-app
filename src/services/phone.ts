import type { Session } from '@supabase/supabase-js';

import { supabase } from '@/lib/supabase';

/**
 * Phone verification for an already signed-in traveler.
 *
 * The number is attached to the existing Apple/Google identity rather than
 * creating a second account: `updateUser({ phone })` starts a `phone_change`
 * challenge and `verifyOtp` completes it, leaving one `auth.users` row with a
 * confirmed phone.
 *
 * The number itself is deliberately never copied into `public.profiles` — that
 * table is readable by every signed-in user, so a phone column there would hand
 * everyone's number to everyone else. `auth.users` is readable only by the
 * owner and the service role, which is where it belongs.
 */

/** Supabase's own wording for these is not something to show a traveler. */
function friendlyMessage(message: string): string {
  const text = message.toLowerCase();

  if (text.includes('invalid') && text.includes('token')) {
    return 'That code is not right. Check the message and try again.';
  }
  if (text.includes('expired')) {
    return 'That code has expired. Ask for a new one.';
  }
  if (text.includes('rate limit') || text.includes('too many')) {
    return 'Too many attempts. Wait a minute before asking for another code.';
  }
  if (text.includes('already registered') || text.includes('already been')) {
    return 'That number is already on another Roamsquad account.';
  }
  if (text.includes('invalid') && text.includes('phone')) {
    return 'That does not look like a number we can text. Check the country code.';
  }
  if (text.includes('sms') || text.includes('provider')) {
    return 'We could not send the code right now. Try again in a moment.';
  }
  return message;
}

export class PhoneVerificationError extends Error {
  constructor(message: string) {
    super(friendlyMessage(message));
    this.name = 'PhoneVerificationError';
  }
}

/**
 * Sends a code to `phone` (E.164).
 *
 * Supabase treats this as a phone *change* on the signed-in user, which is what
 * it is — the account already exists, it just has no number yet.
 */
export async function sendVerificationCode(phone: string): Promise<void> {
  const { error } = await supabase.auth.updateUser({ phone });
  if (error) throw new PhoneVerificationError(error.message);
}

/** Asks for the same code again, for when the first SMS never lands. */
export async function resendVerificationCode(phone: string): Promise<void> {
  const { error } = await supabase.auth.resend({ type: 'phone_change', phone });

  // Older Supabase projects reject `resend` for phone_change; re-issuing the
  // change is equivalent from the traveler's point of view.
  if (error) {
    const { error: retryError } = await supabase.auth.updateUser({ phone });
    if (retryError) throw new PhoneVerificationError(retryError.message);
  }
}

/**
 * Confirms the code. On success the session carries `phone_confirmed_at`, which
 * is what the navigator gates on.
 */
export async function confirmVerificationCode(
  phone: string,
  token: string,
): Promise<Session | null> {
  const { data, error } = await supabase.auth.verifyOtp({
    phone,
    token: token.trim(),
    type: 'phone_change',
  });

  if (error) throw new PhoneVerificationError(error.message);
  return data.session;
}

/** True once the signed-in user has a confirmed number. */
export function isPhoneVerified(session: Session | null): boolean {
  const user = session?.user;
  if (!user) return false;
  return Boolean(user.phone_confirmed_at && user.phone);
}

/**
 * Whether phone verification is a hard gate before entering the app.
 * Temporarily false while the Twilio A2P campaign is in review and SMS
 * codes cannot be delivered reliably. Flip back to true once A2P is
 * approved so new travelers verify a number again.
 */
export const PHONE_VERIFICATION_REQUIRED = false;
