// =====================================================================
// OTTO OP-1-style enclosure, v3 -- PARAMETERS
// Units: inches for the case (multiply by IN), millimetres for
// fasteners <= 4 mm and for component datasheet values.
// Lines tagged  // GUESS  are not verified against the real part:
// measure the part and correct the value before printing for real.
// =====================================================================
IN = 25.4;
$fn = 48;

// ---------- printer ----------
bed_x = 350; bed_y = 350; bed_z = 345;      // Sovol SV08 (mm)

// ---------- shell ----------
wall      = 0.10 * IN;     // side walls
panel_t   = 0.12 * IN;     // top panel
floor_t   = 0.10 * IN;     // bottom plate
corner_r  = 0.25 * IN;     // plan-view corner radius
case_h    = 1.50 * IN;     // overall height, floor bottom to panel top
grid      = 0.125 * IN;    // overall W and D are rounded up to this

// ---------- key layout (MX, 1u = 0.75") ----------
u            = 0.75 * IN;
front_margin = 0.50 * IN;  // case front edge to front of key zone
block_cols   = 2;          // left function block
block_rows   = 3;
block_gap    = 0.50 * IN;  // gap between left block and keyboard
white_keys   = 10;         // keyboard bottom row
black_after  = [0,1,3,4,5,7,8]; // white index each black key follows (C# D# F# G# A# C# D#)
fn_keys      = 7;          // function row above the black keys, spread over the keyboard width
matrix_rows  = 5;  matrix_cols = 6;         // Pico matrix: must equal key count

// MX switch / plate
mx_cut       = 14.0;       // plate hole (mm) -- VERIFIED on test strip 1 with Kailh MX, keep
mx_skin      = 1.5;        // plate thickness the clips need (mm)
mx_relief    = 15.5;       // underside pocket so the clips can latch (mm)
mx_below     = 8.3;        // switch body + pins below plate top (mm)
wire_space   = 3.0;        // hand-wired diodes/wire under pins (mm)

// ---------- screen ----------
screen_type  = "pitft22";      // "pitft22" (Adafruit PiTFT 2.2" HAT #2315) | "ili9341_28"
// Screen-local frame: origin = PCB front-left corner seen from above
// (front = towards the keys), x right, y towards the back wall.
scr_chamfer  = 1.5;            // 45deg chamfer on window edge (mm)
scr_band_margin = 0.08 * IN;   // min gap PCB <-> key zone and PCB <-> back wall

// Adafruit PiTFT 2.2" HAT (#2315), mounted header-edge towards the back wall.
// Values below are from Adafruit's own PCB file
// (github.com/adafruit/Adafruit-PiTFT-2.2-Inch-HAT-PCB, "rev B.brd"), whose
// board frame is exactly this screen-local frame (y=0 = button edge).
pitft_pcb    = [65.0, 56.5];
pitft_holes  = [[3.5, 3.5], [61.5, 3.5], [3.5, 52.5], [61.5, 52.5]];   // 2.8 mm drill
pitft_aa     = [45.12, 33.84];               // TM022HDH26 active area (landscape)
pitft_aa_c   = [33.274, 27.178];             // LCD part origin = AA centre
pitft_bezel  = -0.3;                         // negative = panel overlaps the active area (test strip showed frame)
pitft_win_off= [-0.4, -0.2];                 // window shift from the AA centre: x towards the FPC side is +, y towards the header is +
                                             // test strip 1: ~0.7 mm of white frame on the FPC (+x) edge, a little at the +x/+y corner
pitft_module = [[7.754, 7.128], [62.954, 47.228]];  // LCD module outline incl. FPC fold
pitft_glass_h= 4.09;           // PCB top to glass top, measured 2026-12-06
pitft_frame  = [0.66, 1.0, 1.0, 1.0]; // white frame width: left, right, front, back (measured)
pitft_buttons= false;          // expose the 4 tact buttons (GPIO 17/27/22/23) with printed plungers; needs 4 more wires
pitft_btn    = [[13.97, 3.429], [26.67, 3.429], [39.37, 3.429], [52.197, 3.429]];  // SW4..SW1
pitft_btn_h  = 2.5;            // EVQ-Q2 6 mm tact, PCB top to actuator top // verify
btn_cap_d    = 0.20 * IN;      // plunger cap through the panel
btn_cap_proud= 1.5;            // cap above panel top (mm)
btn_flange_d = 7.0;  btn_flange_t = 0.8;  btn_clear = 0.3;

