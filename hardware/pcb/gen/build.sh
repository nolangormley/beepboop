#!/bin/sh
# Regenerate the schematic, the placed board and ERC/DRC reports from gen/design.py,
# using the official KiCad 9 Docker image.  Run from hardware/pcb:  gen/build.sh [outdir]
# outdir must be a relative path inside hardware/pcb (default: build).
set -e
OUT=${1:-build}
SES=${SES:--}   # autorouter session to import (path relative to hardware/pcb), or - for none.
                # With a session, gen/fixroute.py then finishes whatever the autorouter left open.
mkdir -p "$OUT"
cp beepboop.kicad_sym sym-lib-table "$OUT"/
[ -f "$OUT/beepboop-main.kicad_pro" ] || cp beepboop-main.kicad_pro "$OUT"/
docker run --rm -u "$(id -u)" -e HOME=/tmp -v "$PWD/..":/w -w /w/pcb kicad/kicad:9.0 sh -c "
  mkdir -p /tmp/.config/kicad/9.0 && cp /usr/share/kicad/template/*-lib-table /tmp/.config/kicad/9.0/ &&
  python3 gen/gen_sch.py $OUT && python3 gen/gen_pcb.py $OUT &&
  python3 gen/fanout.py $OUT/beepboop-main.kicad_pcb && python3 gen/critical.py $OUT/beepboop-main.kicad_pcb && python3 gen/finish.py $OUT/beepboop-main.kicad_pcb $SES &&
  cd $OUT && kicad-cli sch erc -o erc.rpt beepboop-main.kicad_sch && kicad-cli pcb drc -o drc.rpt beepboop-main.kicad_pcb &&
  if [ '$SES' != '-' ]; then for pass in 1 2 3; do
    grep -q '^\[unconnected_items\]' drc.rpt || break
    cd /w/pcb && python3 -u gen/fixroute.py $OUT/beepboop-main.kicad_pcb $OUT/drc.rpt --rip && python3 gen/refill.py $OUT/beepboop-main.kicad_pcb &&
    cd $OUT && kicad-cli pcb drc -o drc.rpt beepboop-main.kicad_pcb; done;
    for pass in 1 2 3 4; do
      grep -q '^\[\(track\|via\)_dangling\]' drc.rpt || break
      cd /w/pcb && python3 gen/tidy.py $OUT/beepboop-main.kicad_pcb $OUT/drc.rpt && cd $OUT && kicad-cli pcb drc -o drc.rpt beepboop-main.kicad_pcb; done;
    cd /w/pcb && python3 gen/widen.py $OUT/beepboop-main.kicad_pcb && cd $OUT && kicad-cli pcb drc -o drc.rpt beepboop-main.kicad_pcb; fi"
