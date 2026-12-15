// =====================================================================
// OTTO OP-1-style enclosure, v3 (removable switch plate, speaker, battery)
//   openscad -D 'part="shell"'  case.scad -o shell.stl
//   openscad -D 'part="floor"'  case.scad -o floor.stl
//   part = assembly | exploded | shell | shell_print | plate | plate_print | floor | plungers | internals
// Frame: X left->right, Y front->back, Z up; origin = front-left-bottom.
// =====================================================================
include <params.scad>
use <components.scad>
use <segfont.scad>

part = "assembly";
show_parts = true;      // placeholder Pi/HAT/screen/etc. in assembly views

function ceil_to(v, g) = ceil(v / g - 1e-6) * g;

// ---------------- key layout ----------------
kz_w   = (block_cols + white_keys) * u + block_gap;
kz_d   = block_rows * u;
piano_x0_rel = block_cols * u + block_gap;

// ---------------- overall size ----------------
// width: key zone + side margins (top band is checked by asserts)
W = ceil_to(kz_w + 2 * 0.5 * IN, grid);
kz_x0 = (W - kz_w) / 2;
kz_y0 = front_margin;
kz_y1 = kz_y0 + kz_d;
piano_x0 = kz_x0 + piano_x0_rel;

// switch underside extent of the back key row
fn_row_back = kz_y0 + 2.5 * u + mx_relief / 2;

// Pi sits back-right, rotated 180deg from the usual top view:
// power/HDMI/jack edge faces the back wall, SD end faces the right wall,
// USB/Ethernet end faces into the case (Pico plugs in there).
pi_sd_protrude = 2.5;                      // GUESS
D = ceil_to(max(fn_row_back + 1.5 + pi_pcb[1] + pi_port_gap + wall,
                kz_y1 + 2 * scr_band_margin + scr_pcb[1] + wall), grid);
// v3.13 pi_io == "shield": turned 180deg from that: USB/Ethernet end against the right wall
// (through a notch covered by a swappable I/O plate), power/HDMI edge facing forward,
// SD end facing left, GPIO header along the back.
pi_shield = pi_io == "shield";
pi_back = pi_shield ? D - wall - shield_back_gap : D - wall - pi_port_gap;
pi_front = pi_back - pi_pcb[1];
pi_xR = pi_shield ? W - shield_port_in - pi_port_overhang       // USB/Ethernet end (PCB edge)
                  : W - wall - pi_sd_protrude + 1.0;            // SD end
pi_xL = pi_xR - pi_pcb[0];
function pi_g(p) = pi_shield ? [pi_xL + p[0], pi_front + p[1]]  // Pi-local -> global XY
                             : [pi_xR - p[0], pi_back - p[1]];
hat_x0 = pi_shield ? pi_xL : pi_xR - hat_pcb[0];   // HAT covers Pi-local x 0..65 (SD end)
hat_x1 = hat_x0 + hat_pcb[0];
pi_inner_end = pi_shield ? pi_xL - pi_sd_protrude : pi_xL - pi_port_overhang;   // end facing into the case
module pi_place(z) { if (pi_shield) translate([pi_xL, pi_front, z]) children(); else translate([pi_xR, pi_back, z]) rotate([0, 0, 180]) children(); }
// I/O plate: notch in the right wall (open at the bottom so the Pi's ports clear it when the
// floor goes on), plate sits flush in a rebate round it, 2 M2 screws into inserts at the top
notch_y0 = pi_front + 1.0;  notch_y1 = pi_front + 55.5;
sh_y0 = notch_y0 - shield_margin;  sh_y1 = notch_y1 + shield_margin;
function notch_top() = pi_z1 + shield_top;
function sh_z1() = notch_top() + shield_lip_top;
function sh_screws() = [[sh_y0 + 4, notch_top() + shield_lip_top / 2], [sh_y1 - 4, notch_top() + shield_lip_top / 2]];
function sh_ports(m) = [for (e = shield_ports) if (e[0] == m) e[1]][0];
function sh_label(m) = [for (e = shield_label) if (e[0] == m) e[1]][0];

// heights
floor_top   = floor_t;
pi_z0       = floor_top + pi_standoff;     // Pi PCB bottom
pi_z1       = pi_z0 + pi_pcb[2];           // Pi PCB top
hat_z0      = pi_z1 + hat_standoff;
hat_z1      = hat_z0 + hat_pcb[2];
panel_under = case_h - panel_t;

// speaker top-left, screen right of it
spk_c  = [wall + 1.0 + spk_cradle_t + spk_clear + spk_body[0] / 2, (kz_y1 + D - wall) / 2];
spk_ear_y = spk_ear_pitch / 2;   // ear hole from the body centre
spk_tabs = [for (s = [-1, 1]) [spk_c[0] + s * spk_ear_off, spk_c[1] + s * spk_ear_y]];
spk_cr_half = [spk_body[0] / 2 + spk_clear + spk_cradle_t, spk_body[1] / 2 + spk_clear + spk_cradle_t];

// screen
scr_x0 = spk_c[0] + spk_cr_half[0] + spk_gap;
scr_x1 = scr_x0 + scr_pcb[0];
scr_y0 = kz_y1 + (D - wall - kz_y1 - scr_pcb[1]) / 2;
scr_win_c = [scr_x0 + scr_aa_c[0] + scr_win_off[0], scr_y0 + scr_aa_c[1] + scr_win_off[1]];
scr_z1 = panel_under - scr_glass_h;        // screen PCB top
scr_holes = [for (h = scr_holes_l) [scr_x0 + h[0], scr_y0 + h[1]]];
scr_btns  = [for (b = scr_btns_l) [scr_x0 + b[0], scr_y0 + b[1]]];
btn_gap   = scr_glass_h - pitft_btn_h;     // button top to panel underside
btn_len   = btn_gap + panel_t + btn_cap_proud;
btn_pocket= btn_flange_t + btn_clear;      // flange recess in panel underside

// back wall, left to right: RJ45 ext, USB-A ext, 1/4" TRS, case boss, 3.5 mm (x centres)
bw_x0   = spk_c[0] + spk_cr_half[0] + 5;      // clear of speaker + amp
bboss_x = back_boss_x;
function boss_d(b) = b[0] == bboss_x && b[1] > D / 2 ? back_boss_d : case_boss_d;

// encoders, in a row right of the screen, on the window centre line
enc_x0 = scr_x1 + enc_gap + enc_keepout;
enc_pos = [for (i = [0 : enc_count - 1]) [enc_x0 + i * enc_pitch, scr_win_c[1]]];
enc_bottom_z = case_h - enc_skin - 6.5 - enc_pin_drop;   // body 6.5 + pins / KY-040 board

// Pico, on the floor in front of the Pi, USB end towards the Pi
pico_x1 = pi_inner_end - pico_cable_room;
pico_x0 = pico_x1 - pico_pcb[0];
pico_y0 = pi_shield ? max(pi_front - 3 - pico_pcb[1], wall + 1.0 + batt_holder[1] + 1.5) : pi_front - 8 - pico_pcb[1];

// key centres
block_keys = [for (c = [0 : block_cols - 1], r = [0 : block_rows - 1])
    [kz_x0 + (c + 0.5) * u, kz_y0 + (r + 0.5) * u]];
white_pos = [for (i = [0 : white_keys - 1]) [piano_x0 + (i + 0.5) * u, kz_y0 + 0.5 * u]];
black_pos = [for (i = black_after) [piano_x0 + (i + 1) * u, kz_y0 + 1.5 * u]];
fn_pitch  = white_keys * u / fn_keys;
fn_pos    = [for (j = [0 : fn_keys - 1]) [piano_x0 + (j + 0.5) * fn_pitch, kz_y0 + 2.5 * u]];
keys = concat(block_keys, white_pos, black_pos, fn_pos);

// case screw bosses (shell inserts, floor countersinks)
bi = wall + case_boss_d / 2 - 0.5;
bosses = [
    [bi, bi], [W / 2, bi], [W - bi, bi],              // front
    [bi, 1.4 * IN],                                    // left (charger behind it, power switch in front)
    [bi, D - bi], [bboss_x, D - bi],                   // back (left of Pi)
    [W - bi, pi_front - case_boss_d / 2 - 1.5]          // right, in front of Pi
];