// generic 2.8" ILI9341 SPI module (MSP2807-type), kept as an option
ili_pcb      = [86.0, 50.0];   // datasheet
ili_aa       = [57.6, 43.2];   // datasheet
ili_aa_off   = [0.0, 0.0];     // AA centre offset from PCB centre    // GUESS
ili_hole_in  = 3.0;            // GUESS
ili_glass_h  = 4.0;            // GUESS
ili_bezel    = 1.0;

PITFT = screen_type == "pitft22";
scr_pcb      = PITFT ? pitft_pcb : ili_pcb;
scr_aa       = PITFT ? pitft_aa : ili_aa;
scr_aa_c     = PITFT ? pitft_aa_c : ili_pcb / 2 + ili_aa_off;
scr_holes_l  = PITFT ? pitft_holes
             : [for (sx = [0, 1], sy = [0, 1]) [sx ? ili_pcb[0] - ili_hole_in : ili_hole_in,
                                                 sy ? ili_pcb[1] - ili_hole_in : ili_hole_in]];
scr_glass_h  = PITFT ? pitft_glass_h : ili_glass_h;
scr_bezel    = PITFT ? pitft_bezel : ili_bezel;
scr_win_off  = PITFT ? pitft_win_off : [0, 0];
scr_btns_l   = (PITFT && pitft_buttons) ? pitft_btn : [];

// ---------- encoders: EC11, M7 bushing ----------
enc_count    = 4;
enc_pitch    = 0.85 * IN;
enc_gap      = 0.30 * IN;      // screen PCB edge to first encoder keep-out
enc_hole     = 7.3;            // M7 bushing -- VERIFIED on test strip 1 (KY-040 EC11), keep
enc_body     = 12.0;           // body square
enc_skin     = 1.6;            // panel left at bushing (nut needs thread)
enc_keepout  = 0.35 * IN;      // radius kept clear around each encoder
enc_tab_slot = true;           // blind radial slot for the anti-rotation tab (invisible from the top)
enc_tab_r    = [5.5, 9.5];     // slot runs over this radius range, covers EC11 variants // GUESS
enc_tab_w    = 2.0;            // slot width
enc_tab_top  = 0.4;            // panel left above the slot (mm)
enc_tab_ang  = 90;             // slot direction, 90 = towards the back wall
enc_type     = "ky040";        // "ec11" bare, or "ky040" (EC11 on a 32 x 19 mm breakout)
ky040_pcb    = [19.0, 32.0, 1.6];   // board, long side runs towards the back wall
ky040_enc_off= 9.5;            // encoder centre from the board's front end // GUESS
enc_pin_drop = enc_type == "ky040" ? 1.6 + 2.5 : 3.5;   // below the body: PCB + pin stubs, or bent pins
knob_d       = 0.70 * IN;      // placeholder knob

