/** Phone helpers for the SMS verification step. */

import { COUNTRIES } from '@/constants/countries';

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

/**
 * "+1 555 555 0100" — grouped for display, never for sending.
 *
 * The country code is matched against the known dialling codes rather than
 * assumed to be one digit, otherwise a UK number renders as "+4 477..." — and
 * the national part is grouped so it never ends on an orphan digit.
 */
export function formatForDisplay(e164: string): string {
  const digits = digitsOnly(e164);
  if (!digits) return '';

  // Longest prefix wins, so +1 never shadows +1-something or +44.
  const dialDigits = [...new Set(COUNTRIES.map((country) => digitsOnly(country.dial)))]
    .sort((a, b) => b.length - a.length)
    .find((dial) => digits.startsWith(dial));

  const code = dialDigits ?? digits.slice(0, 1);
  const national = digits.slice(code.length);
  if (!national) return `+${code}`;

  const groups: string[] = [];
  for (let offset = 0; offset < national.length; offset += 3) {
    groups.push(national.slice(offset, offset + 3));
  }
  // A trailing group of one digit reads as a typo; fold it into the previous.
  if (groups.length > 1 && (groups[groups.length - 1] as string).length === 1) {
    const orphan = groups.pop() as string;
    groups[groups.length - 1] = `${groups[groups.length - 1]}${orphan}`;
  }

  return `+${code} ${groups.join(' ')}`;
}

/** Masks all but the last two digits: "+44 ••• ••• ••89". */
export function maskPhoneNumber(e164: string): string {
  const digits = digitsOnly(e164);
  if (digits.length < 4) return e164;
  const tail = digits.slice(-2);
  return `+${digits.slice(0, 2)} ••• ••• ••${tail}`;
}