// screen -> Pi wire route: along the back wall, then forward over the Pi's
// USB/Ethernet end (no HAT there), then onto the DAC's GPIO breakout.
route_x  = pi_shield ? hat_x0 - 6 : pi_xL + 12;   // shield: the DAC header is at the back, so the route just ends there
route_y  = D - wall - route_back_y;
anchors  = [   // [x, y, rot]  rot 0 = wires run along X, 90 = along Y
    [scr_x1 + 8, route_y, 0], [(scr_x1 + route_x) / 2 + 18, route_y, 0],
    if (!pi_shield) [route_x, route_y - 3, 90], if (!pi_shield) [route_x, pi_front + 8, 90]
];
// vents over the Pi/HAT
vent_x0 = max(enc_pos[enc_count - 1][0] + enc_keepout + 0.1 * IN, route_x + tie_anchor[0] / 2 + 3);
vent_x1 = W - wall - 0.25 * IN;
vent_y0 = pi_front + 0.2 * IN;
vent_y1 = pi_back - 0.1 * IN;

// ---- removable switch plate ----
plate_x0 = kz_x0 - plate_margin;  plate_x1 = kz_x0 + kz_w + plate_margin;
plate_y0 = kz_y0 - plate_margin;  plate_y1 = kz_y1 + plate_margin_back;
pad_in   = 3.0;                                   // screw centre inside the plate edge
fn_gaps  = [for (j = [0 : fn_keys - 2]) piano_x0 + (j + 1) * fn_pitch];
// [x, y, side]  side: 0 front, 1 back, 2 left, 3 right
plate_screws = [
    [kz_x0 + 0.12 * kz_w, plate_y0 + pad_in, 0], [kz_x0 + 0.37 * kz_w, plate_y0 + pad_in, 0],
    [kz_x0 + 0.63 * kz_w, plate_y0 + pad_in, 0], [kz_x0 + 0.88 * kz_w, plate_y0 + pad_in, 0],
    [plate_x0 + pad_in, kz_y0 + 1.5 * u, 2], [plate_x1 - pad_in, kz_y0 + 1.5 * u, 3],
    [scr_x0 + (pitft_btn[0][0] + pitft_btn[1][0]) / 2, kz_y1 - 1.0, 1],   // between PiTFT tact switches
    [fn_gaps[1], kz_y1 - 1.0, 1], [fn_gaps[4], kz_y1 - 1.0, 1]
];
pad_ov   = [plate_pad_overlap, 1.5, plate_pad_overlap, plate_pad_overlap];

// ---- battery / charger / amp / power switch ----
batt_x0 = kz_x0 + 0.85 * IN;  batt_y0 = wall + 1.0;
chg_usbc_y = batt_y0 + batt_holder[1] + 2.0 + 9.0;   // USB-C centre on the left wall: fixed where v3.15's shell cut it
chg_x0  = wall + chg_x_gap;  chg_y0 = chg_usbc_y - chg_pcb[1] / 2;   // USB-C end against the left wall, port pokes into the wall cut-out
buck_x0 = chg_x0 + chg_pcb[0] + buck_gap;  buck_y0 = chg_y0;
adc_x0  = buck_x0 + buck_pcb[0] + mod_gap + 2;   // floor bay right of the buck, left of the Pico
adc_y0  = chg_y0;
bms_rot = bms_pcb;                          // strip runs left-right, behind the charger and buck
bms_x0  = chg_x0;                            // (moved from beside the holder to make room for the 12 mm pushbutton body)
bms_y0  = max(chg_y0 + chg_pcb[1], buck_y0 + buck_pcb[1]) + mod_gap;
// [x0, y0, pcb, parts_h, name]  all sit on cradle posts chg_standoff above the floor
power_mods = [[chg_x0, chg_y0, chg_pcb, chg_parts_h, "charger"],
              [buck_x0, buck_y0, buck_pcb, buck_parts_h, "buck"],
              [bms_x0, bms_y0, bms_rot, bms_parts_h, "protection board"],
              [adc_x0, adc_y0, adc_pcb, adc_parts_h, "ADC bay"]];
chg_usbc_z = floor_top + chg_standoff + chg_pcb[2] + 1.6;
amp_x0  = spk_c[0] - amp_pcb[0] / 2;  amp_y0 = spk_c[1] - amp_pcb[1] / 2;
pwr_sw  = [0.82 * IN, floor_top + 0.50 * IN];     // [y, z] centre on the left wall
switch_bottom_z = case_h - mx_below - wire_space;

// ---- lettering ----
win_top_y  = scr_win_c[1] + (scr_aa[1] + 2 * scr_bezel) / 2 + scr_chamfer;   // window edge on the top face
win_left_x = scr_win_c[0] - (scr_aa[0] + 2 * scr_bezel) / 2 - scr_chamfer;
logo_baseline = win_top_y + 2.0;   // shared baseline: both names sit on one line
logo_unit_pos = [win_left_x, logo_baseline];
logo_main_w   = seg_width(logo_main, logo_main_hw[1], logo_main_pitch);
logo_main_pos = [(enc_pos[0][0] + enc_pos[enc_count - 1][0]) / 2 - logo_main_w / 2, logo_baseline];

// back-wall port list: [x, z, w, h, shape] (shape 0 = rect, 1 = round)
back_ports = [
    if (pi_wall_ports) [pi_g([pi_pwr_x, 0])[0],  pi_z1 + 1.5, 12.0, 8.0, 0],   // 2B micro-USB power
    if (pi_wall_ports || hdmi_back == "pi23") [pi_g([32.0, 0])[0], pi_z1 + 3.0, 21.0, 11.0, 0],  // full HDMI (Pi 2/3)
    if (hdmi_back == "pi45") [pi_g([26.0, 0])[0], pi_z1 + 2.0, 11.0, 8.0, 0],   // micro HDMI 0 (Pi 4/5)
    if (hdmi_back == "pi45") [pi_g([39.5, 0])[0], pi_z1 + 2.0, 11.0, 8.0, 0],   // micro HDMI 1
    if (hdmi_back == "all") [pi_g([32.75, 0])[0], pi_z1 + 3.0, 24.5, 11.0, 0], // one slot that fits either
    if (audio_out == "rca") [pi_g([hat_jack_x, 0])[0], hat_z1 + hat_jack_z, hat_jack_d, hat_jack_d, 1],
    if (audio_out == "rca") [pi_g([hat_rca_x[0], 0])[0], hat_z1 + hat_rca_z, hat_rca_d, hat_rca_d, 1],
    if (audio_out == "rca") [pi_g([hat_rca_x[1], 0])[0], hat_z1 + hat_rca_z, hat_rca_d, hat_rca_d, 1]
];
// panel audio jacks on the back wall: [x, [hole, body dia, body depth], z, label]
// inputs are always there (future-ready); outputs only when the DAC's own jacks are removed
panel_jacks = concat(
    [[in35_x, hp_jack, low_jack_z, "IN"]], quarter_jacks ? [[in14_x, trs_jack, jack_z, "IN"]] : [],
    audio_out == "panel" ? concat([[out35_x, hp_jack, low_jack_z, "HP"]], quarter_jacks ? [[out14_x, trs_jack, jack_z, "OUT"]] : []) : []);
hdr_x0 = scr_x0 + pitft_hdr[0];  hdr_x1 = scr_x0 + pitft_hdr[1];
hdr_z0 = scr_z1 - 1.6 - pitft_hdr[2];       // underside of the PiTFT's GPIO header
// panel-mount extension sockets on the right wall, in front of the Pi (GUESS sizes:
// measure the extension cables you buy). [y, z, cut w, cut h, screw pitch]
pm_ports = pi_shield ? [] : [
    [rj45_y, 0.62 * IN, 18.0, 15.0, 0],         // RJ45 keystone-style, snap-in  GUESS
    [usbx_y, 0.62 * IN, 15.0, 8.0, 30.0]        // USB-A panel mount, 2x M3 @ 30 mm  GUESS
];