// ---------- Raspberry Pi (swappable: 2B / 3B / 3B+ / 4 / 5) ----------
// All four share the 85 x 56 board and the 58 x 49 hole pattern. Every external
// port is a panel-mount extension, so the Pi's own ports never have to line up
// with the walls. Set pi_model to check clearances for the board you fit.
pi_model     = "2b";           // "2b" | "3b" | "4" | "5"
// v3.13 Pi I/O: "shield" = Pi turned so its USB/Ethernet end faces the right wall, with a
// swappable screw-on I/O plate per Pi model (like a PC case). "ext" = old v3.3-v3.12 layout
// (USB/Ethernet end inward, RJ45 + USB-A panel extensions on the right wall).
pi_io          = "shield";
shield_model   = pi_model == "4" ? "pi4" : pi_model == "5" ? "pi5" : "pi23";   // which I/O plate to print
shield_t       = 1.6;           // plate thickness = rebate depth in the wall
shield_port_in = 0.7;           // Pi port faces sit this far inside the case's outer face
shield_back_gap= 5.5;           // Pi PCB back edge to the back wall's inner face (keeps the plate off the rounded corner)
shield_margin  = 1.8;           // plate beyond the wall notch, front and back
shield_top     = 17.0;          // notch height above the Pi PCB top (tallest port is the 16 mm USB stack)
shield_lip_top = 7.0;           // plate above the notch (carries the 2 screws)
// port openings per plate: [Pi-local y centre, width, height above the Pi PCB top]
shield_ports = [
    ["pi23", [[10.25, 16.0, 13.5], [29.0, 15.0, 16.0], [47.0, 15.0, 16.0]]],   // 2B / 3B / 3B+: Ethernet, 2x USB stacks
    ["pi4",  [[9.0, 15.0, 16.0], [27.0, 15.0, 16.0], [45.75, 16.0, 13.5]]],    // Pi 4: USB, USB, Ethernet
    ["pi5",  [[10.2, 16.0, 13.5], [29.1, 15.0, 16.0], [47.0, 15.0, 16.0]]]     // Pi 5: Ethernet back on the Pi 3 side // GUESS
];
shield_label = [["pi23", "2B-3"], ["pi4", "4"], ["pi5", "5"]];
pi5_heatsink_h = 6.0;           // shield layout: Pi 5 runs a low stick-on heatsink, not the Active Cooler // GUESS
pi5_cooler_h = 9.0;            // official Active Cooler above the PCB  // GUESS
hat_standoff_tall = 17.0;      // Pi 5 + cooler: 17 mm standoffs + 40-pin booster header
pi_wall_ports = false;         // true = old v1-v3 holes for the 2B's own power/HDMI in the back wall
hdmi_back    = "none";         // "none" | "pi23" (full HDMI) | "pi45" (2x micro HDMI) | "all" (one slot fits both)
m25_insert_hole = 3.6;  m25_insert_depth = 4.0;   // Pi stack uses standard M2.5 HAT standoffs
pi_pcb       = [85.0, 56.0, 1.4];
pi_holes     = [[3.5,3.5],[61.5,3.5],[3.5,52.5],[61.5,52.5]];
pi_standoff  = 0.15 * IN;      // floor top to Pi PCB bottom
pi_port_gap  = 0.5;            // PCB edge to wall inner face (mm)
// Pi-local: x along 85 mm (0 = SD end), y=0 is the power/HDMI edge
pi_usb_y     = [29.0, 47.0];  pi_usb_wh = [15.0, 16.0];   // stacked USB-A
pi_eth_y     = 10.25;         pi_eth_wh = [16.0, 13.5];
pi_pwr_x     = 10.6;          pi_pwr_wh = [8.0, 3.0];     // micro-USB
pi_hdmi_x    = 32.0;          pi_hdmi_wh = [15.0, 6.0];
pi_port_overhang = 2.0;       // USB/Ethernet past PCB edge // GUESS

