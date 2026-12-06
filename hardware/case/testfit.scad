// Quick test-fit strip: PiTFT window + standoffs, one EC11 hole, three MX
// cut-outs (1.5 mm skin, same as the switch plate). Print panel-down as-is.
// Uses the same parameters as the case, so a fix here carries over.
include <params.scad>

m      = 6;                                  // margin around the screen board
sw_n   = 3;
strip  = [m + pitft_pcb[0] + 18 + 22 + sw_n * u + 4, pitft_pcb[1] + 2 * m];
rib_h  = 4;  rib_t = 2;                      // stiffening rim on the underside
scr_o  = [m, m];                             // screen board front-left corner
enc_c  = [scr_o[0] + pitft_pcb[0] + 18, strip[1] / 2];
sw_x0  = enc_c[0] + 22;

module strip_part() {
    difference() {
        union() {
            cube([strip[0], strip[1], panel_t]);
            // rim (underside is +Z here: we model panel-down, top face on z=0)
            difference() {
                cube([strip[0], strip[1], panel_t + rib_h]);
                translate([rib_t, rib_t, -1]) cube([strip[0] - 2 * rib_t, strip[1] - 2 * rib_t, panel_t + rib_h + 2]);
            }
            for (h = pitft_holes) translate([scr_o[0] + h[0], scr_o[1] + h[1], 0])
                cylinder(d = small_boss_d, h = panel_t + pitft_glass_h);
        }
        // window, chamfer on the top face (z = 0 side)
        aw = pitft_aa[0] + 2 * pitft_bezel; ah = pitft_aa[1] + 2 * pitft_bezel;
        translate([scr_o[0] + pitft_aa_c[0] + pitft_win_off[0], scr_o[1] + pitft_aa_c[1] + pitft_win_off[1], 0]) {
            translate([-aw / 2, -ah / 2, -1]) cube([aw, ah, panel_t + 2]);
            translate([0, 0, -0.01]) linear_extrude(scr_chamfer + 0.01, scale = [aw / (aw + 2 * scr_chamfer), ah / (ah + 2 * scr_chamfer)])
                square([aw + 2 * scr_chamfer, ah + 2 * scr_chamfer], center = true);
        }
        for (h = pitft_holes) translate([scr_o[0] + h[0], scr_o[1] + h[1], panel_t + pitft_glass_h - m2_insert_depth])
            cylinder(d = m2_insert_hole, h = m2_insert_depth + 1);
        // encoder: 7.3 hole, panel thinned to enc_skin
        translate([enc_c[0], enc_c[1], -1]) cylinder(d = enc_hole, h = panel_t + 2);
        translate([enc_c[0] - (enc_body + 1) / 2, enc_c[1] - (enc_body + 1) / 2, enc_skin]) cube([enc_body + 1, enc_body + 1, panel_t]);
        // blind anti-rotation tab slot (top face is z = 0 here, so it starts enc_tab_top below it)
        if (enc_tab_slot) translate([enc_c[0], enc_c[1], enc_tab_top]) rotate([0, 0, -enc_tab_ang])
            translate([enc_tab_r[0], -enc_tab_w / 2, 0]) cube([enc_tab_r[1] - enc_tab_r[0], enc_tab_w, panel_t]);
        // switches
        for (i = [0 : sw_n - 1]) translate([sw_x0 + (i + 0.5) * u, strip[1] / 2, 0]) {
            translate([-mx_cut / 2, -mx_cut / 2, -1]) cube([mx_cut, mx_cut, panel_t + 2]);
            translate([-mx_relief / 2, -mx_relief / 2, mx_skin]) cube([mx_relief, mx_relief, panel_t]);
        }
    }
}
// modelled top-face-down, so mirror X to keep the real (top-view) handedness
mirror([1, 0, 0]) strip_part();
echo(str("TESTFIT strip ", strip[0], " x ", strip[1], " mm; standoff length ", pitft_glass_h, " mm"));