// ===================== ASSERTS =====================
assert(len(keys) == matrix_rows * matrix_cols,
       str("key count ", len(keys), " != matrix ", matrix_rows * matrix_cols));
assert(block_rows == 3, "layout assumes 3 key rows (white / black / function)");
assert(max(W, D) <= min(bed_x, bed_y) - 10, str("does not fit SV08 bed: ", W, " x ", D));
assert(case_h <= bed_z);
assert(panel_t >= mx_skin && panel_t >= enc_skin, "panel thinner than switch/encoder skin");
assert(hat_z1 + hat_parts_h + 0.5 <= panel_under,
       str("Pi+HAT stack too tall: needs ", hat_z1 + hat_parts_h + 0.5, " mm under panel, have ", panel_under));
assert(pi_front >= fn_row_back + 1.0, "Pi sits under the back key row");
assert(scr_y0 >= kz_y1 + 2 && scr_y0 + scr_pcb[1] <= D - wall - 1, "screen does not fit top band");
if (!pi_shield) {
    assert(enc_pos[enc_count - 1][0] + enc_body / 2 + 1 <= hat_x0, "last encoder sits over the HAT");
    assert(enc_bottom_z - (pi_z1 + pi_usb_wh[1] + 1.0) >= 1.0,
           str("encoder pins too close to Pi USB plugs: ", enc_bottom_z - (pi_z1 + pi_usb_wh[1] + 1.0), " mm"));
} else {
    // encoders (and their KY-040 boards) that sit over the HAT need it to pass underneath
    for (e = enc_pos) if (e[0] + ky040_pcb[0] / 2 > hat_x0)
        assert(hat_z1 + hat_parts_h + 1 <= enc_bottom_z, str("HAT hits the encoder at x=", e[0], ": ", enc_bottom_z - hat_z1 - hat_parts_h, " mm"));
    for (e = enc_pos) assert(e[0] + ky040_pcb[0] / 2 + 1 < pi_xL + 64 || enc_bottom_z >= pi_z1 + pi_usb_wh[1] + 1, "encoder over the Pi's USB stack");
    assert(hdmi_back == "none" && !pi_wall_ports && audio_out == "panel", "shield layout: the Pi's power/HDMI edge faces into the case, and the DAC's RCAs must be off");
    assert(pi_front >= fn_row_back + 0.2, "shield: Pi sits under the back key row");
    assert(sh_y1 + 0.2 <= D - corner_r, "I/O plate runs into the rounded back corner");
    assert(sh_z1() + 0.2 <= panel_under, "I/O plate taller than the wall");
    for (b = bosses) if (b[0] > W / 2) assert(b[1] + boss_d(b) / 2 < sh_y0 - 0.5 || b[1] - boss_d(b) / 2 > sh_y1 + 0.5, "case boss in the I/O plate");
    for (p = [for (e = shield_ports) each e[1]]) {
        assert(p[0] - p[1] / 2 - 0.5 >= notch_y0 - pi_front && p[0] + p[1] / 2 + 0.5 <= notch_y1 - pi_front, "port outside the wall notch");
        assert(p[2] + 0.5 <= shield_top, "port taller than the notch");
    }
    assert(pi_z1 + pi_usb_wh[1] + 0.5 <= notch_top() + shield_lip_top / 2 - 4, "I/O plate screw pads sit on the USB stack");
}
assert(pico_x0 >= kz_x0, "Pico not under key zone");
assert(floor_top + pico_standoff + pico_pcb[2] + pico_parts_h
       <= panel_under - (mx_below - panel_t) - wire_space, "Pico hits switches");
assert(scr_x0 >= wall + 1 && scr_x1 + enc_gap <= enc_x0, "screen overlaps encoders");
assert(len(scr_btns) == 0 || btn_gap >= 0, "tactile buttons taller than the glass: plungers won't fit");
assert(len(scr_btns) == 0 || panel_t - btn_pocket >= 1.2, "panel too thin for button flange pocket");
for (b = scr_btns) for (h = scr_holes)
    assert(norm(b - h) > btn_flange_d / 2 + small_boss_d / 2 + 0.5, str("button ", b, " hits screen boss"));
for (b = scr_btns) assert(b[1] + btn_flange_d / 2 < scr_win_c[1] - scr_aa[1] / 2 - scr_bezel - 0.8,
    "button too close to screen window");
assert(vent_x1 > vent_x0 + 10, "no room for vents");
assert(m2_clear < 4 && m3_clear < 4, "fasteners must be <= 4 mm");
for (a = anchors) assert(a[0] < vent_x0 - 3 || a[0] > vent_x1, "zip-tie anchor on a vent slot");
for (a = anchors) for (e = enc_pos)
    assert(norm([a[0], a[1]] - e) > enc_body / 2 + 1 + tie_anchor[1] / 2, "anchor hits encoder");
for (a = anchors) for (b = bosses)
    assert(norm([a[0], a[1]] - b) > case_boss_d / 2 + tie_anchor[1] / 2, "anchor hits case boss");
assert(pi_shield || route_x - tie_anchor[0] / 2 > pi_xR - hat_pcb[0] - 20 && route_x < pi_xR - hat_pcb[0] - 2,
       "wire route should run over the Pi's USB end, clear of the HAT");
// KY-040 boards: long side towards the back wall, header at the back end
if (enc_type == "ky040") {
    assert(enc_pitch >= ky040_pcb[0] + 1, "KY-040 boards wider than encoder pitch");
    assert(enc_pos[0][1] - ky040_enc_off >= plate_y1 + plate_clear + 1, "KY-040 board reaches the switch plate opening");
    assert(enc_pos[0][1] - ky040_enc_off + ky040_pcb[1] + 6 <= D - wall - 1,
           "KY-040 board + header pins hit the back wall (solder wires instead of dupont plugs)");
    assert(enc_pos[0][0] - ky040_pcb[0] / 2 >= scr_x1 + 1, "KY-040 board hits the screen PCB");
}
assert(enc_tab_top >= 0.3 && enc_tab_top < enc_skin, "encoder tab slot depth");
// Pi swap checks
assert(pi_model != "5" || (pi_shield ? pi5_heatsink_h : pi5_cooler_h) + 1 <= hat_standoff, "Pi 5 cooler hits the DAC: use taller standoffs");
assert(pi_model != "5" || audio_out == "panel", "Pi 5 + tall standoffs only fit with the DAC's RCAs removed");
assert(pi_model == "2b" || !pi_wall_ports, "pi_wall_ports only lines up with the 2B: use extensions");
echo(str("Pi model ", pi_model, ": HAT standoff ", hat_standoff, " mm, stack clearance ", panel_under - (hat_z1 + hat_parts_h), " mm"));
// audio jack checks
for (j = panel_jacks) {
    jz = j[2];  r = j[1][1] / 2;  y_in = D - wall - j[1][2];
    assert(jz - r >= floor_top + 1, str("jack at x=", j[0], " hits floor"));
    for (e = enc_pos) assert(abs(e[0] - j[0]) > r + ky040_pcb[0] / 2 || jz + r + 1 <= enc_bottom_z, str("jack at x=", j[0], " hits an encoder"));
    assert(j[0] + r < pi_inner_end - (pi_shield ? 3 : 30), str("jack at x=", j[0], " is in the Pi USB/Ethernet plug zone"));
    assert(j[0] - r > spk_c[0] + spk_body[0] / 2 + 1 || jz + r + 1 <= panel_under - spk_body[2] || y_in > spk_c[1] + spk_body[1] / 2 + 1, str("jack at x=", j[0], " hits speaker"));
    assert(j[0] - r > amp_x0 + amp_pcb[0] + 1 || y_in > amp_y0 + amp_pcb[1] + 1, str("jack at x=", j[0], " hits amp"));
    assert(j[0] + r < hdr_x0 - 1 || j[0] - r > hdr_x1 + 1 || jz + r + 1 <= hdr_z0, str("jack at x=", j[0], " hits the PiTFT header"));
    assert(jz + j[1][0] / 2 + 1.5 + jack_label_h <= case_h - panel_t - 1, "jack label too high");
    for (b = bosses) assert(norm([j[0], D - bi] - b) > boss_d(b) / 2 + r + 0.4, str("jack at x=", j[0], " hits case boss"));
    for (k = panel_jacks) if (k[0] != j[0]) assert(abs(k[0] - j[0]) > r + k[1][1] / 2 + 0.5, "jacks overlap");
}
// right-wall extension sockets vs bosses, the SD slot and the switches
for (p = pm_ports) {
    for (b = bosses) if (b[0] > W / 2) assert(abs(b[1] - p[0]) > boss_d(b) / 2 + max(p[2] / 2, p[4] / 2 + 1.6) + 0.5, str("right-wall port at y=", p[0], " hits case boss"));
    assert(p[0] + max(p[2] / 2, p[4] / 2 + 1.6) < pi_front - 2, "right-wall port runs into the Pi zone");
    assert(p[1] + p[3] / 2 + 1 <= switch_bottom_z, "right-wall port body hits key switches");
}
// lettering checks
assert(logo_unit_pos[1] + logo_unit_hw[0] <= D - wall - 2, "unit name runs into the back wall");
assert(logo_main_pos[1] + logo_main_hw[0] <= D - wall - 2, "main logo runs into the back wall");
assert(logo_main_pos[0] + logo_main_w <= vent_x0 - 3, "main logo runs into the vents");
assert(logo_main_pos[0] >= win_left_x + scr_aa[0] + 2 * scr_bezel + 2 * scr_chamfer + 2, "main logo runs into the screen window");
assert(logo_depth <= panel_t - 1.5, "engraving too deep");
assert(logo_main_pos[1] >= enc_pos[0][1] + knob_d / 2 + 1.5, "main logo hidden under the knobs");
// v3 checks
assert(plate_t >= mx_skin, "plate thinner than MX skin");
assert(plate_x1 - plate_x0 <= bed_x - 10, "plate does not fit the bed");
for (s = plate_screws) for (k = keys)
    assert(max(abs(s[0] - k[0]), abs(s[1] - k[1])) > mx_relief / 2 + small_boss_d / 2 + 0.3,
           str("plate screw ", s, " hits key ", k));