// ---------- JustBoom DAC HAT ----------
hat_pcb      = [65.0, 56.5, 1.6];
hat_standoff = pi_model == "5" && pi_io != "shield" ? hat_standoff_tall : 12.76 - 1.6;   // measured on the 2B: Pi PCB top to DAC PCB top = 12.76
// Audio out: "rca" keeps the DAC's own RCA pair + 3.5 mm jack (back wall holes);
// "panel" = both desoldered, a 1/4" TRS line out and a switched 3.5 mm headphone
// jack panel-mounted on the back wall, wired to the DAC pads.
audio_out    = "panel";
hat_rca_h    = 12.88;         // measured: DAC PCB to top of RCA
hat_low_h    = 4.0;           // tallest DAC part with RCAs + 3.5 mm jack removed // GUESS
hat_parts_h  = audio_out == "rca" ? hat_rca_h : hat_low_h;
// panel jacks on the back wall: [hole dia, body clearance dia, body depth] (mm)
quarter_jacks = false;   // v3.17: the 1/4" IN and OUT jacks are dropped (true brings them back)
trs_jack     = [0.375 * IN, 19.0, 32.0];   // 1/4" TRS, open-frame (Switchcraft 12B / Neutrik NMJ type) // GUESS
hp_jack      = [6.2, 13.0, 18.0];          // 3.5 mm: PJ-324M (5-pin switched stereo, M6 x ~3 mm nose + nut); [hole, body clearance, depth]
hp_recess    = [10.0, 10.0];   // v3.17: pocket in the back wall's inside face round each 3.5 mm hole, [x, z]: clears the PJ-324M body // GUESS (body ~8 mm)
hp_wall_left = 1.2;            // wall left in the pocket, so the ~3 mm M6 nose still takes the nut
jack_z       = 0.55 * IN;     // centre height from the bottom
// Back wall audio, 4 jacks (v3.10): 3.5 mm IN + 3.5 mm headphones, 1/4" IN + 1/4" line OUT.
// Jacks under the speaker or the PiTFT's GPIO header sit low (low_jack_z) so their bodies clear them;
// the 1/4" pair sits right of the screen, either side of a slimmer back case boss.
in35_x       = 24.0;    // 3.5 mm line in, behind the speaker
out35_x      = 72.0;    // 3.5 mm headphones (switched), under the screen
in14_x       = 108.0;   // 1/4" line in, just right of the PiTFT header
out14_x      = 135.0;   // 1/4" line out
low_jack_z   = 12.0;
back_boss_x  = 121.5;  back_boss_d = quarter_jacks ? 7.0 : 8.0;   // between the 1/4" jacks (M3 insert, 1.5 mm wall)
jack_label_h = 4.0;                          // labels engraved above each jack, 0.5 mm deep
// RJ45 + USB-A extension sockets moved to the right wall, in front of the Pi (y centres)
rj45_y       = 20.0;
usbx_y       = 47.0;
pitft_hdr    = [7.0, 58.0, 8.5];             // GPIO header under the PiTFT: x from, x to (PCB-local), height // from placeholder
// ADC bay on the floor: snug cradle for a PCM1808-type I2S ADC breakout or a small USB audio dongle board
adc_pcb       = [30.0, 20.0, 1.6];          // GUESS (common PCM1808 breakouts are ~30 x 20)
adc_parts_h  = 6.0;                        // GUESS
plug_flange  = [10.0, 1.2];                // printed blanking plug for the unused input hole
// Jacks assumed on HAT y=0 edge (same edge as Pi HDMI)      // GUESS
hat_rca_x    = [31.0, 46.0];  hat_rca_z = 6.5;  hat_rca_d = 11.0;  // GUESS
hat_jack_x   = 14.0;          hat_jack_z = 3.0; hat_jack_d = 7.0;  // GUESS

// ---------- Raspberry Pi Pico ----------
pico_pcb     = [51.0, 21.0, 1.0];
pico_holes   = [[2.0,4.8],[2.0,16.2],[49.0,4.8],[49.0,16.2]];
pico_standoff= 3.0;
pico_parts_h = 3.0;           // micro-USB height
pico_cable_room = 1.0 * IN;   // Pico USB end to bay wall

// ---------- right-side port bay ----------
bay_depth    = 0.60 * IN;     // recess so plugs (incl. Pico's internal cable) sit inside the outline
bay_front_extra = 0.80 * IN;  // bay extends in front of the Pi for the Pico cable notch
cable_notch  = [10, 8];       // U-notch from floor in bay wall (mm)

