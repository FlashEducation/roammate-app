#!/usr/bin/env bash
# Publishes web/invite/index.html to the public GitHub Pages repo.
#
# The page's source lives in this (private) repo with two placeholders. This
# fills them in from the env file and pushes the result, and nothing else, to
# the public repo that GitHub Pages serves. Run it again whenever the page
# changes.
#
#   scripts/publish-invite-page.sh                # uses .env
#   ENV_FILE=.env.hosted-backup scripts/publish-invite-page.sh
#
# The only values that leave this repo are the Supabase URL and the anon key,
# both of which ship inside the app bundle already.
set -euo pipefail

REPO="${INVITE_PAGES_REPO:-FlashEducation/roamsquad-invite}"
ENV_FILE="${ENV_FILE:-.env}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

url="$(grep -m1 '^EXPO_PUBLIC_SUPABASE_URL=' "$ROOT/$ENV_FILE" | cut -d= -f2-)"
key="$(grep -m1 '^EXPO_PUBLIC_SUPABASE_ANON_KEY=' "$ROOT/$ENV_FILE" | cut -d= -f2-)"

case "$url" in
  https://*.supabase.co) ;;
  *) echo "Refusing to publish: $ENV_FILE does not point at a hosted Supabase project ($url)." >&2; exit 1 ;;
esac
[ -n "$key" ] || { echo "No anon key in $ENV_FILE." >&2; exit 1; }

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

git clone --quiet "https://github.com/$REPO.git" "$work/site" 2>/dev/null || {
  mkdir -p "$work/site" && git -C "$work/site" init --quiet -b main
  git -C "$work/site" remote add origin "https://github.com/$REPO.git"
}

sed -e "s#__SUPABASE_URL__#$url#g" -e "s#__SUPABASE_ANON_KEY__#$key#g" \
  "$ROOT/web/invite/index.html" > "$work/site/index.html"
touch "$work/site/.nojekyll"

if grep -q "__SUPABASE_" "$work/site/index.html"; then
  echo "A placeholder was left unfilled; not publishing." >&2; exit 1
fi

git -C "$work/site" add -A
if git -C "$work/site" diff --cached --quiet; then
  echo "Invite page is already up to date."
  exit 0
fi
git -C "$work/site" commit --quiet -m "Publish the invitation page"
git -C "$work/site" push --quiet -u origin main
echo "Published to https://github.com/$REPO"