for (s = plate_screws) for (b = bosses)
    assert(norm([s[0], s[1]] - b) > case_boss_d / 2 + m2_insert_hole / 2 + 1.0, str("plate pad insert ", s, " too close to case boss"));
assert(panel_under - plate_pad_h > scr_z1 + 0.2, "back plate pads hit the screen PCB");
assert(plate_y1 + plate_clear <= scr_y0 + 3.5 - small_boss_d / 2, "plate opening reaches the screen bosses");
for (s = plate_screws) if (s[2] == 1) {
    for (h = scr_holes) assert(norm([s[0], s[1]] - h) > small_boss_d / 2 + plate_pad_w_back / 2 + 3, "back pad hits screen boss");
    for (b = pitft_btn) assert(abs(s[0] - (scr_x0 + b[0])) > plate_pad_w_back / 2 + 3 + 0.3
        || plate_y1 + plate_clear + pad_ov[1] < scr_y0 + b[1] - 3, "back pad hits a PiTFT tact switch");
}
assert(m2_insert_len <= plate_pad_h, "M2 insert longer than pad");
for (s = plate_screws) if (s[2] == 0) assert(panel_under - plate_pad_h_wall - plate_gusset > floor_top + batt_holder[2] + tie_t + 1, "front pad gusset hits the battery ties");
assert(spk_c[0] - spk_cr_half[0] >= wall + 0.5, "speaker cradle hits left wall");
assert(scr_x0 >= spk_c[0] + spk_cr_half[0] + 1, "speaker cradle hits screen");
assert(spk_c[1] - spk_cr_half[1] >= plate_y1 + 2 && spk_c[1] + spk_cr_half[1] <= D - wall - 1, "speaker doesn't fit the top band");
assert(spk_ear_off + spk_ear[1] / 2 <= spk_body[0] / 2, "speaker ear past the body corner");
assert(spk_ear_y + 1.5 <= spk_body[1] / 2 + spk_ear[0], "speaker ear hole past the ear tip");
assert(spk_c[1] + spk_ear_y + small_boss_d / 2 <= D - wall - 0.5 && spk_c[1] - spk_ear_y - small_boss_d / 2 >= plate_y1 + plate_clear + 0.5, "speaker ear boss runs out of the top band");
for (t = spk_tabs) for (b = bosses) assert(norm(t - b) > case_boss_d / 2 + small_boss_d / 2, "speaker tab boss hits case boss");
assert(spk_tab_z + panel_t - 1 >= m2_insert_len, "speaker tab boss too short for an insert");
assert(panel_under - spk_body[2] >= floor_top + amp_post_h + amp_pcb[2] + 8, "amp under speaker too tight");
assert(floor_top + batt_holder[2] + 1 <= switch_bottom_z, str("battery holder hits switches: ", switch_bottom_z - floor_top - batt_holder[2]));
assert(batt_y0 + batt_holder[1] < pico_y0 - 0.5 || batt_x0 + batt_holder[0] < pico_x0 - 0.5, "battery overlaps Pico");
for (m = power_mods) {
    assert(batt_x0 > m[0] + m[2][0] + 1 || batt_y0 + batt_holder[1] < m[1] - 1, str("battery overlaps ", m[4]));
    assert(floor_top + chg_standoff + m[2][2] + m[3] + 1 <= switch_bottom_z, str(m[4], " hits switches"));
    assert(m[1] + m[2][1] < spk_c[1] - spk_body[1] / 2 || floor_top + chg_standoff + m[3] < panel_under - spk_body[2], str(m[4], " hits speaker"));
    assert(m[0] + m[2][0] < pico_x0 - 2 || m[1] > pico_y0 + pico_pcb[1] + 2 || m[1] + m[2][1] < pico_y0 - 2, str(m[4], " hits Pico"));
    assert(m[0] + m[2][0] < amp_x0 - 2 || m[0] > amp_x0 + amp_pcb[0] + 2 || m[1] + m[2][1] < amp_y0 - 2 || m[1] > amp_y0 + amp_pcb[1] + 2, str(m[4], " hits amp"));
    assert(m[1] + m[2][1] + 2 <= D - wall, str(m[4], " runs into the back wall"));
    assert(m[1] + m[2][1] < scr_y0 - 2 || m[0] > scr_x0 + pitft_pcb[0] + 2 || m[0] + m[2][0] < scr_x0 - 2
           || floor_top + chg_standoff + m[2][2] + m[3] + 1 <= hdr_z0, str(m[4], " under the screen"));
    assert(m[0] > wall + pwr_switch_depth + 2 || m[1] > pwr_sw[0] + pwr_switch_cut[0] / 2 + 2 || m[1] + m[2][1] < pwr_sw[0] - pwr_switch_cut[0] / 2 - 2, str(m[4], " hits the power switch"));
    for (b = bosses) assert(!(b[0] > m[0] - 6 && b[0] < m[0] + m[2][0] + 6 && b[1] > m[1] - 6 && b[1] < m[1] + m[2][1] + 6), str("case boss hits ", m[4]));
}
for (b = bosses) assert(abs(b[1] - pwr_sw[0]) > pwr_switch_cut[0] / 2 + case_boss_d / 2 || b[0] > 20, "case boss hits power switch");
assert(pwr_sw[1] + pwr_switch_cut[1] / 2 + 1 <= switch_bottom_z, "power switch hits key switches");
assert(wall + pwr_switch_depth + 1 <= batt_x0, "power switch body hits the battery cradle");
for (j = panel_jacks) if (j[1] == hp_jack) {
    assert(j[2] - hp_recess[1] / 2 >= floor_t + 0.5, "3.5 mm wall pocket runs into the floor joint");
    for (k = panel_jacks) if (k[0] != j[0]) assert(abs(k[0] - j[0]) > hp_recess[0] / 2 + k[1][0] / 2 + 2, "3.5 mm wall pocket hits another jack hole");
    for (b = bosses) assert(abs(b[0] - j[0]) > hp_recess[0] / 2 + boss_d(b) / 2 || b[1] < D / 2, "3.5 mm wall pocket hits a case boss");
}
assert(chg_usbc_out > chg_x_gap && chg_usbc_out - chg_x_gap < wall - 0.3, "charger USB-C should poke into the wall cut-out, not through it");
assert(floor_t + chg_standoff - m2_insert_depth >= 0.8, "charger insert holes break through the floor");
assert(wall + pwr_switch_depth + 0.5 <= batt_x0 - tie_gap - tie_slot[0], "power switch body blocks the left zip-tie slot");
assert(floor_top + batt_holder[2] + tie_t + 1 <= switch_bottom_z, "zip ties over the cells hit the switches");
for (ty = tie_y, h = batt_holes) assert(abs(h[1] - ty) > tie_slot[1] / 2 + m2_csk_d / 2 + 0.3, "zip-tie groove hits a cradle screw countersink");
assert(pwr_sw[1] - pwr_switch_cut[1] / 2 >= floor_top + 0.5, "power switch body hits the floor");
assert(abs(pwr_sw[0] - (chg_y0 + chg_pcb[1] / 2)) > (pwr_switch_cut[0] + chg_usbc_cut[0]) / 2 + 2, "power switch and USB-C overlap");
for (b = bosses) for (k = keys)
    assert(max(abs(b[0] - k[0]), abs(b[1] - k[1])) > mx_relief / 2 + case_boss_d / 2 - 0.01,
           str("boss ", b, " hits key ", k));