// ---------- removable switch plate (top-loading, flush with the panel) ----------
plate_t       = panel_t;      // = panel thickness, so the plate sits flush
plate_margin  = 0.20 * IN;    // plate edge beyond the key zone: front, left, right
plate_margin_back = 1.5;      // back edge only (mm): screen PCB sits just behind
plate_clear   = 0.25;         // gap plate <-> panel opening, per side (mm)
plate_pad_h   = 3.5;          // back screw pads (limited by the screen PCB under them) (mm)
plate_pad_h_wall = 5.0;       // front/left/right pads: taller, run out to the wall and fuse into it (v3.13)
plate_gusset  = 5.0;          // 45-degree gusset under each wall pad, down the wall (mm)
plate_pad_w   = 8.0;          // front/left/right pads (mm): was 6 (1.4 mm walls round the insert), 8 gives 2.4 mm
plate_pad_w_back = 6.0;       // back pads stay 6 (PiTFT tact switches beside them)
plate_pad_overlap = 2.0;      // pad length fused to panel underside (mm), back pads use 1.5
m2_csk_d      = 4.0;          // M2 countersunk head
m2_insert_len = 3.0;          // short M2 insert, goes through the pad

// ---------- speaker (sealed box, 3 W 8 ohm, JST-PH), top-left under a grille ----------
spk_body      = [30.5, 27.6, 15.15];  // DWEII 3 W 8 ohm cavity speaker, calipered Dec 9: x = 30.5 along the case, y = 27.6 (the ears stick out this way), z depth
spk_ear_pitch = 37.0;                 // measured: ear holes 37 mm apart; ears at the middle of each 30.5 mm side, sticking out along the 27.6 mm axis (v3.18 fix)
spk_ear       = [7.5, 8.0, 2.0];      // ears: [stick-out past the body end, width, thickness] // GUESS (only the hole pitch and height matter for the fit)
spk_ear_off   = 0;                    // ears are centred (not diagonal)
spk_tab_z     = 6.1;                  // measured: ears sit 6.1 mm back from the speaker face = boss length under the panel
spk_driver_d  = 22.0;                 // round driver on the face; the grille covers this circle // GUESS
spk_gap       = 1.5;          // speaker cradle to screen PCB (set so the screen stays exactly where v3.13/v3.14 had it)
spk_cradle_h  = 8.0;  spk_cradle_t = 1.6;  spk_clear = 0.3;
grille_hole   = 2.0;  grille_pitch = 3.2;  grille_inset = 2.5;

// ---------- PAM8302 amp (Adafruit #2130), floor, under the speaker ----------
amp_pcb       = [20.3, 17.8, 1.6];    // GUESS (verify)
amp_post_h    = 4.0;

