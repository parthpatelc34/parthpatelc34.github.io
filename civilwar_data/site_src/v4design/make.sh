#!/bin/sh
# Assemble build_v4/index.html from head.html + body.html, then copy the site files.
#   ./make.sh          -> build_v4/index.html, and copy index.html, app.js, modules/ into ../dev/
#   ./make.sh --site   -> also copy them into ../site/civilwar_v4design/
set -eu
B="$(cd "$(dirname "$0")" && pwd)"
SP="$(dirname "$B")"
cat "$B/head.html" "$B/body.html" > "$B/index.html"
node -e "new Function(require('fs').readFileSync('$B/app.js','utf8'))" || { echo "app.js has a syntax error" >&2; exit 1; }
for f in "$B"/modules/*.js; do [ -e "$f" ] || continue; node -e "new Function(require('fs').readFileSync('$f','utf8'))" || { echo "syntax error in $f" >&2; exit 1; }; done
# lint: module CSS must use the type-scale tokens (var(--fs-*)) rather than raw px font sizes
if grep -nE 'font(-size)?:[^;}]*[0-9]px' "$B"/modules/*.css; then echo "raw px font sizes in modules/*.css: use var(--fs-*)" >&2; exit 1; fi
python3 -c "import json,sys;json.load(open('$B/modules/manifest.json'))" || { echo "modules/manifest.json is not valid JSON" >&2; exit 1; }
copy() {
  dst="$1"; mkdir -p "$dst/modules"
  cp "$B/index.html" "$B/app.js" "$dst/"
  rsync -a --delete "$B/modules/" "$dst/modules/"
  echo "copied to $dst"
}
copy "$SP/dev_v4"
if [ "${1:-}" = "--site" ]; then copy "$SP/site/civilwar_v4design"; fi
