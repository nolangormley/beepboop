// Battery cradle test coupon: lay the cradle on it to check the 4-hole pattern
// and footprint before printing the floor. Same params as the case.
include <params.scad>
use <segfont.scad>
coupon_t = 0.8;       // 4 layers at 0.2 mm
margin   = 4.0;
rim_h    = 2.0;       // corner rims, same as the floor's locating rims
L = batt_holder[0];  Wd = batt_holder[1];
$fn = 32;
difference() {
    union() {
        translate([-margin, -margin, 0]) cube([L + 2 * margin, Wd + 2 * margin, coupon_t]);
        for (cx = [0, 1], cy = [0, 1]) translate([cx * L, cy * Wd, 0]) mirror([cx, 0, 0]) mirror([0, cy, 0])
            difference() {
                translate([-1.6 - 0.3, -1.6 - 0.3, 0]) cube([10, 10, coupon_t + rim_h]);
                translate([-0.3, -0.3, -1]) cube([12, 12, rim_h + coupon_t + 2]);
            }
    }
    for (h = batt_holes) translate([h[0], h[1], -1]) cylinder(d = batt_screw_clear, h = coupon_t + 2);
    // labels engraved 0.4 mm on top: "-" at the spring (negative) end, row spacing next to each row
    translate([1.5, Wd / 2 - 2.5, coupon_t - 0.4]) linear_extrude(1) seg_text("-", 5, 3.4, 0.9, 0.25, 1.1);
    translate([(batt_holes[0][0] + batt_holes[2][0]) / 2 - 4, batt_holes[2][1] + 1.5, coupon_t - 0.4]) linear_extrude(1) seg_text("50", 5, 3.4, 0.9, 0.25, 1.1);
    translate([(batt_holes[1][0] + batt_holes[3][0]) / 2 - 4, batt_holes[3][1] - 6, coupon_t - 0.4]) linear_extrude(1) seg_text("40", 5, 3.4, 0.9, 0.25, 1.1);
}
