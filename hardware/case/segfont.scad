// Minimal 14-segment lettering (2D). seg_text(str, h, w, t, gap, pitch)
// Segments: a top, b upper-right, c lower-right, d bottom, e lower-left, f upper-left,
// g1/g2 middle halves, h/j upper diagonals, i/l centre verticals, k/m lower diagonals.
function seg_pts(w, h) = [
    ["a", [0, h], [w, h]], ["b", [w, h], [w, h / 2]], ["c", [w, h / 2], [w, 0]], ["d", [0, 0], [w, 0]],
    ["e", [0, h / 2], [0, 0]], ["f", [0, h], [0, h / 2]], ["g1", [0, h / 2], [w / 2, h / 2]],
    ["g2", [w / 2, h / 2], [w, h / 2]], ["h", [0, h], [w / 2, h / 2]], ["i", [w / 2, h], [w / 2, h / 2]],
    ["j", [w, h], [w / 2, h / 2]], ["k", [0, 0], [w / 2, h / 2]], ["l", [w / 2, h / 2], [w / 2, 0]],
    ["m", [w, 0], [w / 2, h / 2]],
    // rounded-corner variants so B and D don't read as 8 and O
    ["as", [0, h], [w * 0.7, h]], ["ds", [0, 0], [w * 0.7, 0]],
    ["x1", [w * 0.7, h], [w, h - w * 0.3]], ["x2", [w * 0.7, 0], [w, w * 0.3]],
    ["bs", [w, h - w * 0.3], [w, h / 2]], ["nd", [0, h], [w, 0]], ["cs", [w, h / 2], [w, w * 0.3]]];
SEG_FONT = [
    ["A", ["a", "b", "c", "e", "f", "g1", "g2"]], ["B", ["as", "x1", "bs", "cs", "x2", "ds", "e", "f", "g1", "g2"]],
    ["C", ["a", "d", "e", "f"]], ["D", ["as", "x1", "bs", "cs", "x2", "ds", "e", "f"]], ["E", ["a", "d", "e", "f", "g1", "g2"]],
    ["M", ["b", "c", "e", "f", "h", "j"]], ["O", ["a", "b", "c", "d", "e", "f"]],
    ["P", ["a", "b", "e", "f", "g1", "g2"]], ["R", ["a", "b", "e", "f", "g1", "g2", "m"]],
    ["T", ["a", "i", "l"]], ["-", ["g1", "g2"]], ["0", ["a", "b", "c", "d", "e", "f", "j", "k"]],
    ["1", ["i", "l"]], ["2", ["a", "b", "g1", "g2", "e", "d"]], ["3", ["a", "b", "c", "d", "g2"]], ["4", ["f", "g1", "g2", "b", "c"]],
    ["5", ["a", "f", "g1", "g2", "c", "d"]], ["N", ["e", "f", "nd", "b", "c"]], ["I", ["a", "d", "i", "l"]], ["H", ["b", "c", "e", "f", "g1", "g2"]], ["U", ["b", "c", "d", "e", "f"]],
    [" ", []]];
function seg_lookup(ch) = let(r = [for (f = SEG_FONT) if (f[0] == ch) f[1]]) len(r) ? r[0] : [];
module seg(p1, p2, t, gap) {
    d = p2 - p1; L = norm(d); n = d / L;
    q1 = p1 + n * gap; q2 = p2 - n * gap;
    hull() { translate(q1) rotate(atan2(n[1], n[0])) circle(d = t, $fn = 6);
             translate(q2) rotate(atan2(n[1], n[0])) circle(d = t, $fn = 6); }
}
module seg_char(ch, h, w, t, gap) {
    on = seg_lookup(ch);
    for (s = seg_pts(w, h)) if (len([for (o = on) if (o == s[0]) 1]) > 0) seg(s[1], s[2], t, gap);
}
function seg_width(s, w, pitch) = len(s) * w + (len(s) - 1) * pitch;
// anchored at the baseline-left corner
module seg_text(s, h, w, t, gap, pitch) {
    for (i = [0 : len(s) - 1]) translate([i * (w + pitch), 0]) seg_char(s[i], h, w, t, gap);
}
