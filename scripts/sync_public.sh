#!/usr/bin/env bash
# Copy the public website files to the folder served on port 8081 (Tailscale Funnel).
# Internal files (.agent notes, build scripts, Docker files) are never copied.
# Run after every change to the site or catalogue: bash scripts/sync_public.sh
set -euo pipefail

SRC="$(cd "$(dirname "$0")/.." && pwd)/"
DEST="${CAP_PUBLIC_DIR:-$HOME/Documents/Website-CAP-public}/"

mkdir -p "$DEST"
rsync -a --delete \
  --exclude='.agent/' \
  --exclude='.vscode/' \
  --exclude='scripts/' \
  --exclude='__pycache__/' \
  --exclude='.dockerignore' \
  --exclude='Dockerfile' \
  --exclude='compose.yaml' \
  --exclude='ChatGPT Image*' \
  "$SRC" "$DEST"

# Cache-busting: point catalogue links in the public copy to ?v=<PDF timestamp>,
# so browsers fetch the new file after every rebuild. The project files stay unchanged.
for lang in en id; do
  pdf="$DEST/assets/catalog/cap-product-catalog-$lang.pdf"
  [ -f "$pdf" ] || continue
  ver="$(date -r "$pdf" +%Y%m%d%H%M%S)"
  grep -rlZ --include='*.html' "cap-product-catalog-$lang.pdf" "$DEST" \
    | xargs -0 -r sed -i -E "s#(cap-product-catalog-$lang\.pdf)(\?v=[0-9]+)?#\1?v=$ver#g"
done

echo "Synced to $DEST"
for f in "$DEST"assets/catalog/cap-product-catalog-*.pdf; do
  [ -f "$f" ] && echo "  $(basename "$f")  $(du -h "$f" | cut -f1)"
done