// ---------- battery + power ----------
// Holder: the 2x18650 cradle salvaged from a headlamp (measured Dec 6), rewired to 2S.
batt_holder   = [78.1, 40.0, 20.0];   // length x width x height (measured)
// 4 corner screw holes, [x from the negative (spring) end, y across]. Measured: 13.35 mm from
// the negative end, rows 32 mm apart; the far holes are 50 mm on and 40 mm on.
batt_holes    = [[13.35, 4.0], [13.35, 36.0], [13.35 + 50.0, 4.0], [13.35 + 40.0, 36.0]];  // rows swapped after coupon test (Dec 6): 50 mm row at the front
batt_screw_clear = 2.4;               // M2 (or #2 self-tapper) up from below; nut in the cradle's counterbore // GUESS
// battery retention (v3.12): two zip ties run lengthwise over each cell, down the cradle ends,
// through floor slots and along a shallow groove under the floor. Head sits on the right end face.
tie_slot     = [2.2, 4.6];             // floor slot [x, y] for ties up to 3.6 mm wide x 1.3 mm
tie_t        = 1.3;                    // tie thickness over the cells // GUESS (medium 3.6 mm tie)
tie_y        = [11.25, 30.75];           // tie centrelines from the cradle front edge, over each cell crest // GUESS (cell centres in the cradle)
tie_gap      = 2.4;                    // slot inner edge to the cradle end
tie_groove_d = 1.0;                    // groove depth in the floor underside
batt_rim_h    = 2.0;
// 2S pack (Dec 6): 2x Samsung INR18650-35E in series, 2S protection board,
// 2S USB-C charger (IP2326), 5 V buck (TPS565201 board).
// The boards sit in snug corner-post cradles (no screw holes needed); a dab of hot glue holds them.
chg_pcb       = [31.09, 18.14, 1.2];  // 2S USB-C charger, measured Dec 9 (thickness 1.2 GUESS); USB-C centred on the 18.14 mm end
chg_usbc_out  = 1.39;                 // measured: USB-C shell past the board's front edge
chg_holes     = [[5.6, (18.14 - 13.5) / 2], [5.6, (18.14 + 13.5) / 2]];   // measured: 5.6 mm from the USB-C end, 13.5 mm apart, centred
chg_x_gap     = 0.3;                  // board's USB-C end to the left wall's inner face
chg_parts_h   = 5.0;                  // USB-C receptacle is the tallest part          // GUESS
chg_standoff  = 3.0;                  // cradle post height under the PCB
buck_pcb      = [19.45, 15.6, 1.6];   // TPS565201 5 V buck board, measured Dec 9 (thickness GUESS): no mounting holes; GND/VOUT pads on one 15.6 mm edge, GND/VIN on the other
buck_parts_h  = 5.0;                  // inductor is the tallest part // GUESS
buck_gap      = 6.0;                  // charger B+/B- end to buck: wire room for both boards' pads
buck_rail     = [12.0, 1.6, 0.6];     // buck pocket rails on the pad-free edges: [length, thickness, lip over the board edge]
bms_pcb       = [40.88, 8.0, 1.2];    // 2S protection strip (B+ BM B- P+ P-), measured Dec 10: 40.88 x 8, no mounting holes (thickness GUESS)
bms_parts_h   = 2.5;                                                                     // GUESS
mod_gap       = 4.0;                  // gap between module cradles (wire room)
chg_usbc_cut  = [12.5, 7.0];          // room for a plug overmold
// power switch: 12 mm metal latching pushbutton with LED ring (3-6 V), thread measured 11.8 mm
pwr_switch_hole = 12.2;               // round hole for the 11.8 mm thread
pwr_switch_cut= [14.0, 14.0];         // body/terminal clearance behind the wall, y x z (square bound) // GUESS
pwr_switch_depth = 26.0;              // body + terminals behind the wall                              // GUESS

// ---------- fasteners (metric, <= 4 mm) ----------
m2_insert_hole = 3.2;  m2_insert_depth = 4.0;  m2_clear = 2.4;
m3_insert_hole = 4.0;  m3_insert_depth = 6.0;  m3_clear = 3.4;
m3_csk_d     = 6.5;           // countersink head
case_boss_d  = 8.0;
small_boss_d = 5.5;

// ---------- screen-to-Pi wire route (zip-tie anchors on the panel underside) ----------
tie_anchor   = [5.0, 7.0, 4.0];   // w x l x h block (mm)
tie_tunnel   = [3.2, 1.8];        // for 2.5 mm zip ties
route_back_y = 0.30 * IN;         // route runs this far in from the back wall's inner face

// ---------- top-panel lettering (14-segment style, engraved; paint-fill for colour) ----------
logo_main    = "BEEPBOOP";    // project name, centred over the encoders
logo_unit    = "DMTR-1";      // this unit's personalisation, above the screen window
logo_depth   = 0.6;           // engraving depth (mm)
logo_main_hw = [8.0, 5.0];    // character height, width (mm)
logo_main_t  = 1.2;  logo_main_pitch = 1.8;
logo_unit_hw = [5.5, 3.4];
logo_unit_t  = 0.9;  logo_unit_pitch = 1.1;
logo_gap     = 0.35;          // gap between segments (mm), gives the segmented look

// ---------- feet / vents ----------
foot_d       = 0.50 * IN;  foot_recess = 0.6;   // stick-on bumpers
vent_slot    = [0.08 * IN, 1.2 * IN];  vent_pitch = 0.18 * IN;
