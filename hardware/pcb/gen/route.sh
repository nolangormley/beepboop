#!/bin/sh
# Re-run the autorouter: placed board -> fan-out -> pre-routed RP2040 nets -> DSN -> Freerouting -> routing/beepboop-main.ses
# Needs Docker (KiCad 9 image), Java and xvfb-run, and FREEROUTING=/path/to/freerouting-1.9.0.jar
# (https://github.com/freerouting/freerouting/releases/tag/v1.9.0). Run from hardware/pcb.
# Then build the routed board with:  SES=routing/beepboop-main.ses gen/build.sh build
set -e
: "${FREEROUTING:?set FREEROUTING to freerouting-1.9.0.jar}"
OUT=routing/work
rm -rf "$OUT"; mkdir -p "$OUT"
cp beepboop.kicad_sym sym-lib-table beepboop-main.kicad_pro "$OUT"/
docker run --rm -u "$(id -u)" -e HOME=/tmp -v "$PWD/..":/w -w /w/pcb kicad/kicad:9.0 sh -c "
  mkdir -p /tmp/.config/kicad/9.0 && cp /usr/share/kicad/template/*-lib-table /tmp/.config/kicad/9.0/ &&
  python3 gen/gen_sch.py $OUT && python3 gen/gen_pcb.py $OUT && python3 gen/fanout.py $OUT/beepboop-main.kicad_pcb &&
  python3 gen/critical.py $OUT/beepboop-main.kicad_pcb && python3 gen/preroute.py $OUT/beepboop-main.kicad_pcb $OUT/beepboop-main.dsn"
# Freerouting 1.9.0 honours -mp (max passes); 2.x headless does not, and never writes the session.
(cd "$OUT" && xvfb-run -a java -jar "$FREEROUTING" -de beepboop-main.dsn -do beepboop-main.ses -mp ${PASSES:-14} -mt 1)
cp "$OUT/beepboop-main.ses" routing/beepboop-main.ses
cp "$OUT/beepboop-main.dsn" routing/beepboop-main.dsn
rm -rf "$OUT"
