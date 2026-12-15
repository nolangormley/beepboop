# OTTO key matrix: hand-wiring guide

30 MX switches, **5 rows x 6 columns**, one **1N4148** diode per switch, **ROW2COL** (diodes on the column side; changed Dec 6 because the column bands are easier to wire through the diodes).

![solder side](matrix_solder_side.png)
![top view](matrix_top_view.png)

Row-coloured versions, easier to follow at the bench. Each row is one colour, drawn as a path through its keys, and every key is labelled with its row and column:
![rows, solder side](matrix_rows_solder_side.png)
![rows, top view](matrix_rows_top_view.png)
(`python3 gen_rows.py gen_wiring.py .` regenerates them.)

- `matrix_solder_side.png` is the plate **from the back**, the way it looks while you solder. It is mirrored left/right compared with the top.
- `matrix_top_view.png` is the same plate from the keycap side.
- Each key shows its name and its row/column. Coloured lines are the column wires; dashed lines are the row wires.
- `matrix.csv` / `matrix.json` hold the same assignment for the Pico firmware. `gen_wiring.py` regenerates all four files if the layout changes.

## Key names
- **L1-L6**: the 2x3 block on the left. L1/L2 front row, L3/L4 middle, L5/L6 back. Left to right is as seen from the top.
- **C D E F G A B C' D' E'**: front row, "white" keys.
- **C# D# F# G# A# C#' D#'**: middle row, "black" keys.
- **F1-F7**: back function row.

## Matrix
| | **C0** GP12 | **C1** GP11 | **C2** GP10 | **C3** GP9 | **C4** GP8 | **C5** GP7 |
|---|---|---|---|---|---|---|
| **R0** GP2 | L1 | C | E | G | B | D' |
| **R1** GP3 | L2 | D | F | A | C' | E' |
| **R2** GP4 | L3 | C# | D# | F# | A# | C#' |
| **R3** GP5 | L4 | L6 | F2 | G# | F5 | D#' |
| **R4** GP6 | L5 | F1 | F3 | F4 | F6 | F7 |

**As built (2026-12-08):** the column wires run in the opposite order to the first plan: C0 (the L-key band) is on GP12 and C5 (the E'/D' band) is on GP7.
The firmware (`keyboard.json`) and these diagrams follow the board as built.
Each key in the diagrams is labelled with its row and column GP pins.

The columns are six left-to-right bands of 5 neighbouring keys, so every column wire is short. Each band has exactly two front-row keys, which become R0 and R1. The front row therefore has two row wires running side by side, and R3 steps between the middle and back rows. Follow the R/C label printed on each key in the diagram.

## Diodes (ROW2COL)
Current flows **row -> switch -> diode -> column**.
- One switch pin goes straight to the **row** wire.
- The other switch pin goes to the diode's **plain end (anode)**.
- The diode's **black-band end (cathode)** goes to the **column** wire.

In the firmware, the columns are outputs driven low one at a time, and the rows are inputs with pull-ups. That's QMK's `DIODE_DIRECTION ROW2COL`. The GPIO pins and the row/column assignment are unchanged.

## Steps
1. **Click all 30 switches into the plate** from the top, all facing the same way. Put the two pins towards the back edge, so the pin pattern looks the same on every key from behind.
2. **Diodes:** on every switch, solder one diode by its anode leg to the **same** pin. Point the band end towards that key's column wire.
3. **Columns (6 wires):** join the diode band ends of the 5 keys in each column band. Bare wire or the diode legs themselves are fine within a band, as long as they never touch another key's pins.
4. **Rows (5 wires):** use insulated wire (24-26 AWG). For each row, strip a short window at each of its 6 keys and solder it to that key's **free switch pin**. R0 and R1 both run along the front row: keep them as two separate wires and check every key's label. The row wires cross the column wires, so they must be insulated wherever they cross.
5. **Leads to the Pico:** bring all 11 wires (R0-R4, C0-C5) to one spot near the middle of the plate, under D#–F#. The Pico sits on the floor right below that, with its USB end facing right towards the Pi.
   - Leave about 15 cm of slack so the plate can lift out of the top for service.
   - Better still, put a 12-pin connector inline (2x6 dupont or JST-XH: 11 signals + 1 spare) so the plate unplugs completely.
6. **Test before closing up:** set a multimeter to diode mode. Put red on a row and black on a column, and press the key at that crossing: it should read about 0.6 V. With no key pressed, or with the leads reversed, it should read open.

## Pico pin plan
| Signal | GPIO | Pico pin |
|---|---|---|
| R0-R4 | GP2, GP3, GP4, GP5, GP6 | 4, 5, 6, 7, 9 |
| C0-C5 | GP12, GP11, GP10, GP9, GP8, GP7 | 16, 15, 14, 12, 11, 10 |
| Encoder 1 (leftmost, next to the screen) CLK / DT / SW | GP13 / GP14 / GP15 | 17 / 19 / 20 |
| Encoder 2 CLK / DT / SW | GP16 / GP17 / GP18 | 21 / 22 / 24 |
| Encoder 3 CLK / DT / SW | GP19 / GP20 / GP21 | 25 / 26 / 27 |
| Encoder 4 (rightmost) CLK / DT / SW | GP22 / GP26 / GP27 | 29 / 31 / 32 |
| KY-040 "+" (all 4) | 3V3(OUT) | **36** |
| KY-040 GND (all 4) | GND | 38 (or any GND: 3, 8, 13, 18, 23, 28, 33) |
| spare | GP0 / GP1 (UART debug), GP28 | 1 / 2, 34 |

- **Power the KY-040 boards from 3V3(OUT), never VBUS/5 V.** The boards pull CLK/DT up to "+", and Pico pins are **not 5 V tolerant**.
- Many KY-040 boards have no pull-up on SW, so enable the Pico's internal pull-ups on all encoder pins in the firmware.
- GP23/24/25/29 are used on the Pico board itself (GP25 is the LED), so they're left out.
- Wire the encoders after the plate is in. They're mounted in the shell's top, not on the plate, so give their leads to the Pico about 20 cm.

## Pico to Pi serial link (case v3.13)
The Pico no longer plugs into the Pi's USB. Four wires instead:

| Pico | Goes to |
|---|---|
| GP0 (pin 1, UART0 TX) | Pi header pin 10 (GPIO15, RXD) |
| GP1 (pin 2, UART0 RX) | Pi header pin 8 (GPIO14, TXD) |
| GND (pin 3) | Pi header pin 6, or any GND |
| VSYS (pin 39) | buck 5 V out |

TX goes to RX both ways. GP0 and GP1 aren't used by the matrix or encoders. Pins 8 and 10 aren't used by the DAC or the screen. Firmware: [`firmware/pico/qmk/beepboop/README.md`](../../firmware/pico/qmk/beepboop/README.md); Pi service: [`firmware/pi/README.md`](../../firmware/pi/README.md).