echo(str("CASE  W=", W / IN, "in  D=", D / IN, "in  H=", case_h / IN, "in  (",
         W, " x ", D, " x ", case_h, " mm)"));
echo(str("stack clearance under panel: ", panel_under - (hat_z1 + hat_parts_h), " mm"));
echo(str("screen wire run approx ", round((route_x - scr_x0 - 30) + (route_y - pi_front) + 50), " mm (cut 300 mm)"));
echo(str("switch plate ", plate_x1 - plate_x0, " x ", plate_y1 - plate_y0, " mm, ", len(plate_screws), " M2 screws"));
echo(str("audio: ", audio_out, ", jacks at x = ", [for (j = panel_jacks) j[0]], ", stack clearance ", panel_under - (hat_z1 + hat_parts_h), " mm"));
echo(str("battery holder clearance to switches: ", switch_bottom_z - floor_top - batt_holder[2], " mm"));
echo(str("encoder-to-USB clearance: ", enc_bottom_z - (pi_z1 + pi_usb_wh[1]), " mm"));

// ===================== GEOMETRY =====================
module rrect(size, r, h) {
    linear_extrude(h) offset(r) offset(-r) square([size[0], size[1]]);
}

module shell() {
    sh_h = case_h - floor_t;
    difference() {
        union() {
            difference() {
                translate([0, 0, floor_t]) rrect([W, D], corner_r, sh_h);
                translate([wall, wall, floor_t - 1])
                    rrect([W - 2 * wall, D - 2 * wall], max(corner_r - wall, 0.5), sh_h - panel_t + 1);
            }
            // case bosses
            for (b = bosses) translate([b[0], b[1], floor_t])
                cylinder(d = boss_d(b), h = panel_under - floor_t + 0.01);
            // screen bosses
            for (h = scr_holes) translate([h[0], h[1], scr_z1])
                cylinder(d = small_boss_d, h = scr_glass_h + 0.01);
            // switch-plate screw pads
            for (s = plate_screws) plate_pad(s);
            // I/O plate screw pads behind the wall
            if (pi_shield) for (q = sh_screws()) translate([W - wall - 5, q[0] - 4, q[1] - 4]) cube([5.01, 8, 8]);
            // speaker cradle + tab bosses
            translate([spk_c[0], spk_c[1], panel_under - spk_cradle_h]) difference() {
                translate([-spk_cr_half[0], -spk_cr_half[1], 0]) cube([2 * spk_cr_half[0], 2 * spk_cr_half[1], spk_cradle_h + 0.01]);
                translate([-spk_cr_half[0] + spk_cradle_t, -spk_cr_half[1] + spk_cradle_t, -1])
                    cube([2 * (spk_cr_half[0] - spk_cradle_t), 2 * (spk_cr_half[1] - spk_cradle_t), spk_cradle_h + 2]);
                // ear notches in the end walls
                for (s = [-1, 1]) translate([s * spk_ear_off - (spk_ear[1] + 1) / 2, s > 0 ? spk_cr_half[1] - spk_cradle_t - 1 : -spk_cr_half[1] - 1, -1])
                    cube([spk_ear[1] + 1, spk_cradle_t + 2, spk_cradle_h + 2]);
            }
            for (t = spk_tabs) translate([t[0], t[1], panel_under - spk_tab_z]) cylinder(d = small_boss_d, h = spk_tab_z + 0.01);
            // zip-tie anchors for the screen wires
            for (a = anchors) translate([a[0], a[1], panel_under - tie_anchor[2]]) rotate([0, 0, a[2]])
                difference() {
                    translate([-tie_anchor[1] / 2, -tie_anchor[0] / 2, 0]) cube([tie_anchor[1], tie_anchor[0], tie_anchor[2] + 0.01]);
                    translate([-tie_tunnel[0] / 2, -tie_anchor[0], 0.9]) cube([tie_tunnel[0], 2 * tie_anchor[0], tie_tunnel[1]]);
                }
        }
        // --- engraved lettering
        translate([0, 0, case_h - logo_depth]) linear_extrude(logo_depth + 1) {
            translate(logo_main_pos) seg_text(logo_main, logo_main_hw[0], logo_main_hw[1], logo_main_t, logo_gap, logo_main_pitch);
            translate(logo_unit_pos) seg_text(logo_unit, logo_unit_hw[0], logo_unit_hw[1], logo_unit_t, logo_gap * 0.7, logo_unit_pitch);
        }
        // --- opening for the removable switch plate
        translate([plate_x0 - plate_clear, plate_y0 - plate_clear, panel_under - 0.01])
            rrect([plate_x1 - plate_x0 + 2 * plate_clear, plate_y1 - plate_y0 + 2 * plate_clear], 1.0, panel_t + 1);
        for (s = plate_screws) translate([s[0], s[1], panel_under - (s[2] == 1 ? plate_pad_h : plate_pad_h_wall) - 1]) cylinder(d = m2_insert_hole, h = plate_pad_h_wall + 2);
        // --- speaker grille (hex hole grid over the speaker face)
        for (i = [-10 : 10], j = [-10 : 10]) {
            gx = spk_c[0] + i * grille_pitch + (j % 2) * grille_pitch / 2;
            gy = spk_c[1] + j * grille_pitch * 0.866;
            if (norm([gx - spk_c[0], gy - spk_c[1]]) <= spk_driver_d / 2 - grille_hole / 2 - 0.5)
                translate([gx, gy, panel_under - 1]) cylinder(d = grille_hole, h = panel_t + 2, $fn = 16);
        }
        for (t = spk_tabs) translate([t[0], t[1], panel_under - spk_tab_z - 0.01]) cylinder(d = m2_insert_hole, h = m2_insert_len + 0.5);
        // --- left wall: USB-C charge port + power switch
        translate([-1, chg_usbc_y - chg_usbc_cut[0] / 2, chg_usbc_z - chg_usbc_cut[1] / 2])
            rotate([90, 0, 90]) linear_extrude(wall + 2) offset(2) offset(-2) square(chg_usbc_cut);
        translate([-1, pwr_sw[0], pwr_sw[1]]) rotate([0, 90, 0]) cylinder(d = pwr_switch_hole, h = wall + 2, $fn = 64);
        // --- encoders
        for (e = enc_pos) {
            translate([e[0], e[1], panel_under - 1]) cylinder(d = enc_hole, h = panel_t + 2);
            translate([e[0] - (enc_body + 1) / 2, e[1] - (enc_body + 1) / 2, panel_under - 1])
                cube([enc_body + 1, enc_body + 1, panel_t - enc_skin + 1]);
            if (enc_tab_slot) translate([e[0], e[1], panel_under - 1]) rotate([0, 0, enc_tab_ang])
                translate([enc_tab_r[0], -enc_tab_w / 2, 0]) cube([enc_tab_r[1] - enc_tab_r[0], enc_tab_w, panel_t + 1 - enc_tab_top]);
        }
        // --- screen window, chamfered on the top face
        aw = scr_aa[0] + 2 * scr_bezel; ah = scr_aa[1] + 2 * scr_bezel;
        translate([scr_win_c[0], scr_win_c[1], panel_under - 1]) {
            translate([-aw / 2, -ah / 2, 0]) cube([aw, ah, panel_t + 2]);
            translate([0, 0, panel_t + 1 - scr_chamfer])
                linear_extrude(scr_chamfer + 0.01, scale = [(aw + 2 * scr_chamfer) / aw, (ah + 2 * scr_chamfer) / ah])
                    square([aw, ah], center = true);
        }
        // PiTFT button plunger holes + flange pockets
        for (b = scr_btns) translate([b[0], b[1], panel_under - 0.01]) {
            cylinder(d = btn_cap_d + 2 * btn_clear, h = panel_t + 1);
            translate([0, 0, -0.5]) cylinder(d = btn_flange_d + 2 * btn_clear, h = btn_pocket + 0.5);
        }
        // glass pocket: very shallow recess so the glass sits square
        if (PITFT) translate([scr_x0 + pitft_module[0][0] - 0.3, scr_y0 + pitft_module[0][1] - 0.3, panel_under - 0.01])
            cube([pitft_module[1][0] - pitft_module[0][0] + 0.6, pitft_module[1][1] - pitft_module[0][1] + 0.6, 0.4]);
        for (h = scr_holes) translate([h[0], h[1], scr_z1 - 0.01])
            cylinder(d = m2_insert_hole, h = m2_insert_depth);
        // --- case boss inserts
        for (b = bosses) translate([b[0], b[1], floor_t - 0.01])
            cylinder(d = m3_insert_hole, h = m3_insert_depth);
        // --- vents over the Pi
        for (x = [vent_x0 : vent_pitch : vent_x1 - vent_slot[0]])
            translate([x, vent_y0, panel_under - 1])
                hull() {
                    translate([vent_slot[0] / 2, vent_slot[0] / 2, 0]) cylinder(d = vent_slot[0], h = panel_t + 2);
                    translate([vent_slot[0] / 2, vent_y1 - vent_y0 - vent_slot[0] / 2, 0]) cylinder(d = vent_slot[0], h = panel_t + 2);
                }
        // --- back wall ports
        for (p = back_ports) translate([p[0], D - wall - 1, p[1]])
            rotate([-90, 0, 0])
                if (p[4] == 1) cylinder(d = p[2], h = wall + 2);
                else translate([-p[2] / 2, -p[3] / 2, 0]) linear_extrude(wall + 2) offset(1) offset(-1) square([p[2], p[3]]);
        // --- right wall: RJ45 + USB-A extension sockets
        for (p = pm_ports) translate([W - wall - 1, p[0], p[1]]) {
            translate([0, -p[2] / 2, -p[3] / 2]) cube([wall + 2, p[2], p[3]]);
            if (p[4] > 0) for (sy = [-1, 1]) translate([0, sy * p[4] / 2, 0]) rotate([0, 90, 0]) cylinder(d = m3_clear, h = wall + 2);
        }
        // --- back wall: 4 audio jacks + engraved labels
        for (j = panel_jacks) {
            translate([j[0], D - wall - 1, j[2]]) rotate([-90, 0, 0]) cylinder(d = j[1][0], h = wall + 2);
            // 3.5 mm PJ-324M: thin the wall to hp_wall_left round the hole so the short M6 nose takes its nut
            if (j[1] == hp_jack) translate([j[0] - hp_recess[0] / 2, D - wall - 1, j[2] - hp_recess[1] / 2]) cube([hp_recess[0], 1 + wall - hp_wall_left, hp_recess[1]]);
            lw = jack_label_h * 0.62;
            translate([j[0], D - 0.5, j[2] + j[1][0] / 2 + 1.5]) rotate([90, 0, 180])
                linear_extrude(1) translate([-seg_width(j[3], lw, 0.9) / 2, 0]) seg_text(j[3], jack_label_h, lw, 0.6, 0.2, 0.9);
        }
        // --- right wall: microSD slot + finger scoop (ext layout only)
        if (!pi_shield) {
            sd_y = pi_back - 28.0;                    // GUESS SD centre, Pi-local y
            translate([W - wall - 1, sd_y - 8, floor_t - 0.01]) cube([wall + 2, 16, pi_z0 - floor_t + 1.5]);
            translate([W + 3.2, sd_y, floor_t]) scale([1, 1.6, 1]) cylinder(r = 5, h = pi_z0 - floor_t + 3);
        }
        // --- right wall: I/O plate notch (open at the bottom), rebate, screw inserts
        if (pi_shield) {
            translate([W - wall - 1, notch_y0, floor_t - 1]) cube([wall + 2, notch_y1 - notch_y0, notch_top() - floor_t + 1]);
            translate([W - shield_t, sh_y0 - 0.2, floor_t - 1]) cube([shield_t + 1, sh_y1 - sh_y0 + 0.4, sh_z1() + 0.2 - floor_t + 1]);
            for (q = sh_screws()) translate([W - shield_t + 0.01, q[0], q[1]]) rotate([0, -90, 0]) cylinder(d = m2_insert_hole, h = m2_insert_depth + 0.5);
        }
    }
}

