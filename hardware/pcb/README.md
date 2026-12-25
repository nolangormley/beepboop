# BEEPBOOP main board (rev 0.2, draft)

One PCB that replaces the hand-wired key matrix, the Pico, the JustBoom DAC, the speaker amp board
and the charger / protection / buck modules. Any 40-pin Raspberry Pi plugs into it from underneath,
like a HAT turned upside down: the target is the **Pi Zero 2 WH** (the Zero 2 W with the header
already fitted), and the 2B / 3B / 3B+ / 4 also fit. The Pi 5 is out of scope.

Status: **schematic re-checked against the datasheets (rev 0.2), placed, routed except 1
connection (see [Routing](#routing)), not yet fabricated. Don't order until DRC shows 0 unconnected.** For a design review, start with [REVIEW.md](REVIEW.md): it lists what
was checked, what changed in rev 0.2 and the open questions.

| File | What it is |
|---|---|
| `REVIEW.md` | Design review notes: what each block does, what was checked against which datasheet, open questions. |
| `beepboop-main-schematic.pdf` | The schematic as a PDF (6 pages: root + `pi`, `power`, `mcu`, `keys`, `audio`). |
| `beepboop-main.kicad_pro` / `.kicad_sch` / `.kicad_pcb` | KiCad 9 project. |
| `beepboop.kicad_sym` | Symbols KiCad's library lacks: HY2120, FS8205A (and PCM1808, used only by the line-in variant). |
| `gen/` | Python that generates the schematic and the board from one netlist file, `gen/design.py`. See [Regenerating](#regenerating). |
| `renders/`, `reports/` | Renders, ERC and DRC reports. |
| `bom.csv`, `fab/` | Bill of materials, and the JLC files (Gerbers, drill, BOM, placement). |
| `routing/` | The autorouter session the board was routed from. |

## What is on it

```
 USB-C ──► BQ25887 2S boost charger ──► VBAT (6.0-8.4 V) ◄── 2S 18650 pack (JST-XH: B-, mid, B+)
   │                  (cell balancing)     │   3 A PTC fuse, HY2120 + 2x 8205A protection on B-
   │                                       ├──► TPS565208 buck ──► +5 V (5 A) ──► Pi 5V pins 2/4, amp, LDOs
   │                                       │       ▲ EN = power button OR Pi "hold" (soft power-off)
   └─ D+/D- ──► RP2040 (QMK) ◄── 5x6 MX matrix + 4 EC11 encoders
                   │  UART0 ──► Pi GPIO14/15     SWD + RUN ◄── Pi GPIO22/23/24 (reflash from the Pi)
                   └─ GP28 ADC: battery voltage (same divider as the hand-wired unit); GP29: aux input
 Pi I2S (Pi is clock master) ──► PCM5102A DAC ──► TPA6132A2 headphone amp ──► 3.5 mm jack (JST J6)
                             ──► MAX98357A 3 W mono amp ──► speaker (on/off from Pi pin 37, OTTO's MASTER screen)
 Pi SPI0 ──► display header J2 (generic 2.2" ILI9341 SPI module, pin-for-pin), PWM backlight
```

The line-in (PCM1808 ADC with the DAC as clock master) was dropped in rev 0.2. It is still in
`gen/design.py` behind `BEEPBOOP_AUDIO=5122` if it's ever wanted back.

## Mechanics: how it sits in the case

The board lives directly under the top panel, at MX switch height, so the switches solder straight
into it and clip into the existing removable switch plate.

| Item | Height above case bottom (z, mm) |
|---|---|
| Plate / panel top | 38.10 |
| Board top (switch housings sit on it) | 33.10 |
| Board bottom | 31.50 |
| Encoder body bottom (encoders hang under the board) | about 25.0 |
| Pi PCB top (any 40-pin Pi) | about 12.0 |

Outline, in case coordinates (x from the left outer face, y from the front outer face):

- **Key zone** x 15.0 to 251.6, y 15.2 to 71.5. It clears the plate's front, left and right screw
  pads. The back pads get a notch (x 59.66) and two slots (x 117.93, 199.57).
- **Band** x 105.5 to 262.5, y 71.5 to 128.5, right of the display, under the encoders and over the Pi.
  There is a notch for the back case boss at x 121.5.
- **USB-C tab** at the left wall, y 46.5 to 62.5.
- **Left open:** the speaker and the display keep their own bosses, and the board stops short of them.

### Case changes this board needs (case v4)

1. **Encoders:** they mount *under* the board, with the bushing coming up through a 7.5 mm hole in
   the board and through the panel. Make the panel holes plain 7.3 mm through-holes, with no 12 mm
   pocket and no tab slot. Use EC11E encoders with a **25 mm** shaft to keep today's knob height
   (20 mm shafts sit 5 mm lower). There is no panel nut: the 2 mounting tabs and 5 pins hold the encoder.
2. **Pi:** it now hangs about 19.5 mm under the board on the 2x20 socket plus one 2x20 stacking riser.
   Its USB / Ethernet end stays at the right wall, but about 6 mm higher than in v3. The I/O shield
   cut-outs (`io_shield_pi23` / `pi4`) move up to match. **Pi Zero 2 WH:** it plugs into the same
   socket and uses the two holes on the header edge (H3/H4) plus H9/H10, 23 mm in. Its micro-USB and
   mini-HDMI ports then face into the case, 23 mm from the back wall, so the I/O shield isn't used;
   network is Wi-Fi. Its SD card is at the end nearer the encoders.
3. **Mounting:** the Pi mounting holes take M2.5 male-female standoffs. The male end goes up through
   the board into 4 new M2.5 inserts in short bosses on the panel underside (1.95 mm tall). Four M2
   holes (H5 to H8, in the band) take matching M2 bosses. The key zone hangs from the switch plate
   through the switches.
4. **USB-C** moves up from the floor charger to z ≈ 29.9, centred at y 54.5 on the left wall. Make the
   wall cut-out at that height (12.5 x 7 mm for the plug overmold).
5. **Floor:** the charger, buck, BMS and ADC bays go away. Only the battery holders, the power
   button body and the Pi remain under the board.
6. **Back-wall jacks:** the headphone jack wires to JST-PH J6 (tip, ring, sleeve; the jack's switch
   contact is not used). The line-in jack has nothing to connect to on this board. The speaker wires to J5.

## Pin maps

### Pi 40-pin header (J1)

| Pi pin | BCM | Net | Use |
|---|---|---|---|
| 2, 4 | 5V | +5V | board powers the Pi (back-powering: never also plug in the Pi's own power port) |
| 1, 17 | 3V3 | +3V3_PI | pull-ups for the charger status lines |
| 3, 5 | 2, 3 | I2C_SDA / SCL | BQ25887 charger (0x6B), optional |
| 7 | 4 | PWR_SW_SENSE | power button state, `gpio-shutdown` |
| 29 | 5 | PWR_HOLD | holds the buck on until halt, `gpio-poweroff` |
| 8 / 10 | 14 / 15 | UART | to RP2040 GP1 / from GP0 (same link as the Pico build) |
| 12, 35, 40 | 18, 19, 21 | I2S | BCK, LRCK, data out (the Pi is the clock master) |
| 19, 21, 23, 24, 22, 13 | 10, 9, 11, 8, 25, 27 | LCD | MOSI, MISO, SCK, CS, DC, RST |
| 32 | 12 | LCD_BL | backlight PWM (through Q1/Q2) |
| 37 | 26 | AMP_EN | speaker on (high) / off (low), as on the hand-wired unit |
| 36 | 16 | CHG_INT | charger interrupt |
| 15, 16, 18 | 22, 23, 24 | RP_SWCLK / SWDIO / RUN | reflash or reset the RP2040 from the Pi |
| 26, 11, 31, 33, 38 | 7, 17, 6, 13, 20 | spare | on J3 (unpopulated 1x7 header) |

`/boot/firmware/config.txt`:

```
dtparam=i2c_arm=on
enable_uart=1
dtoverlay=hifiberry-dac             # PCM5102A, Pi is I2S master
dtoverlay=gpio-shutdown,gpio_pin=4,active_low=1
dtoverlay=gpio-poweroff,gpiopin=5,active_low=1
dtoverlay=fbtft,spi0-0,ili9341,dc_pin=25,reset_pin=27,rotate=270,speed=48000000   # generic module, /dev/fb1 (untested)
```

### Display (J2)

The board is built for the cheap generic 2.2" 240x320 ILI9341 SPI module (red PCB, 1x9 header, about
$5-8; the 2.4" version has the same header and works too, but needs a bigger window). J2 is in the
module's own pin order, so a straight 9-wire cable (or a 1x9 header) connects them:

| J2 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Module | VCC | GND | CS | RESET | DC | SDI | SCK | LED | SDO |
| Board | +3V3 | GND | GPIO8 | GPIO27 | GPIO25 | GPIO10 | GPIO11 | switched 3V3 (GPIO12 PWM) | GPIO9 |

Leave the module's touch pins (if it has them) and SD-card pins unconnected. The panel is the same
ILI934x family as the Adafruit PiTFT 2.2", so OTTO's framebuffer path is unchanged: only the overlay
line in config.txt changes. Check the module's mounting holes against the case before printing; they
differ from the PiTFT's.

A bare FPC panel (no module PCB) is a few dollars cheaper but needs a panel-specific FPC connector and
backlight circuit on this board, and the pinouts vary between sellers, so it wasn't used.

### RP2040 (U7)

Wired exactly like the hand-wired Pico build, so the QMK `.uf2` that runs in the delivered unit (with
the battery reading) runs on this board unchanged.

| GPIO | Use |
|---|---|
| GP0 / GP1 | UART0 TX → Pi RXD, RX ← Pi TXD |
| GP2-GP6 | ROW0-ROW4 |
| GP12-GP7 | COL0-COL5 (C0 on GP12, as in `keyboard.json`; ROW2COL, diode cathodes on the columns) |
| GP13-15, 16-18, 19-21 | encoders 1-3: A, B, switch |
| GP22, GP26, GP27 | encoder 4: A, B, switch (as on the Pico build) |
| GP25 | status LED |
| GP28 / ADC2 | battery voltage: switched pack → 120 k / 33 k (ratio 4.64, 8.4 V reads 1.81 V), as built by hand |
| GP29 / ADC3, GP23, GP24 | J8 aux: one analog input (pot or pedal, 0-3.3 V) and two spare GPIO |
| USB | to the USB-C port: a normal QMK keyboard, and the UF2 bootloader (hold BOOTSEL, SW31) |

Flashing from the Pi, with no case opening (openocd 0.12+):
`openocd -f interface/raspberrypi-native.cfg -c "adapter gpio swclk 22; adapter gpio swdio 23; adapter gpio srst 24" -f target/rp2040.cfg -c "program beepboop.elf verify reset exit"`

## Power notes

- **Charger:** BQ25887 boosts USB 5 V to charge the 2S pack at 1.5 A (default), with 4.2 V per cell
  and its own cell balancing through the mid tap. The input limit is set to 1.48 A by R (ILIM = 750 Ω),
  and the CC pins advertise a 5 V sink (5.1 k). There is **no power path**: the system always runs
  from the pack, and the charger tops it up. With the system drawing current, charging may not reach
  "done" before the 12 h safety timer. That's harmless.
- **TS:** a fixed divider makes the charger see 25 °C. To get real temperature cut-off, swap the
  10 k (NTC stand-in) for a 103AT NTC taped to the cells.
- **Protection:** HY2120-CB (4.28 V over / 2.9 V under) with 2 dual N-FETs (8205A) in parallel on the
  negative side. Board GND = pack P-. A 3 A-hold / 5 A-trip PTC is in series with B+.
- **Soft power:**
  - The latching button feeds the buck enable through a diode and 47 k, with 100 k to GND (EN needs
    1.6 V; this gives over 3 V even with a 6 V pack).
  - The Pi keeps the buck enabled through PWR_HOLD until it has halted, and reads the button on
    PWR_SW_SENSE.
  - With no Pi software set up, the button simply switches the power.
- **Buck:** TPS565208, 5.02 V (56 k / 10 k), 5 A part. A Zero 2 W plus the amp at full volume is
  under 2 A; a Pi 4 under load plus the amp is about 3 A, which is near the JST-XH battery connector's
  3 A rating at a low pack.
- **3.3 V:** two AP2112K. One is digital (RP2040, flash, DAC logic, display). The other is analog,
  for the PCM5102A AVDD/CPVDD and the headphone amp.

## Audio notes

- **PCM5102A:** I2S slave of the Pi, clocked by its internal PLL from BCK (SCK tied low), I2S format,
  normal filter, no de-emphasis. This is the classic HiFiBerry DAC arrangement, so the stock
  `hifiberry-dac` overlay drives it. Output is 2.1 Vrms line level through 470 Ω / 2.2 nF.
- **TPA6132A2 headphone amp:** the PCM5102A's line driver is specified for loads of 1 kΩ and up, so
  it can't drive headphones directly. The TPA6132A2 is ground-referenced (no output caps), set to
  -6 dB so a full-scale DAC signal stays inside its 3.3 V swing, and always on.
- **MAX98357A:** mono (L+R)/2 at 9 dB on the same I2S lines. Pi pin 37 (GPIO26) turns it on through
  470 k (with its internal 100 k this puts 0.58 V on SD_MODE). Low or floating at boot = off. OTTO's
  MASTER-screen speaker toggle drives this pin, as on the hand-wired unit.

## Routing

- **Layers:** 4. In1 is a solid GND plane, In2 is a +5V plane, and F.Cu / B.Cu carry GND pours.
- **Parts:** all SMD parts are on the **bottom**, so JLC assembles one side. The switches, encoders,
  socket and headers are through-hole, to hand-solder.
- **How it was routed** (all scripted, see [Regenerating](#regenerating)):
  1. `gen/fanout.py` gives every GND / +5V SMD pad a short stub and a via to its plane, puts vias in
     IC exposed pads, joins QFN ground pins that have no room for a via to their exposed pad, and
     bridges neighbouring same-net pins (the charger's paired VBAT / SW / PMID / SNS pins).
  2. `gen/preroute.py` adds copper keep-outs along the board edge and the holes, then exports a
     Specctra DSN. Freerouting ignores KiCad's copper-to-edge rule without them.
  3. Freerouting 1.9.0 routes it (`routing/beepboop-main.ses`). The command line that works is
     `xvfb-run java -jar freerouting-1.9.0.jar -de b.dsn -do b.ses -mp 14 -mt 1`. Freerouting 2.x
     headless ignores its pass limit and never writes the session file.
  4. `gen/finish.py` imports the session and widens battery / charger / buck tracks to 0.6-1 mm
     wherever there is room. Then `gen/fixroute.py`, a small grid router, finishes whatever
     Freerouting left open. `gen/critical.py` pre-routes the RP2040's flash, USB and crystal nets
     before Freerouting runs.
- **Still open (Dec 25):** 1 connection, ENC1_B from RP2040 pin 17 (bottom pin row) to encoder 1,
  plus one 0.025 mm clearance error where the crystal's XOUT lead passes a +3V3 via. Each full
  automatic round now ends with exactly one RP2040 pin boxed in (a different one each round), so the
  last one is quickest to finish in KiCad's interactive router with shove mode.
- **Clean-up steps after Freerouting** (`gen/build.sh`): `fixroute.py --rip` (grid A*, lifts the
  nets in the way and re-routes them, tries several orders, 5 min budget per connection, last resort
  a short hop on In1), `tidy.py` (removes the stubs and dead ends DRC reports as dangling, only where
  that opens nothing), `widen.py`.
- **Placement changes made for routing:** the RP2040 block moved out from between the keys to
  the open area over the Pi, where the bottom-side parts are under 2 mm tall and the Pi sits
  about 19.5 mm below. Its passives are 0402. It has a +3V3 island in the In2 (+5V) layer.
  Its decoupling caps sit at the package corners or out on the island, never in front of a pin
  row (every cap there boxed in a GPIO). The crystal lines leave straight down before turning, so
  the encoder pins between them and the corner keep room for their vias.
- **Track widths:** 0.15 mm signals (needed for the 0.4 mm-pitch RP2040), 0.4 mm +5V / USB VBUS /
  speaker, and the battery path at 0.4 mm only where it enters the 0.5 mm-pitch charger pins, 0.6-1 mm
  elsewhere (`gen/widen.py`, run last).
- **Check by eye before ordering:** the buck loop (U4, input caps, L2, output caps) and the charger
  loop (U2, L1, PMID / SNS caps) were placed tight, but an autorouter doesn't optimise loop area.
  See REVIEW.md.

## Regenerating

Everything is generated from `gen/design.py` (parts, nets, placement in case coordinates). It runs in
the official KiCad 9 Docker image:

```sh
cd hardware/pcb
gen/build.sh build                                      # schematic + placed, unrouted board + ERC/DRC into ./build
SES=routing/beepboop-main.ses gen/build.sh build        # the same, routed from the saved session (see Routing)
```

After you edit the KiCad files by hand in the GUI, treat those files as the source and stop
regenerating them. The generator is just a fast way to produce a revision.

## Credits

The upstream OTTO "beta" hardware ([bitfieldaudio/otto-hardware](https://github.com/bitfieldaudio/otto-hardware))
had the same idea first: a Pi mounted face-down on a main board with an MCU for the keys. No files
from it are used here. All footprints and symbols come from the stock KiCad 9 libraries, plus the
three in `beepboop.kicad_sym`.
