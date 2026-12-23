#!/bin/sh
# Re-copy the data (everything that is not code) from site/civilwar_v3 into site/civilwar_v4design.
# Code = what make.sh --site writes: index.html, app.js, modules/. Everything else (d/, x/, *.json) is data.
#   ./sync_data.sh          -> site/civilwar_v4design
#   ./sync_data.sh --dev    -> also scratchpad/dev_v4 (for local QA)
set -eu
B="$(cd "$(dirname "$0")" && pwd)"; SP="$(dirname "$B")"
SRC="$SP/site/civilwar_v3/"
sync() { mkdir -p "$1"; rsync -a --delete --exclude=/index.html --exclude=/app.js --exclude=/modules/ "$SRC" "$1/"; echo "data synced to $1"; }
sync "$SP/site/civilwar_v4design"
if [ "${1:-}" = "--dev" ]; then sync "$SP/dev_v4"; fi