function pad_to_wall(s) = s[2] == 0 ? s[1] - wall : s[2] == 2 ? s[0] - wall : s[2] == 3 ? W - wall - s[0] : 0;
module plate_pad(s) {
    side = s[2];
    // back pads: span from the screw back under the panel by pad_ov. Front/left/right pads (v3.13):
    // run all the way out to the wall and fuse into it, taller, with a gusset down the wall,
    // so key presses load the wall as well as the layer line under the panel.
    wallpad = side != 1;
    ext = wallpad ? pad_to_wall(s) + 0.5 : pad_in + plate_clear + pad_ov[side];   // screw -> outer end
    ph  = wallpad ? plate_pad_h_wall : plate_pad_h;
    pw  = wallpad ? plate_pad_w : plate_pad_w_back;
    translate([s[0], s[1], panel_under - ph])
        rotate([0, 0, [0, 180, 270, 90][side] - 90]) {
            hull() {
                cylinder(d = pw, h = ph + 0.01);
                translate([ext - 0.5, -pw / 2, 0]) cube([0.5, pw, ph + 0.01]);
            }
            if (wallpad) hull() {
                translate([ext - 0.6, -1.5, -plate_gusset]) cube([0.6, 3, plate_gusset + 0.01]);
                translate([ext - plate_gusset, -1.5, 0]) cube([plate_gusset, 3, 0.01]);
            }
        }
}
module switch_plate() {
    difference() {
        translate([plate_x0, plate_y0, panel_under]) rrect([plate_x1 - plate_x0, plate_y1 - plate_y0], 1.0, plate_t);
        for (k = keys) {
            translate([k[0] - mx_cut / 2, k[1] - mx_cut / 2, panel_under - 1]) cube([mx_cut, mx_cut, plate_t + 2]);
            translate([k[0] - mx_relief / 2, k[1] - mx_relief / 2, panel_under - 1]) cube([mx_relief, mx_relief, plate_t - mx_skin + 1]);
        }
        for (s = plate_screws) translate([s[0], s[1], panel_under - 1]) {
            cylinder(d = m2_clear, h = plate_t + 2);
            translate([0, 0, 1 + plate_t - (m2_csk_d - m2_clear) / 2]) cylinder(d1 = m2_clear, d2 = m2_csk_d, h = (m2_csk_d - m2_clear) / 2 + 0.01);
        }
    }
}

// push-in blanking plug for the 3.5 mm input hole: flange outside, split shank snaps through the wall
module jack_plug(hole = hp_jack[0]) {
    $fn = 48;
    cylinder(d = hole + 4, h = plug_flange[1]);
    difference() {
        union() {
            cylinder(d = hole - 0.25, h = plug_flange[1] + wall + 0.1);
            translate([0, 0, plug_flange[1] + wall + 0.1]) cylinder(d1 = hole + 0.5, d2 = hole - 0.8, h = 1.5);
        }
        translate([-0.6, -hole, plug_flange[1] + 0.6]) cube([1.2, 2 * hole, 10]);
    }
}

