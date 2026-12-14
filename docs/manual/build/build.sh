#!/bin/sh
# Build the printable manual: MANUAL.md -> manual.html -> BEEPBOOP-manual.pdf
# Needs pandoc and Node with Playwright (Chromium). Run from anywhere.
set -eu
cd "$(dirname "$0")/.."
python3 gen_diagrams.py >/dev/null
cover='<div class="cover"><div class="t">BEEPBOOP</div><div class="u">DMTR-1</div><div class="s">User manual<br>A handheld synth and groovebox running OTTO on a Raspberry Pi</div><img src="img/case-assembly_iso.png"><div class="e">Edition 1 &middot; December 2026</div></div>'
sed '/<!-- pagebreak -->/d' MANUAL.md |
  pandoc -f gfm -t html5 --standalone --metadata title="BEEPBOOP DMTR-1 user manual" \
    --css build/manual.css -V include-before="$cover" -o manual.html
# pandoc's default template prints the title as a header; hide it (the cover replaces it)
sed -i 's#<header id="title-block-header">#<header id="title-block-header" style="display:none">#' manual.html
node build/print.js manual.html BEEPBOOP-manual.pdf
rm manual.html
echo "wrote docs/manual/BEEPBOOP-manual.pdf"
