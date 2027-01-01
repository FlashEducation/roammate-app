# Turning on ID verification and registry checks

The code is finished but does nothing until these accounts exist. With the
secrets unset, the app shows no way in. The two parts are independent: ID
verification can go live first, and registry checks need it.

## 1. Stripe Identity (ID and selfie)

1. Open a Stripe account and apply for Identity. Describe the app accurately:
   Stripe lists online dating and matchmaking as a **restricted** business, so
   it may ask for approval because Roamsquad matches people.
2. Create a **restricted** API key. The ordinary secret key cannot read a date
   of birth, and without one nobody passes. Permissions:
   - Identity Verification Results: **write** (creates, reads and redacts checks)
   - Recent Detailed Verification Results: **read** (the date of birth)

   If no Identity permissions are listed, open the Identity page in the same
   account first, then start the key again.
3. Add a webhook endpoint at
   `https://<project-ref>.supabase.co/functions/v1/stripe-identity-webhook`
   for `identity.verification_session.processing`, `.verified`,
   `.requires_input`, `.canceled` and `.redacted`.

## 2. Offenders.io (sex offender registries)

Sign up at offenders.io and create an API key. Each check makes two fuzzy
searches, so the 50 free searches a month cover 25 checks. After that it is
about $0.44 a check at the prices shown in December 2026.

It does not search other criminal records, so never call it a background check.
Before going live, ask support@offenders.io:

- to confirm in writing that an app introducing travelers may use it;
- for the company's legal name and address.

## 3. Deploy

In Stripe's test mode a made-up ID passes. So with a test key the app offers
verification only to the account ids listed in the `IDENTITY_TESTERS` secret,
separated by commas. Clear a tester's badge afterwards:

```sql
update public.profiles set id_verified_at = null, registry_checked_at = null where id = '<id>';
```

With a live key (`rk_live_...`) everybody is offered it. The webhook has to be
created again in live mode, and has its own secret.

Check that the command line is linked to the live project before pushing.

```bash
supabase db push
supabase secrets set STRIPE_IDENTITY_KEY=rk_... STRIPE_IDENTITY_WEBHOOK_SECRET=whsec_...
supabase secrets set OFFENDERS_API_KEY=...
supabase functions deploy verify-identity
supabase functions deploy stripe-identity-webhook
supabase functions deploy delete-account
```

The privacy policy and terms (`docs/privacy.html`, `docs/terms.html`) go live as
soon as they reach `main`. They must be up before anybody can start a check.

## 4. Reviewing a possible match

Names and birthdays collide, and some registry records have no birth date, so a
match may well be somebody else. Look daily:

```sql
select id, stripe_session_id, created_at
from public.verification_requests
where registry_status = 'review'
order by created_at;
```

1. Open `stripe_session_id` in Stripe and note the name, birth date and photo.
2. Look the person up at nsopw.gov and compare the photos.
3. Record the answer:

   ```sql
   select public.resolve_registry_check('<id>', true);   -- not them
   select public.resolve_registry_check('<id>', false);  -- them: no badge
   ```

4. Redact the verification in Stripe. The ID is kept only for this review.

Saying no only withholds the badge. Whether to remove the account is a separate
decision for a person to make.

The traveler is told on the Verification screen that it is in review and how to
reach support. Nobody else is told anything.

## 5. IDs that were not deleted

Should be empty apart from checks still in progress:

```sql
select id, stripe_session_id, status, created_at
from public.verification_requests
where redacted_at is null and stripe_session_id is not null
  and (profile_id is null or status in ('passed', 'refused'))
  and registry_status is distinct from 'review';
```

Redact any that remain in the Stripe dashboard.
