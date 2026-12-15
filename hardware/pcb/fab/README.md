# JLCPCB fab files (rev 0.1, UNROUTED, quoting only)

- `beepboop-main-gerbers.zip`: 4-layer Gerbers + Excellon drills from KiCad 9.
- `BOM_JLC.csv`, `CPL_JLC.csv`: JLC assembly BOM / placement, bottom side, SMD only.
  Switches, encoders, the Pi socket and JST headers are hand-soldered and left out.
  Regenerate with `python3 gen/bom.py <pos.csv>`; LCSC numbers live in gen/design.py and were checked for JLC stock on 2026-12-12.

Signal routing isn't done, so don't order from these. Regenerate after routing.
