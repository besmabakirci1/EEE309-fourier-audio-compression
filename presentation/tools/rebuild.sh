#!/bin/sh
# Rebuild the slide files after `python run.py showcase ...` changed the data.
#   sh presentation/tools/rebuild.sh
# Needs Node.js (for slides.pptx) and Google Chrome (for the PDF and screenshot).
set -e
cd "$(dirname "$0")"
TOOLS="$PWD"; ROOT="$(cd ../.. && pwd)"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
PROFILE="$(mktemp -d)"
run_chrome() { "$CHROME" --headless=new --user-data-dir="$PROFILE" --no-first-run --hide-scrollbars \
  --enable-unsafe-swiftshader --virtual-time-budget=15000 "$@" 2>/dev/null; }

echo "1/3 screenshot of the live demo -> presentation/assets/demo_screenshot.png"
run_chrome --window-size=1600,1000 --screenshot="$ROOT/presentation/assets/demo_screenshot.png" \
  "file://$ROOT/showcase/index.html"

echo "2/3 PDF backup -> presentation/slides_backup.pdf"
run_chrome --no-pdf-header-footer --print-to-pdf="$ROOT/presentation/slides_backup.pdf" \
  "file://$ROOT/presentation/index.html?print"

echo "3/3 PowerPoint + speaker notes -> presentation/slides.pptx, speaker_notes.md"
[ -d node_modules/pptxgenjs ] || npm install --silent
node build_pptx.js
rm -rf "$PROFILE"
