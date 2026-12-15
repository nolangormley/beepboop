// Rough placeholder models for fit checks and renders only (not printed).
include <params.scad>

// Pi 2B, local frame: x along 85 mm (0 = SD end), y=0 = power/HDMI edge, z=0 PCB bottom
module pi2b() {
    cube(pi_pcb);
    t = pi_pcb[2];
    translate([85 - 21 + pi_port_overhang, pi_eth_y - pi_eth_wh[0] / 2, t]) cube([21, pi_eth_wh[0], pi_eth_wh[1]]);
    for (y = pi_usb_y) translate([85 - 17 + pi_port_overhang, y - pi_usb_wh[0] / 2 + 1, t]) cube([17, pi_usb_wh[0] - 2, pi_usb_wh[1]]);
    translate([pi_pwr_x - 4, -1, t]) cube([8, 5.6, 3]);
    translate([pi_hdmi_x - 7.5, -1, t]) cube([15, 11.5, 6.5]);
    translate([7, 50, t]) cube([51, 5, 8.5]);              // GPIO header
    translate([-2.5, 22, -1.5]) cube([14, 12, 1.5]);        // microSD
}
module justboom_dac() {
    cube(hat_pcb);
    t = hat_pcb[2];
    if (audio_out == "rca") translate([hat_jack_x - 3, 0, t]) cube([6, 12, 5.5]);
    if (audio_out == "rca") {
        for (x = hat_rca_x) translate([x, 0, t + hat_rca_z]) rotate([90, 0, 0]) cylinder(d = 8.5, h = 1);
        for (x = hat_rca_x) translate([x - 5, 0, t]) cube([10, 13, hat_rca_h]);
    }
}
module pico() {
    cube(pico_pcb);
    translate([pico_pcb[0] - 5, pico_pcb[1] / 2 - 4, pico_pcb[2]]) cube([5.5, 8, 2.8]);
}
// screen-local frame (see params.scad), z=0 PCB bottom
module screen_module() {
    cube([scr_pcb[0], scr_pcb[1], 1.6]);
    if (PITFT) translate([pitft_module[0][0], pitft_module[0][1], 1.6])
        cube([pitft_module[1][0] - pitft_module[0][0], pitft_module[1][1] - pitft_module[0][1], scr_glass_h]);
    else translate([scr_aa_c[0] - 34.6, scr_aa_c[1] - 25, 1.6]) cube([69.2, 50, scr_glass_h]);
    color("black") translate([scr_aa_c[0] - scr_aa[0] / 2, scr_aa_c[1] - scr_aa[1] / 2, 1.6 + scr_glass_h]) cube([scr_aa[0], scr_aa[1], 0.05]);
    for (b = scr_btns_l) translate([b[0] - 3, b[1] - 3, 1.6]) cube([6, 6, pitft_btn_h]);
}
// origin = underside of the panel skin at the bushing
module ec11(kd) {
    color("black") translate([-6, -6, -6.5]) cube([12, 12, 6.5]);
    color("silver") cylinder(d = 7, h = 7);
    color("silver") cylinder(d = 6, h = 15);
    color("dimgray") translate([0, 0, enc_skin + 2]) cylinder(d = kd, h = 0.55 * IN, $fn = 64);
}
// origin = top of the plate skin
module mx_switch_cap() {
    color("black") translate([-7, -7, -5]) cube([14, 14, 5]);
    color("black") translate([-7.8, -7.8, 0]) cube([15.6, 15.6, 5.5]);
    color("lightgray") translate([0, 0, 6.6]) hull() {
        translate([-9, -9, 0]) cube([18, 18, 0.1]);
        translate([-6.5, -6.5, 6.5]) cube([13, 13, 0.1]);
    }
}

// origin = centre of the speaker face, box hangs down
module speaker_box() {
    translate([-spk_body[0] / 2, -spk_body[1] / 2, -spk_body[2]]) cube(spk_body);
    translate([0, 0, -0.5]) cylinder(d = spk_driver_d, h = 0.5);
    // mounting ears past each 30.5 mm end
    for (s = [-1, 1]) translate([s * spk_ear_off - spk_ear[1] / 2, s > 0 ? spk_body[1] / 2 - 0.01 : -spk_body[1] / 2 - spk_ear[0] + 0.01, -spk_tab_z - spk_ear[2]])
        difference() {
            cube([spk_ear[1], spk_ear[0], spk_ear[2]]);
            translate([spk_ear[1] / 2, s > 0 ? spk_ear_pitch / 2 - spk_body[1] / 2 : spk_ear[0] - (spk_ear_pitch / 2 - spk_body[1] / 2), -1]) cylinder(d = 2.4, h = spk_ear[2] + 2, $fn = 16);
        }
}
module batt_2x18650() {
    difference() {
        cube(batt_holder);
        for (i = [0, 1]) translate([2, 1.5 + 9.75 + i * 19.5, batt_holder[2]]) rotate([0, 90, 0]) cylinder(d = 18.5, h = batt_holder[0] - 4);
    }
    color("lightgreen") for (i = [0, 1]) translate([3.5, 1.5 + 9.75 + i * 19.5, batt_holder[2] - 9.15]) rotate([0, 90, 0]) cylinder(d = 18.3, h = 65);
}
module charger() {
    cube(chg_pcb);
    translate([-chg_usbc_out, chg_pcb[1] / 2 - 4.5, chg_pcb[2]]) cube([7.5, 9, 3.2]);   // USB-C receptacle
}
module buck() {
    cube(buck_pcb);
    translate([8, 5, buck_pcb[2]]) cube([10, 10, buck_parts_h]);
}
