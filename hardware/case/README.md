# BEEPBOOP case v3 (OP-1-style layout)

BEEPBOOP is the project name. This unit is personalised **DMTR-1**. It runs [OTTO](https://github.com/bitfieldaudio/OTTO) by bitfieldaudio and contributors; OTTO's software and design ideas are theirs, and this case is an independent enclosure with no copied branding.

**v3.20 (Dec 11):** fixed the floor not closing. The battery cradle's locating rim had front corner legs that reached 0.9 mm past the inside of the front wall, so they hit the shell. The front legs are now cut off (the back legs and the cradle screws still locate it), and a shell/floor overlap check now shows zero overlap. **Floor only**: `shell.stl` is unchanged from v3.18.

**v3.19 (Dec 10):** the protection board pocket now fits the measured board, 40.88 x 8 mm with no mounting holes. **Floor only**: `shell.stl` is unchanged from v3.18.

**v3.18 (Dec 9):** speaker mount corrected: the ears are at the middle of the two 30.5 mm sides and stick out along the 27.6 mm axis, so the speaker is turned 90 degrees (30.5 mm side along the case, ears front and back). The screen and grille are unchanged. `shell.stl` changed; **this is the final shell to print** (replaces v3.17).

**v3.17 (Dec 9):** the 1/4" jacks are gone; the back wall has just the two 3.5 mm jacks (IN and HP). They're **PJ-324M** 5-pin switched stereo jacks (M6 nose about 3 mm long, with a nut), so the wall is thinned to 1.2 mm in a 10 x 10 mm pocket on the inside round each 6.2 mm hole, leaving thread for the nut. `shell.stl` changed; **superseded by v3.18**. `quarter_jacks = true` brings the 1/4" pair back.

**v3.16 (Dec 9):** charger and buck fitted to the measured boards. **Floor only**: `shell.stl` is unchanged from v3.15 (the USB-C cut-out stays exactly where it was). The charger (31.09 x 18.14 mm) now screws down with 2 M2 screws into inserts in two bosses under its holes. The buck (19.45 x 15.6 mm, no holes) clicks into a pocket with rails on its two pad-free edges. See `renders/power_bays.png`.

**v3.15 (Dec 9):** speaker mount set to the calipered speaker: 27.6 x 30.5 x 15.15 mm, ear holes centred on the 30.5 mm axis, 37 mm apart, 6.1 mm back from the face. The screen and grille stay where they were. Only `shell.stl` changed. Ready to print.

**v3.14 (Dec 7):** speaker mount drawn round the DWEII 3 W 8 ohm cavity speaker (27 x 30 x 15 mm, listing dimensions): diagonal mounting ears, a round grille over the driver. Only `shell.stl` changed. Caliper the speaker when it arrives before printing the shell.

**v3.13 (Dec 7):** PC-style I/O plate for the Pi. The Pi is turned so its USB/Ethernet end sits against the right wall, behind a swappable printed plate (one per Pi model: `stl/io_shield_pi23.stl`, `io_shield_pi4.stl`, `io_shield_pi5.stl`). The RJ45 and USB-A extensions are gone. The Pico now talks to the Pi over the serial pins instead of USB (`firmware/pico/qmk/beepboop/README.md`, `firmware/pi/`). Also: the front, left and right switch-plate pads are wider and taller, run out to the wall and fuse into it, with a gusset underneath, so they're much stronger in PLA. The old layout is still there with `pi_io = "ext"`.

**v3.12 (Dec 7):** zip-tie retention for the 18650s, so a drop can't knock the cells out of the cradle. Two zip ties run lengthwise over each cell, down both cradle ends, through slots in the floor and along a 1 mm groove underneath. Only `floor.stl` changed.

**v3.11 (Dec 6):** the power switch is now a 12 mm latching pushbutton with an LED ring, in a round 12.2 mm hole. The protection board moved behind the charger to make room for its body. The buck is a TPS565201 board (size TBD).

**v3.10 (Dec 6):** four audio jacks on the back: 3.5 mm in, 3.5 mm headphones, 1/4" in and 1/4" line out, each with an engraved label. To make room, the RJ45 and USB-A extension sockets moved to the right wall, in front of the Pi. That also fixes a near-collision between the RJ45 body and the PiTFT's GPIO header. Interactive 3D viewer: `viewer/index.html` (needs to be served over http, since it fetches the STLs).

**v3.9 (Dec 6):** a future-ready audio input: a 3.5 mm IN jack hole on the back wall with a printed blanking plug, and an ADC bay on the floor. See **Audio input**.

**v3.8 (Dec 6):** the floor is fitted to the salvaged headlamp 18650 cradle (78.1 x 40 x 20, 4 screw holes).

**v3.7 (Dec 6):** battery power is now 2S: two Samsung 35E cells in series, a 2S protection board, a 2S USB-C charger and a 5 V / 5 A buck, each in its own floor cradle. See **Battery power**.

**v3.6 (Dec 6):** BEEPBOOP and DMTR-1 sit on one shared baseline. The top panel has engraved segment-style lettering: **BEEPBOOP** centred over the encoders and **DMTR-1** above the screen's top-left corner. See **Lettering** below.

**v3.3 (Dec 6):** the Pi is now swappable. Every external port is a panel-mount extension, and the Pi stack sits on standard M2.5 HAT standoffs. See **Swapping the Pi** below.

**v3.1 (Dec 6):** uses caliper-measured values: PiTFT glass 4.09 mm, Pi-to-DAC 12.76 mm, RCA 12.88 mm. The DAC's RCAs and 3.5 mm jack are desoldered, and both outputs move to panel jacks on the back: a 1/4" TRS line out and a switched 3.5 mm headphone jack that mutes the speaker. `audio_out = "rca"` rebuilds the stock-jack version (`stl/shell_rca_variant.stl`).

v3 adds a **removable switch plate**, a **speaker + amp**, and **battery power**. A test-fit strip is in `testfit/` for printing before anything else.

## Parts (all fit the SV08 bed, no splitting)
| Part | File | Size | Print |
|---|---|---|---|
| Test-fit strip | `testfit/testfit_strip.stl` | 6.8 x 2.7 in | **Print first.** Face-down, no supports, ~30-40 min |
| Top shell | `stl/shell.stl` | 10.5 x 5.25 x 1.4 in | Already flipped panel-down, no supports (panel-jack version) |
| Switch plate | `stl/switch_plate.stl` | 9.9 x 2.5 x 0.12 in | Already flipped top-down, no supports |
| Floor plate | `stl/floor.stl` | 10.5 x 5.25 x 0.1 in | Flat, standoffs up |
| Pi I/O plate | `stl/io_shield_pi23.stl` (2B / 3B / 3B+), `io_shield_pi4.stl`, `io_shield_pi5.stl` | 58 x 29 x 1.6 mm | Flat, outer face down. Print the one for the Pi you fit; the model is engraved on the inside |
| Input blanking plugs | `stl/input_blanking_plug.stl`, `stl/input_blanking_plug_quarter.stl` | 10 / 13.5 mm dia | Flange-down, no supports. Plug the unused IN holes |
| Battery cradle coupon | `stl/batt_coupon.stl` | 86 x 48 x 0.8 mm | Flat. Checks the cradle's hole pattern before the floor print |
| Button caps (optional) | `stl/button_plungers_optional.stl` | | Only if `pitft_buttons = true` |

Overall size: **10.5 x 5.25 x 1.5 in** (266.7 x 133.4 x 38.1 mm).

## Layout (top view)
- Top band, left to right: speaker grille, 2.2" PiTFT window, 4 EC11 encoders at 0.85 in pitch, vent slots over the Pi.
- Lower area: a removable switch plate with 30 MX keys (5x6 matrix): a 2x3 block on the left, a two-row keyboard (10 + 7 staggered), and a function row of 7.

## Lettering
- Engraved 0.6 mm into the top panel, 14-segment style (`segfont.scad`). The shell prints panel-down, so the letters are open recesses on the bed face: no supports and no bridging.
- BEEPBOOP: 8 mm tall, about 51 mm wide, centred over the four encoders.
- DMTR-1: 5.5 mm tall, left-aligned with the screen window, 2 mm above it.
- Both names share one baseline (2 mm above the window), so they read as one line across the panel.
- Colour: paint-fill the recesses (orange like the sketch, e.g. acrylic or a paint pen) and wipe the face with a damp cloth or a light sand. Or pause the print after layer 3 (0.6 mm at 0.2 mm layers) and swap filament for a two-colour inlay.
- To change the text: `logo_main` and `logo_unit` in `params.scad`. The font only has the letters it needs (A B C D E M O P R T, 0-3, "-" and space); add more to `SEG_FONT` in `segfont.scad`. Asserts check that both names stay clear of the screen window, the vents and the back wall.
- Setting `logo_unit = ""` drops the personalisation for other builds.

## Encoders (EC11 on KY-040 boards, D-shaft)
- **Panel:** a 7.3 mm hole for the M7 bushing, with the top thinned to 1.6 mm around it so the nut gets thread. A blind slot underneath, pointing to the back wall, takes the anti-rotation tab. It stops 0.4 mm short of the top surface, so nothing shows. Turn each encoder so its tab points to the back.
- **KY-040 boards:** they hang under the panel with the long side running toward the back wall and the header at the back end. The 0.85 in pitch clears the 19 mm board width.
  - There's about 2 mm between the header and the back wall, so **solder the wires straight to the header pins**; dupont plugs won't fit.
  - The board's M3 hole isn't used, because the panel nut holds everything.
  - Board bottom to the Pi's USB plugs: 2.15 mm.
- **For the brass knobs:**
  - **Spacing:** 0.85 in (21.6 mm) centre to centre. Keep knobs **0.75 in (19 mm) or less** in diameter to leave a finger gap; 0.70 in matches the renders.
  - **Shaft:** 6 mm D-shaft, flat at about 4.5 mm across. Measure yours, because some are 4.5 and some 5.0.
  - **Shaft above the panel top:** shaft length from the mounting face minus 1.6 mm. That's 18.4 mm for a 20 mm shaft, or 13.4 mm for a 15 mm shaft.
  - **Bushing and nut:** the bushing sits about 5 mm above the panel. The M7 nut plus washer is about 2.5 mm thick and 11 mm across the corners.
  - **Knob underside:** give it a recess of at least 12 mm diameter x 3 mm deep so it rides over the nut, or set the knob bottom 3 mm above the panel.
  - **Bore depth:** about 10 mm, or a little less than the shaft above the nut. A set screw (M3) or a tight D-bore both work.
- The encoder push switches (SW pin) work as well, so each knob can also be pressed.

## Key matrix wiring
See [`../wiring/WIRING.md`](../wiring/WIRING.md): the 5x6 assignment, diagrams of the solder side and the top, diode direction (1N4148, ROW2COL), the Pico GPIO plan, and `matrix.csv` / `matrix.json` for the firmware.

## Removable switch plate
- 3 mm thick, with 1.5 mm skin at each 14 mm cut-out and an underside relief, so MX switches click in properly.
- It loads from the **top** and sits flush with the panel on 9 pads under the panel edge, held by **9 M2 x 6 countersunk screws** into M2 heat-set inserts in the pads.
- Workflow: click the switches into the plate, hand-wire the matrix and solder it to the Pico on the bench, then lower the whole thing into the case and screw it down. The Pico sits on the floor, so its wires just need enough slack. You never have to open the bottom to service the keys.
- The back pads sit between the keys and between the PiTFT's tact switches. An assert checks this.
- **Strength in PLA (v3.13, `renders/plate_pads.png`):** the 6 front, left and right pads are 8 mm wide (2.4 mm of plastic round the insert, up from 1.4), 5 mm tall, and run all the way out to the wall and fuse into it, with a 5 mm gusset down the wall. Key presses now load the wall as well as the layer line under the panel. The 3 back pads can't grow, because the screen PCB sits right under them, so they stay 6 x 3.5 mm. They're between the function keys, which take the least force.
- Print the shell with **4 perimeters and 30-40% infill** (gyroid or cubic). Set the inserts at about 200 °C and let them sink in under their own weight; don't push. If you want more margin, add a modifier for 100% infill over the pads, or print the shell in PETG.

## Speaker and amp
- **Speaker: DWEII 3 W 8 ohm cavity speaker** (JST-PH2.0 leads), calipered at 27.6 x 30.5 x 15.15 mm. It sits top-left, face up against the panel underside, in a cradle (`renders/speaker_mount.png`), with the 30.5 mm side running along the case.
  - Its two mounting ears sit at the middle of the 30.5 mm sides and stick out front and back (along the 27.6 mm axis), with holes 37 mm apart, 6.1 mm back from the face. The cradle has a notch in each long wall and a 6.1 mm M2 insert boss under each hole. Screw it up with **2 M2 x 5** screws.
  - The grille is a round hex pattern centred on the driver (`renders/speaker_grille.png`). The driver diameter (22 mm) is still a guess; the grille holes stay inside it either way.
  - I moved it from the right to the left because there's no room above the Pi + DAC stack: a 15.3 mm box needs 15.3 mm, and there's only about 13 mm over the HAT and 11 mm over the Pi's USB end. On the right the grille stays as a vent over the Pi. Top-left is also where the OP-1 has its speaker.
- **PAM8302** amp: on the floor directly under the speaker, located by 4 corner posts plus a square of foam tape.
- Amp input: fed through the headphone jack's switch contacts (see Audio below), so plugging in headphones mutes the speaker.

## Audio (RCAs and on-board 3.5 mm jack desoldered)
Back wall, left to right as seen from the front (engraved labels in brackets), both at 12 mm centre height:
| x (mm) | Jack | Why there |
|---|---|---|
| 24 | 3.5 mm line in [IN] | behind the speaker; low so it clears the magnet |
| 72 | 3.5 mm headphones / line out [HP] | under the screen; low so it clears the PiTFT's GPIO header |

Both are **PJ-324M** jacks: 5-pin switched stereo, PCB-style body with an M6 nose about 3 mm long and a nut. Each goes through a 6.2 mm hole. The wall round each hole is thinned to 1.2 mm in a 10 x 10 mm pocket on the inside (`hp_recess`, `hp_wall_left`), so the nose comes through far enough for the nut. Solder wires straight to the pins. The body clearance (13 mm x 18 mm deep) is checked against the speaker, amp, PiTFT header and bosses.

The Pi's own USB and Ethernet ports come out through the **I/O plate** on the right wall (v3.13).

**Finding the pins:** with nothing plugged in, beep the pins with a meter. Two pairs beep (tip/tip-NC and ring/ring-NC) and stop when a plug goes in. The pin that's continuous with the nose is the sleeve (GND).

| Jack | Pin | Wire to |
|---|---|---|
| 3.5 mm HP | Tip / Ring / Sleeve | the pads of the DAC's removed 3.5 mm jack: L / R / GND |
| | Tip-NC, Ring-NC | each through a 10 k resistor into PAM8302 A+ |
| PAM8302 | A- | GND |
| | Speaker +/- | the speaker; never to GND (bridged class-D output) |
| 3.5 mm IN | Tip / Ring / Sleeve | the USB line-in board's L / R / GND (future); switch pins unused |

With nothing plugged into HP, the NC contacts pass the signal to the amp and the speaker plays. A plug lifts the NC contacts and the speaker goes quiet. The HP jack doubles as the line out (use a 3.5 mm to RCA or 1/4" cable). Volume is set in software; the PAM8302's trim pot sets the speaker's maximum. The JustBoom's RCA pads are no longer used.

## Audio input (future-ready, unpopulated)
The case is ready for line input, though nothing is installed yet.
- **Jack:** 3.5 mm IN on the back wall (table above), wired straight to the line-in board.
- **Blanking plug:** `stl/input_blanking_plug.stl` push-fits the IN hole until the input is populated (`input_blanking_plug_quarter.stl` is only for the old 1/4" layout). Each has a flange and a split shank that snaps through the wall. Print them flange-down.
- **ADC bay:** a 32 x 22 mm corner-post cradle on the floor, between the buck and the Pico (`adc_pcb`, GUESS). It fits a small USB audio interface board or a PCM1808-type I2S ADC breakout.

How to populate it later:
1. **USB audio interface (recommended).** Strip a small stereo line-in USB interface down to its board and put it in the bay. Wire the IN jack to its line input. The Pi's USB ports face out through the I/O plate now, so a short right-angle USB cable has to loop out to one of them; a pass-through slot in the I/O plate (plate-only change) is the plan. It shows up as a second ALSA card, so no device-tree changes are needed. Avoid mono "mic in" dongles.
2. **PCM1808 I2S ADC (experimental).** It can share the I2S bus with the DAC (BCLK GPIO18, LRCLK GPIO19, ADC data into GPIO20). But it needs its own master clock and a combined DAC+ADC overlay, and clocking it alongside the JustBoom is fiddly. Only worth it if USB latency is a problem.
- Either way, the software has to be set up to use the input (for sampling or looping). That's separate from the case.

## Battery power (2S, v3.7)
Pack: **2x Samsung INR18650-35E in series** (2S, 7.2 V nominal, 8.4 V full, 3500 mAh, about 25 Wh). Check both cells read within 0.05 V of each other before wiring them in series. Charge them to the same level first if they don't.

Layout (floor, under the keyboard, see `renders/power_bays.png`):
- **2x 18650 cradle** front-left: the cradle salvaged from a headlamp, 78.1 x 40 x 20 mm, with its original board discarded. It sits in corner locating rims and is held by 4 M2 countersunk screws from below, with nuts in the cradle's counterbored holes. Hole layout (`batt_holes`): two holes 13.35 mm from the negative (spring) end, 32 mm apart; the far holes are 50 mm and 40 mm on from those. Coupon-tested (Dec 6): the 50 mm row is at the front (y 4) and the 40 mm row at the back.
- **Cell retention (v3.12, `renders/battery_zipties.png`)**: one zip tie per cell, up to 3.6 mm wide. Each runs from a floor slot 2.4 mm past one end of the cradle, up the end, lengthwise over the top of the cell, down the other end, through the other slot, and back along the 1 mm groove in the floor underside (`renders/battery_zipties_under.png`). Put the head on the right-hand end (the free side, away from the power switch), pull it snug, and trim the tail. A strip of thin foam tape on top of each cell under the tie keeps it tight. To swap the cells, snip the ties and fit new ones. The ties add 1.3 mm above the cells, which leaves about 3 mm under the key switches.
- Rewire the cradle to **series** even if it came wired in parallel: remove any link joining both positives or both negatives, and run one wire from the + of cell 1 to the - of cell 2. That junction is the BMS **BM** tap.
- **2S protection board** (40.88 x 8 mm strip, B+ / BM / B- / P+ / P-, no mounting holes) in a corner-post pocket behind the charger and buck. Press it in and add a dab of glue.
- **2S USB-C charger** (measured 31.09 x 18.14 mm) against the left wall, behind the holder. Its USB-C port sticks out 1.39 mm and pokes into the left-wall cut-out. It's held by **2 M2 x 4 screws** into M2 inserts in two bosses under its holes (5.6 mm from the USB-C end, 13.5 mm apart), plus corner posts at the far end. The B+/B- pads at the far end have 6 mm of wire room before the buck.
- **5 V buck** (TPS565201 board, measured 19.45 x 15.6 mm, no mounting holes) right of the charger. It sits in a pocket: two short rails on its pad-free edges, each with a step it rests on and a small lip it clicks under. Both pad edges (GND/VOUT and GND/VIN) are left open for wires. Add a dab of hot glue if it rattles.
- **Power switch**: a 12 mm metal latching pushbutton with an LED ring (3-6 V), in a 12.2 mm round hole in the left wall, in front of the USB-C port. The thread measures 11.8 mm, and the 2.5 mm wall leaves plenty of thread for the nut. The body gets 26 mm of depth behind the wall (GUESS).
- The protection board and the ADC bay use corner-post cradles (PCB resting 3 mm above the floor). Press them in and add a dab of hot glue.

Wiring:
1. Cells in series in the holder. Holder - -> BMS **B-**, the cell-to-cell link -> **BM**, holder + -> **B+**.
2. BMS **P+ / P-** is the pack output. It goes to the charger's battery terminals (BAT+ / BAT-), so the charger charges through the protection board.
3. P+ -> pushbutton **C/NO** contacts -> buck **VIN**. P- -> buck **GND**. The charger stays on the pack side of the switch, so the unit charges with the switch off.
   - **LED ring:** LED+ to the buck's **5 V out**, LED- to **GND**. It lights whenever the unit is on. The ring is rated 3-6 V with its resistor built in, so add nothing. Check the switch's current rating covers about 1.5 A at 8.4 V; most 12 mm metal switches are rated 2-3 A DC.
   - **For a later Pi 5** (about 3.5-4 A from the pack), don't run pack current through the switch. Wire the switch to the buck's **EN** pin instead, if the TPS565201 board exposes one, or have it drive a P-MOSFET high-side switch.
   - **Fuse:** add an inline 3 A fuse (blade or polyfuse) on P+ right after the protection board.
4. Buck **5 V out** -> GPIO 5 V (pins 2/4) + GND (pin 6), soldered at the DAC's breakout. Also take 5 V to the PAM8302. Also take 5 V + GND to the Pico's **VSYS** (pin 39) and GND (v3.13: it's no longer powered over USB from the Pi).
- Feeding 5 V through GPIO bypasses the Pi's polyfuse. The buck's own current limit and the BMS over-current trip are the protection.
- Charging while playing works, but IP2326 boards top out around 15 W input, so the pack charges slowly while the synth runs.
- The external micro-USB power cut-out on the back stays for bench use. Don't connect both supplies at once.
- Runtime: about 25 Wh. A Pi 2B rig draws about 4 W, which gives roughly 5-6 h. The same pack and buck also cover a later Pi 5 (5 V / 5 A).

## Pi I/O plate and swapping the Pi (v3.13)
The Pi sits back-right with its **USB/Ethernet end against the right wall**, like a PC motherboard. The wall has a notch, open at the bottom so the ports slide up into it when the floor goes on. A **printed I/O plate** (1.6 mm) sits flush in a rebate round the notch, held by **2 M2 x 5 screws** into M2 inserts in the wall. Each Pi model gets its own plate, because the Pi 4 swaps the Ethernet and USB positions:

| Plate | Fits | Openings (front to back) |
|---|---|---|
| `io_shield_pi23.stl` | 2B, 3B, 3B+ | Ethernet, USB x2, USB x2 |
| `io_shield_pi4.stl` | Pi 4 | USB x2, USB x2, Ethernet |
| `io_shield_pi5.stl` | Pi 5 | Ethernet, USB x2, USB x2 (Pi 5 port positions are a GUESS: check against the board) |

Everything else stays inside:

| Outside | Goes to |
|---|---|
| USB-C charge port, power switch | 2S charger + 5 V buck -> 5 V into the GPIO 5 V pins (2/4, GND 6), soldered at the DAC's breakout |
| 3.5 mm headphones / line out | DAC pads (and the PAM8302 through the jack's NC contacts) |
| 3.5 mm line in | USB line-in board in the ADC bay (future), looped out to a Pi USB port on the I/O plate |
| Keys + encoders | Pico -> Pi serial pins 8/10 (no USB cable) |
| I/O plate | Pi Ethernet + 4 USB |
| microSD | faces into the case now; reach it through the slot in the floor, under the SD end |

- **Layout:** the Pi PCB's back edge is 5.5 mm from the back wall, which keeps the plate off the rounded corner. The power/HDMI edge faces forward into the case and isn't used. The GPIO header runs along the back, so the screen wires coming along the back wall drop straight onto the DAC breakout.
- **4th encoder:** the DAC now sits under the right-most encoder, with 0.4 mm to spare (asserted). Solder that KY-040's wires straight to its pins rather than using a dupont plug, and keep the wires on the DAC breakout flat.
- **Mounting:** the standard 58 x 49 mm pattern on M2.5 inserts in the floor; M2.5 standoffs, Pi, then DAC.
- **To swap:**
  1. Unscrew the floor (7 M3) and lower it; the Pi comes with it.
  2. Remove the 4 top screws and lift off the DAC. The screen and power wires stay soldered to the DAC's breakout.
  3. Unplug the Pico's serial wires from the header, unscrew the standoffs, and lift the Pi out.
  4. Fit the new Pi, unscrew the I/O plate and fit the one for that model, and close up.
- **Pi 4:** same 11 mm standoffs. Add a stick-on heatsink.
- **Pi 5:**
  - The Active Cooler + 17 mm standoffs no longer fit, because the DAC would hit the 4th encoder. Use the standard 11 mm standoffs and a **low stick-on heatsink (6 mm or less, GUESS)**. OTTO's load is light, so passive cooling should be fine; check for throttling with `vcgencmd get_throttled`.
  - **Power:** a Pi 5 wants 5 V / 5 A. Fed through GPIO, set `usb_max_current_enable=1` in config.txt, or the USB ports are limited to 600 mA. Check that the TPS565201 board is rated for 5 A.
  - **Software:** check the JustBoom overlay on the Pi 5 before committing.
- **Old layout:** `pi_io = "ext"` brings back the v3.12 layout (USB/Ethernet end inward, RJ45 + USB-A extensions on the right wall, SD slot in the wall, optional `hdmi_back` holes). `stl/shell_rca_variant.stl` uses it.

## Connecting to a computer
- **Ethernet (easiest):** plug a cable straight from a laptop into the Pi's port on the I/O plate. No router is needed: `ssh beep@beepboop.local` works over the link-local address (mDNS), on macOS, Linux, and Windows 10+.
- **Wi-Fi:** the Pi 3, 4 and 5 have it built in. The Pi 2B needs a dongle, which plugs into the I/O plate from outside. Use a nano dongle (e.g. an RTL8188-type), which sticks out only about 7 mm, rather than a full-size one.
- **USB:** the Pi 2B can't act as a USB device, so a laptop can't talk to it over USB, and a Teensy or another Pico wouldn't change that: it would only add a USB serial console, and the 2B's one header serial port is now used by the key link. The Pi 4 and 5 can do USB gadget mode (network over USB) through their USB-C port, but that port faces into the case. Ethernet or Wi-Fi is the way in.
- **Reflashing the keys:** the Pico still enumerates as a normal USB keyboard. Open the floor, plug the Pico into the computer, and flash it as usual.

## Other internals (unchanged from v2)
- **Pi + JustBoom DAC**: back-right, turned 180 deg. Swappable, see above.
  - Power, HDMI and the DAC's RCA + 3.5 mm jacks come out the back.
  - The microSD card is reachable through the right wall.
  - (v3.13: the Pico now talks to the Pi over serial; see the I/O plate section.)
  - (v3.13: the Pi's own ports come out through the I/O plate; see above.)
- **PiTFT 2.2"**: hand-wired with 7 wires on pins 1, 2, 6, 19, 22, 23, 24.
  - Leave pin 12 off: the backlight is always on through R10.
  - Don't wire 27/28.
  - Zip-tie anchors guide the wires along the back wall, over the Pi's USB end, and to the DAC's breakout. Cut 30 cm.
- **Pico** on the floor in front of the Pi.

## Hardware
| Item | Qty |
|---|---|
| M3 heat-set insert (4.0 mm hole) + M3 x 8 countersunk | 7 (shell to floor) |
| M2 x 8 countersunk + M2 nut | 4 (battery cradle) |
| M2 heat-set insert (3.2 mm hole, 3 mm long) | 9 plate pads + 4 Pico + 4 screen + 2 speaker + 2 I/O plate = 21 |
| M2.5 heat-set insert (3.6 mm hole) | 4 (Pi) |
| M2.5 male-female standoffs | 4 x 11 mm (every Pi in the I/O-plate layout); + 4 M2.5 x 5 screws |
| M2 x 6 countersunk | 9 (switch plate) |
| M2 x 5 | 12 (Pico, screen, speaker, I/O plate) |
| M2 x 4 + M2 insert | 2 (charger) |
| 2.5 mm zip ties | 4 |
| Zip ties, about 3.6 x 200 mm (one per 18650) | 2 |
| 12 mm metal latching pushbutton, LED ring 3-6 V (12.2 mm hole) | 1 |
| 2x Samsung 35E 18650, 2S protection board, IP2326 2S USB-C charger, TPS565201 5 V buck board | 1 set |
| 0.5 in bumper feet | 4 |
| Jumper wire for the Pico serial link (TX, RX, GND, 5 V) | 4 |

## Guesses (all `// GUESS` in params.scad; measure, edit, re-render)
Test strip 1 (Dec 6): switches and encoder fit perfectly, so `mx_cut` 14.0, the 1.5 mm skin, `enc_hole` 7.3 and the 1.6 mm encoder skin are locked. About 0.5 mm of white frame showed on the PiTFT's FPC-side edge. The window now overlaps the active area by 0.3 mm per side and is shifted 0.4 mm away from the FPC and 0.2 mm away from the header (`pitft_bezel`, `pitft_win_off`).
Measured and in: PiTFT glass 4.09 mm, PiTFT frame 0.66/1.0 mm, Pi PCB to DAC PCB top 12.76 mm, RCA height 12.88 mm.
1. **Speaker**: measured (27.6 x 30.5 x 15.15, holes 37 mm apart, 6.1 mm back). Only the ear width/thickness and the 22 mm driver diameter are guesses, and neither affects the fit.
2. **18650 cradle** (measured 78.1 x 40 x 20). Hole pattern verified with the coupon. The zip ties assume the cell tops are no higher than the 20 mm cradle height, and that the cells are centred about 11 mm and 31 mm from the cradle's front edge (`tie_y`).
3. **Charger and buck**: measured (31.09 x 18.14 with holes, 19.45 x 15.6). Still guesses: both PCB thicknesses (1.2 / 1.6), the buck's tallest part (5 mm), and the protection board's thickness (1.2).
4. **Power switch** body depth behind the wall (26 mm assumed) and the TPS565201 board size.
5. **Panel jacks**: PJ-324M chosen; the 10 x 10 mm wall pocket assumes its body is about 8 mm across. Check one when they arrive.
6. **PAM8302** size, **KY-040 encoder offset on its board** (9.5 mm from the front end), the DAC's remaining part height once its jacks are off (4 mm).

Battery cradle to switch bottoms: 4.3 mm of clearance.

## Editing
- `params.scad`: every dimension. Inches for the case, mm for fasteners and datasheet values.
- `case.scad`: layout, asserts and geometry. `part = assembly | exploded | shell | shell_print | plate | plate_print | floor | plungers | internals | power | jack_plug | jack_plug_14 | vp`.
- `components.scad`: placeholder models for renders only.
- `testfit.scad`: the test strip, built from the same params.
- `segfont.scad`: the segment-style lettering used for the panel names.
- `batt_coupon.scad`: thin test coupon for the battery cradle's hole pattern.

The asserts cover:
- key count = 5x6
- the stack vs the panel
- Pi vs keys
- encoders vs the HAT
- plate screws vs keys, case bosses, the screen PCB and the PiTFT tact switches
- speaker fit
- battery, charger, power switch and Pico clearances
- bed size
- lettering vs the screen window, vents and back wall
- every back-wall jack vs the speaker, amp, PiTFT header, encoders, case bosses, each other and the Pi plug zone; right-wall sockets vs bosses and switches; ADC bay vs the other floor modules

Tested with OpenSCAD 2021.01.
```
openscad -D 'part="shell_print"' -o stl/shell.stl case.scad
openscad -D 'part="plate_print"' -o stl/switch_plate.stl case.scad
openscad -D 'part="floor"'       -o stl/floor.stl case.scad
openscad -o testfit/testfit_strip.stl testfit.scad
```

## Credits
- [OTTO](https://github.com/bitfieldaudio/OTTO) by bitfieldaudio and contributors: the software this box runs.
- Adafruit PiTFT 2.2" HAT dimensions are from Adafruit's open-source EAGLE files.
- BEEPBOOP case design and the DMTR-1 personalisation: the project's own.