module floor_plate() {
    difference() {
        union() {
            rrect([W, D], corner_r, floor_t);
            for (h = pi_holes) translate(concat(pi_g(h), [0])) cylinder(d = small_boss_d + 1, h = pi_z0);
            for (h = pico_holes) translate([pico_x0 + h[0], pico_y0 + h[1], 0])
                cylinder(d = small_boss_d - 0.5, h = floor_t + pico_standoff);
            // power module cradles: L-shaped corner posts, PCB rests on a step chg_standoff up
            // charger: 2 M2 insert bosses under its mounting holes (it takes the USB-C plug force)
            for (h = chg_holes) translate([chg_x0 + h[0], chg_y0 + h[1], floor_t - 0.01]) cylinder(d = 5.0, h = chg_standoff + 0.01);
            // (posts are clipped clear of the shell's walls)
            intersection() {
            translate([wall + 0.2, wall + 0.2, 0]) cube([W - 2 * wall - 0.4, D - 2 * wall - 0.4, 50]);
            for (m = power_mods) if (m[4] != "buck") translate([m[0], m[1], floor_t - 0.01]) for (cx = [0, 1], cy = [0, 1])
                translate([cx * m[2][0], cy * m[2][1], 0]) mirror([cx, 0, 0]) mirror([0, cy, 0])
                    difference() {
                        translate([-1.6 - 0.25, -1.6 - 0.25, 0]) cube([5, 5, chg_standoff + m[2][2] + 1]);
                        translate([-0.25, -0.25, chg_standoff]) cube([6, 6, 5]);
                        translate([1.5, 1.5, -1]) cube([6, 6, chg_standoff + 5]);
                    }
            }
            // buck pocket (no mounting holes): a rail along the middle of each pad-free (y) edge with a
            // step the PCB rests on and a small lip it clicks under; both pad edges stay open for wires
            translate([buck_x0 + buck_pcb[0] / 2 - buck_rail[0] / 2, buck_y0, floor_t - 0.01]) for (cy = [0, 1])
                translate([0, cy * buck_pcb[1], 0]) mirror([0, cy, 0]) difference() {
                    translate([0, -buck_rail[1] - 0.2, 0]) cube([buck_rail[0], buck_rail[1] + 2.2, chg_standoff + buck_pcb[2] + 1.2]);
                    translate([-1, -0.2, chg_standoff]) cube([buck_rail[0] + 2, 5, buck_pcb[2] + 0.15]);                 // PCB slot
                    translate([-1, buck_rail[2], chg_standoff + buck_pcb[2] + 0.15]) cube([buck_rail[0] + 2, 5, 5]);  // lip
                    translate([-1, 2.0, -1]) cube([buck_rail[0] + 2, 5, chg_standoff + 0.01 + 1]);                   // step only 2 mm deep
                }
            // battery holder locating rim (corners only). v3.20: the front legs are cut off, because the
            // cradle sits 1 mm from the front wall and they ran into the shell's wall (floor wouldn't close)
            intersection() {
            translate([0, batt_y0 - 0.3, 0]) cube([W, D, 50]);
            translate([batt_x0, batt_y0, floor_t - 0.01]) for (cx = [0, 1], cy = [0, 1])
                translate([cx * batt_holder[0], cy * batt_holder[1], 0]) mirror([cx, 0, 0]) mirror([0, cy, 0])
                    difference() {
                        translate([-1.6 - 0.3, -1.6 - 0.3, 0]) cube([10, 10, batt_rim_h]);
                        translate([-0.3, -0.3, -1]) cube([12, 12, batt_rim_h + 2]);
                    }
            }
            // amp corner posts
            translate([amp_x0, amp_y0, floor_t - 0.01]) for (cx = [0, 1], cy = [0, 1])
                translate([cx * amp_pcb[0], cy * amp_pcb[1], 0]) mirror([cx, 0, 0]) mirror([0, cy, 0])
                    difference() {
                        translate([-1.6 - 0.25, -1.6 - 0.25, 0]) cube([5, 5, amp_post_h + amp_pcb[2]]);
                        translate([-0.25, -0.25, amp_post_h]) cube([6, 6, 5]);
                        translate([1.5, 1.5, -1]) cube([6, 6, amp_post_h + 5]);
                    }
        }
        for (h = chg_holes) translate([chg_x0 + h[0], chg_y0 + h[1], floor_t + chg_standoff - m2_insert_depth]) cylinder(d = m2_insert_hole, h = m2_insert_depth + 1);
        // battery cradle screws: M2 countersunk from below, nuts in the cradle's counterbores
        for (h = batt_holes) translate([batt_x0 + h[0], batt_y0 + h[1], -0.01]) {
            cylinder(d = batt_screw_clear, h = floor_t + 1);
            cylinder(d1 = m2_csk_d, d2 = batt_screw_clear, h = (m2_csk_d - batt_screw_clear) / 2);
        }
        // battery zip-tie slots at both cradle ends + groove underneath
        for (ty = tie_y) {
            for (sx = [batt_x0 - tie_gap - tie_slot[0], batt_x0 + batt_holder[0] + tie_gap])
                translate([sx, batt_y0 + ty - tie_slot[1] / 2, -1]) cube([tie_slot[0], tie_slot[1], floor_t + 2]);
            translate([batt_x0 - tie_gap - tie_slot[0], batt_y0 + ty - tie_slot[1] / 2, -0.01])
                cube([batt_holder[0] + 2 * (tie_gap + tie_slot[0]), tie_slot[1], tie_groove_d]);
        }
        // speaker-adjacent: nothing
        for (b = bosses) translate([b[0], b[1], -0.01]) {
            cylinder(d = m3_clear, h = floor_t + 1);
            cylinder(d1 = m3_csk_d, d2 = m3_clear, h = (m3_csk_d - m3_clear) / 2);
        }
        for (h = pi_holes) translate(concat(pi_g(h), [pi_z0 - m25_insert_depth - 0.5]))
            cylinder(d = m25_insert_hole, h = m25_insert_depth + 1);
        for (h = pico_holes) translate([pico_x0 + h[0], pico_y0 + h[1], floor_t + pico_standoff - m2_insert_depth])
            cylinder(d = m2_insert_hole, h = m2_insert_depth + 1);
        // stick-on feet recesses
        for (fx = [0.6 * IN, W - 0.6 * IN], fy = [0.55 * IN, D - 0.55 * IN])
            translate([fx, fy, -0.01]) cylinder(d = foot_d + 0.5, h = foot_recess);
        // shield layout: the SD card now faces into the case; a slot in the floor reaches it from below
        if (pi_shield) translate([pi_xL - pi_sd_protrude - 4, pi_front + 28 - 8, -1]) cube([pi_sd_protrude + 8, 16, floor_t + 2]);
        // vent slots under the Pi
        for (x = [pi_xL + 18 : vent_pitch : pi_xR - 8])
            translate([x, pi_front + 14, -1]) cube([vent_slot[0], pi_pcb[1] - 28, floor_t + 2]);
    }
}

// I/O plate in place (global coords): outer face flush with the right wall
module shield_plate_g(m) {
    difference() {
        translate([W - shield_t, sh_y0, floor_t]) cube([shield_t, sh_y1 - sh_y0, sh_z1() - floor_t]);
        for (p = sh_ports(m)) translate([W - shield_t - 1, pi_front + p[0] - p[1] / 2 - 0.5, pi_z1 - 0.5])
            cube([shield_t + 2, p[1] + 1.0, p[2] + 1.0]);
        for (q = sh_screws()) translate([W - shield_t - 1, q[0], q[1]]) rotate([0, 90, 0]) cylinder(d = m2_clear, h = shield_t + 2, $fn = 24);
        // model name engraved on the inside face, top-front corner
        translate([W - shield_t - 0.01, sh_y0 + 9, notch_top() + 1.2]) rotate([90, 0, 90]) mirror([1, 0, 0])
            translate([-seg_width(sh_label(m), 2.2, 0.7), 0, 0]) linear_extrude(0.6) seg_text(sh_label(m), 3.6, 2.2, 0.5, 0.15, 0.7);
    }
}
// print flat, outer face down
module shield_print(m) { rotate([0, 90, 0]) translate([-W, -sh_y0, -floor_t]) shield_plate_g(m); }

