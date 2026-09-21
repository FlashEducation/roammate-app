/** Formatting helpers shared across cards, chat bubbles and the matches list. */

import { DEFAULT_CURRENCY } from '@/constants/config';

const MONTHS = [
  'Jan',
  'Feb',
  'Mar',
  'Apr',
  'May',
  'Jun',
  'Jul',
  'Aug',
  'Sep',
  'Oct',
  'Nov',
  'Dec',
];

function parseDate(value: string | null): Date | null {
  if (!value) return null;
  // Date-only strings are parsed as UTC; read them back as UTC to avoid the
  // off-by-one-day shift in negative timezone offsets.
  const date = new Date(/^\d{4}-\d{2}-\d{2}$/.test(value) ? `${value}T00:00:00Z` : value);
  return Number.isNaN(date.getTime()) ? null : date;
}

function formatDay(date: Date, utc: boolean): string {
  const month = utc ? date.getUTCMonth() : date.getMonth();
  const day = utc ? date.getUTCDate() : date.getDate();
  return `${MONTHS[month]} ${day}`;
}

/** "Jun 10 – Jun 17, 2026" */
export function formatTripDates(start: string | null, end: string | null): string | null {
  const startDate = parseDate(start);
  const endDate = parseDate(end);
  if (!startDate && !endDate) return null;
  if (startDate && !endDate)
    return `From ${formatDay(startDate, true)}, ${startDate.getUTCFullYear()}`;
  if (!startDate && endDate)
    return `Until ${formatDay(endDate, true)}, ${endDate.getUTCFullYear()}`;

  const s = startDate as Date;
  const e = endDate as Date;
  return `${formatDay(s, true)} – ${formatDay(e, true)}, ${e.getUTCFullYear()}`;
}

/** "now", "12m", "3h", "Tue", "Mar 4" */
export function formatRelativeTime(value: string | null): string {
  const date = parseDate(value);
  if (!date) return '';

  const diffMs = Date.now() - date.getTime();
  const minutes = Math.floor(diffMs / 60000);

  if (minutes < 1) return 'now';
  if (minutes < 60) return `${minutes}m`;

  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h`;

  const days = Math.floor(hours / 24);
  if (days < 7) return `${days}d`;

  return formatDay(date, false);
}

/** "10:24 AM" */
export function formatClockTime(value: string | null): string {
  const date = parseDate(value);
  if (!date) return '';

  const hours = date.getHours();
  const minutes = date.getMinutes().toString().padStart(2, '0');
  const suffix = hours >= 12 ? 'PM' : 'AM';
  const hour12 = hours % 12 === 0 ? 12 : hours % 12;
  return `${hour12}:${minutes} ${suffix}`;
}

/** Avatar fallback. An unnamed profile gets a neutral mark, not a character. */
export function initialsFor(name: string | null): string {
  if (!name) return '\u2014';
  const parts = name.trim().split(/\s+/).slice(0, 2);
  return parts.map((part) => part.charAt(0).toUpperCase()).join('') || '\u2014';
}

export function pluralize(count: number, singular: string, plural = `${singular}s`): string {
  return `${count} ${count === 1 ? singular : plural}`;
}

/**
 * "$12.50" from minor units.
 *
 * Money is carried as integer cents everywhere; this is the only place it
 * becomes a decimal, and only for display.
 */
export function formatMoney(cents: number, currency: string = DEFAULT_CURRENCY): string {
  const symbols: Record<string, string> = { USD: '$', EUR: '\u20AC', GBP: '\u00A3' };
  const symbol = symbols[currency] ?? `${currency} `;
  const negative = cents < 0;
  const absolute = Math.abs(cents);
  const value = `${Math.floor(absolute / 100)}.${String(absolute % 100).padStart(2, '0')}`;
  return `${negative ? '-' : ''}${symbol}${value}`;
}
