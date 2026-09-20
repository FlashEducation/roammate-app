/** Phone helpers for the SMS verification step. */

const MAX_E164_DIGITS = 15; // ITU-T E.164

/** Everything that is not a digit, gone. */
export function digitsOnly(value: string): string {
  return value.replace(/\D/g, '');
}

/**
 * Builds the E.164 string Supabase expects: a leading `+`, country code and
 * national number, no spaces or punctuation.
 */
export function toE164(dial: string, nationalNumber: string): string {
  const country = digitsOnly(dial);
  // A national number written as 07700... is the same as 7700... once the
  // country code is in front, and people type it both ways.
  const national = digitsOnly(nationalNumber).replace(/^0+/, '');
  return `+${(country + national).slice(0, MAX_E164_DIGITS)}`;
}

/**
 * A cheap plausibility check, not validation — the carrier decides whether a
 * number is real, and the only honest test is whether the code arrives.
 */
export function looksLikePhoneNumber(dial: string, nationalNumber: string): boolean {
  const national = digitsOnly(nationalNumber).replace(/^0+/, '');
  const total = digitsOnly(dial).length + national.length;
  return national.length >= 4 && total >= 7 && total <= MAX_E164_DIGITS;
}

/** "+1 555 123 4567" — grouped for display, never for sending. */
export function formatForDisplay(e164: string): string {
  const digits = digitsOnly(e164);
  if (!digits) return '';
  const groups = digits.slice(1).replace(/(\d{3})(?=\d)/g, '$1 ');
  return `+${digits.slice(0, 1)}${groups ? ` ${groups}` : ''}`.trim();
}

/** Masks all but the last two digits: "+44 ••• ••• ••89". */
export function maskPhoneNumber(e164: string): string {
  const digits = digitsOnly(e164);
  if (digits.length < 4) return e164;
  const tail = digits.slice(-2);
  return `+${digits.slice(0, 2)} ••• ••• ••${tail}`;
}