module plunger() {
    // printed upside-down? no: flange on the bed, cap up
    cylinder(d = btn_flange_d, h = btn_flange_t);
    cylinder(d = btn_cap_d, h = btn_len);
    translate([0, 0, btn_len - 0.6]) cylinder(d1 = btn_cap_d, d2 = btn_cap_d - 1.0, h = 0.6);
}
module plungers_print() {
    for (i = [0 : max(len(scr_btns), 1) - 1]) translate([i * (btn_flange_d + 4), 0, 0]) plunger();
}

module batt_ties() {
    // two zip ties: over the top lengthwise, down both ends, through the floor
    for (ty = tie_y) color("white") translate([0, ty - 1.8, 0]) {
        translate([-tie_gap - 1.6, 0, 0]) cube([batt_holder[0] + 2 * tie_gap + 3.2, 3.6, 0.01]);
        translate([-tie_gap - 1.6, 0, batt_holder[2]]) cube([batt_holder[0] + 2 * tie_gap + 3.2, 3.6, tie_t]);
        for (x = [-tie_gap - 1.6, batt_holder[0] + tie_gap + 0.3]) translate([x, 0, -floor_t]) cube([tie_t, 3.6, batt_holder[2] + floor_t + tie_t]);
        translate([batt_holder[0] + tie_gap + 0.3 + tie_t, -0.6, batt_holder[2] - 8]) cube([4.5, 4.8, 6]);   // head
    }
}

module internals() {
    color("green") pi_place(pi_z0) pi2b();
    color("darkblue") pi_place(hat_z0) justboom_dac();
    color("teal") translate([pico_x0, pico_y0, floor_top + pico_standoff]) pico();
    color("dimgray") translate([scr_x0, scr_y0, scr_z1 - 1.6]) screen_module();
    for (b = scr_btns) color("orange") translate([b[0], b[1], scr_z1 + pitft_btn_h]) plunger();
    for (e = enc_pos) translate([e[0], e[1], case_h - enc_skin]) ec11(knob_d);
    for (k = keys) translate([k[0], k[1], case_h - mx_skin]) mx_switch_cap();
    color("black") translate([spk_c[0], spk_c[1], panel_under]) speaker_box();
    color("purple") translate([amp_x0, amp_y0, floor_top + amp_post_h]) cube(amp_pcb);
    color("royalblue") translate([batt_x0, batt_y0, floor_top]) batt_2x18650();
    translate([batt_x0, batt_y0, floor_top]) batt_ties();
    color("darkred") translate([chg_x0, chg_y0, floor_top + chg_standoff]) charger();
    color("green") translate([buck_x0, buck_y0, floor_top + chg_standoff]) buck();
    color("steelblue") translate([bms_x0, bms_y0, floor_top + chg_standoff]) cube(bms_rot);
    color("purple", 0.5) translate([adc_x0, adc_y0, floor_top + chg_standoff]) cube(adc_pcb);
    for (j = panel_jacks) color("gold") translate([j[0], D - wall, j[2]]) rotate([90, 0, 0]) cylinder(d = j[1][1], h = j[1][2]);
    for (p = pm_ports) color("silver") translate([W - wall - 30, p[0] - p[2] / 2, p[1] - p[3] / 2]) cube([30, p[2], p[3]]);
    if (pi_shield) color("dimgray") shield_plate_g(shield_model);
    color("orange") translate([wall, pwr_sw[0], pwr_sw[1]]) rotate([0, 90, 0]) cylinder(d = pwr_switch_cut[0], h = pwr_switch_depth);
}

// one internals group at a time, for the web viewer export
vp_i = 0;
module internals_part(i) {
    if (i == 0) pi_place(pi_z0) pi2b();
    if (i == 1) pi_place(hat_z0) justboom_dac();
    if (i == 2) translate([pico_x0, pico_y0, floor_top + pico_standoff]) pico();
    if (i == 3) translate([scr_x0, scr_y0, scr_z1 - 1.6]) screen_module();
    if (i == 4) for (e = enc_pos) translate([e[0], e[1], case_h - enc_skin]) ec11(knob_d);
    if (i == 5) for (k = keys) translate([k[0], k[1], case_h - mx_skin]) mx_switch_cap();
    if (i == 6) translate([spk_c[0], spk_c[1], panel_under]) speaker_box();
    if (i == 7) translate([amp_x0, amp_y0, floor_top + amp_post_h]) cube(amp_pcb);
    if (i == 8) translate([batt_x0, batt_y0, floor_top]) { batt_2x18650(); batt_ties(); }
    if (i == 9) translate([chg_x0, chg_y0, floor_top + chg_standoff]) charger();
    if (i == 10) translate([buck_x0, buck_y0, floor_top + chg_standoff]) buck();
    if (i == 11) translate([bms_x0, bms_y0, floor_top + chg_standoff]) cube(bms_rot);
    if (i == 12) translate([adc_x0, adc_y0, floor_top + chg_standoff]) cube(adc_pcb);
    if (i == 13) for (j = panel_jacks) translate([j[0], D - wall, j[2]]) rotate([90, 0, 0]) cylinder(d = j[1][1], h = j[1][2]);
    if (i == 14 && pi_shield) shield_plate_g(shield_model);
    if (i == 14) for (p = pm_ports) translate([W - wall - 30, p[0] - p[2] / 2, p[1] - p[3] / 2]) cube([30, p[2], p[3]]);
    if (i == 15) translate([wall, pwr_sw[0], pwr_sw[1]]) rotate([0, 90, 0]) cylinder(d = pwr_switch_cut[0], h = pwr_switch_depth);
}

module assembly(explode = 0) {
    color("whitesmoke") translate([0, 0, explode * 1.2]) shell();
    color("gainsboro") translate([0, 0, explode * 2.0]) switch_plate();
    color("silver") translate([0, 0, -explode * 0.5]) floor_plate();
    if (show_parts) translate([0, 0, explode * 0.3]) internals();
}

if (part == "assembly") assembly();
else if (part == "exploded") assembly(60);
else if (part == "shell") shell();
else if (part == "shell_print") translate([0, D, case_h]) rotate([180, 0, 0]) shell();  // panel on bed
else if (part == "floor") floor_plate();
else if (part == "plate") switch_plate();
else if (part == "plate_print") translate([-plate_x0, plate_y1, case_h]) rotate([180, 0, 0]) switch_plate();  // top on bed
else if (part == "internals") internals();
else if (part == "power") {   // floor + power parts only, for checking the bays
    color("gainsboro") floor_plate();
    color("royalblue") translate([batt_x0, batt_y0, floor_top]) batt_2x18650();
    translate([batt_x0, batt_y0, floor_top]) batt_ties();
    color("darkred") translate([chg_x0, chg_y0, floor_top + chg_standoff]) charger();
    color("green") translate([buck_x0, buck_y0, floor_top + chg_standoff]) buck();
    color("steelblue") translate([bms_x0, bms_y0, floor_top + chg_standoff]) cube(bms_rot);
    color("purple") translate([adc_x0, adc_y0, floor_top + chg_standoff]) cube(adc_pcb);
    color("orange") translate([wall, pwr_sw[0], pwr_sw[1]]) rotate([0, 90, 0]) cylinder(d = pwr_switch_cut[0], h = pwr_switch_depth);
}
else if (part == "jack_plug") jack_plug(hp_jack[0]);      // blanking plug, 3.5 mm input
else if (part == "jack_plug_14") jack_plug(trs_jack[0]);  // blanking plug, 1/4" input
else if (part == "vp") internals_part(vp_i);
else if (part == "shield") shield_print(shield_model);   // -D 'shield_model="pi4"' etc.
else if (part == "plungers") plungers_print();
