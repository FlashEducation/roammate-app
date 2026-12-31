#!/bin/bash
# Builds the browser version of the app into docs/app (roamsquad.app/app/).
#
#   scripts/build-web.sh            live settings, from eas.json
#   OUT=/some/dir ENV_FILE=x.env …  anything else, e.g. a local backend
#
# The browser libraries are installed without touching package.json, because
# the iPhone build has no use for them.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="${OUT:-docs/app}"

[ -d node_modules/react-native-web ] && [ -d node_modules/react-dom ] ||
  npm install --no-save --no-audit --no-fund \
    react-native-web@~0.19.10 react-dom@18.2.0 @expo/metro-runtime@~3.2.3

if [ -n "${ENV_FILE:-}" ]; then
  set -a; . "$ENV_FILE"; set +a
else
  eval "$(node -e '
    const env = require("./eas.json").build.production.env;
    for (const [k, v] of Object.entries(env)) console.log(`export ${k}=${JSON.stringify(v)}`);
  ')"
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
ROAMMATE_WEB=1 npx expo export --platform web --clear --output-dir "$TMP/app"

# Every icon set is bundled; the app draws from one.
find "$TMP/app/assets" -path '*vector-icons*' -name '*.ttf' ! -name 'Ionicons*' -delete
# Likewise one weight of the handwriting font.
find "$TMP/app/assets" -path '*fonts/kalam*' -name '*.ttf' ! -name '*700Bold*' -delete
# The sunset is sized for an iPad screen; a browser gets a third of the bytes.
if command -v sips >/dev/null; then
  find "$TMP/app/assets" -name 'hero-sunset*.jpg' \
    -exec sips --resampleWidth 1920 -s format jpeg -s formatOptions 60 {} --out {} \; >/dev/null
fi
rm -f "$TMP/app/metadata.json"

# Git ignores any folder called node_modules, which would publish no icons.
mv "$TMP/app/assets/node_modules" "$TMP/app/assets/vendor"
find "$TMP/app/_expo" -name '*.js' -exec sed -i.bak 's#assets/node_modules/#assets/vendor/#g' {} +
find "$TMP/app/_expo" -name '*.bak' -delete

mkdir -p "$OUT"
rm -rf "${OUT:?}"/*
cp -R "$TMP/app/." "$OUT/"
du -sh "$OUT"
