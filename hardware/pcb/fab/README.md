# JLCPCB fab files (rev 0.1, UNROUTED, quoting only)

- `beepboop-main-gerbers.zip`: 4-layer Gerbers + Excellon drills from KiCad 9.
- `BOM_JLC.csv`, `CPL_JLC.csv`: JLC assembly BOM / placement, bottom side, SMD only.
  Switches, encoders, the Pi socket and JST headers are hand-soldered and left out.
  Parts with an empty LCSC column need to be picked by hand in JLC's BOM step.

Signal routing isn't done, so don't order from these. Regenerate after routing.
