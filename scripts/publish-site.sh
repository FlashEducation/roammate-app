#!/bin/bash
# Builds, checks and publishes the website's pages, then tells IndexNow.
#   scripts/publish-site.sh "What changed, in one line"
set -euo pipefail
cd "$(dirname "$0")/.."
[ "$(git branch --show-current)" = main ] || { echo 'Switch to main first.'; exit 1; }
[ -n "${1:-}" ] || { echo 'Say what changed.'; exit 1; }
git fetch -q; [ -z "$(git log --oneline HEAD..origin/main)" ] || { echo 'Pull first.'; exit 1; }
/usr/bin/python3 -B scripts/build-pages.py
# The list of pages that AI assistants read.
/usr/bin/python3 -B - <<'PY'
import re, pathlib
docs = pathlib.Path('docs'); f = docs / 'llms.txt'; s = f.read_text()
for u in re.findall(r'<loc>(.*?)</loc>', (docs / 'sitemap.xml').read_text()):
    if u in s: continue
    h = re.search('<h1>(.*?)</h1>', (docs / u.split('.app/')[1] / 'index.html').read_text())[1]
    s = s.replace('- Privacy Policy:', f'- {h}: {u}\n- Privacy Policy:', 1)
f.write_text(s)
PY
/usr/bin/python3 -B scripts/check-pages.py
# Only the pages and what makes them. App code is published separately.
git add -- docs scripts ':!docs/app'
if git diff --cached -U0 -- . ':!scripts/publish-site.sh' | grep '^+' | grep -iE '/Users/|service_role|[a-z0-9._]+@(gmail|icloud|outlook|hotmail)\.com'; then
  git reset -q; echo 'Private text in the change above. Nothing published.'; exit 1
fi
git commit -q -m "$1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
git push -q origin main; H=$(git rev-parse HEAD)
for _ in $(seq 20); do
  [ "$(gh api repos/FlashEducation/roammate-app/pages/builds/latest --jq '.commit+.status')" = "${H}built" ] && break; sleep 5
done
grep -o '<loc>[^<]*' docs/sitemap.xml | cut -c6- | xargs -P 8 -I{} curl -s -o /dev/null -w '%{http_code}\n' {} | sort | uniq -c
/usr/bin/python3 -B scripts/check-pages.py --submit
