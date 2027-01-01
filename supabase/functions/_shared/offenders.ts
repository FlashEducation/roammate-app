// Offenders.io: US sex offender registries, searched by name and birth date.
//
// Its terms say a result is a candidate match and may not be the sole basis
// for acting against anybody, nor used for employment, housing, credit or
// insurance. So nothing here rejects a traveler: a match goes to a person.

// Written against the developer guide dated 20 November 2026:
// https://offenders.io/how-to-integrate-with-offender-registry-api-complete-developer-guide/

const API = 'https://api.offenders.io/sexoffender';

/** The most a fuzzy search returns. A list this long may have been cut short. */
const MAX_RECORDS = 500;

export interface Subject {
  firstName: string;
  lastName: string;
  dob: { day: number; month: number; year: number };
}

interface Offender {
  dob?: string | null;
  dobPrecision?: string | null;
  age?: string | number | null;
  additionalDobs?: { dob?: string | null }[] | null;
}

async function search(key: string, fields: Record<string, string>): Promise<Offender[]> {
  let response: Response;
  try {
    // In the body and a header, so that no URL carries the key or the person.
    response = await fetch(API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-API-Key': key },
      // Without `history`, records not updated within a year are left out.
      body: JSON.stringify({ ...fields, fuzzy: true, history: true }),
    });
  } catch {
    throw new Error('Offenders.io could not be reached');
  }
  if (!response.ok) throw new Error(`Offenders.io ${response.status}`);

  const body = await response.json().catch(() => null);
  // Only a complete list counts as an answer. Anything else read as "nothing
  // found" would hand out a clear result nobody earned. A 200 can carry
  // `errors` when some registries did not reply.
  if (!Array.isArray(body?.offenders)) throw new Error('Offenders.io sent no list');
  if (body.error || (Array.isArray(body.errors) && body.errors.length > 0)) {
    throw new Error('Offenders.io sent an incomplete list');
  }
  return body.offenders;
}

/** Whether a record without an exact date of birth could still be this person. */
function couldBe(record: Offender, subject: Subject, dob: string): boolean {
  // Some registries list several dates of birth for one person.
  if (record.additionalDobs?.some((other) => other.dob?.startsWith(dob))) return true;

  const recorded = record.dob ? new Date(record.dob) : null;
  const year = recorded && !Number.isNaN(recorded.getTime()) ? recorded.getUTCFullYear() : null;
  // 1900-01-01 stands for "unknown".
  const known = year !== null && year > 1900;

  // An exact date is the first search's business, and it was compared there.
  if (known && (!record.dobPrecision || record.dobPrecision === 'exact')) return false;
  if (known) return Math.abs(year - subject.dob.year) <= 1;

  const age = Number(record.age);
  if (Number.isFinite(age) && age > 0) {
    // Registries do not keep ages up to date, hence the margin.
    return Math.abs(new Date().getUTCFullYear() - subject.dob.year - age) <= 3;
  }
  return true;
}

/**
 * Whether any registry record might be this person. Returns nothing about the
 * record itself.
 *
 * Two searches. The first asks for the date of birth, allowing nicknames and
 * misspellings. But a record that never had a full date of birth cannot match
 * one, so the second looks by name alone for those.
 */
export async function hasPossibleMatch(key: string, subject: Subject): Promise<boolean> {
  const name = {
    // An ID prints first and middle names together; registries split them.
    firstName: subject.firstName.trim().split(/\s+/)[0],
    lastName: subject.lastName.trim(),
  };
  const { year, month, day } = subject.dob;
  const dob = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;

  const [dated, named] = await Promise.all([search(key, { ...name, dob }), search(key, name)]);
  return (
    dated.length > 0 ||
    // Too common a name to have seen everybody: a person has to look.
    named.length >= MAX_RECORDS ||
    named.some((record) => couldBe(record, subject, dob))
  );
}
