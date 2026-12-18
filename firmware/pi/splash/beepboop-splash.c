/*
 * beepboop-splash: boot splash for the BEEPBOOP PiTFT (320x240 framebuffer).
 *
 * If the splash image exists (default /etc/beepboop/splash.png, any PNG; 320x240
 * fits the panel exactly, other sizes are scaled to fit), it is painted once and
 * the program exits: the picture stays in the framebuffer until OTTO paints its
 * first screen over it.
 *
 * Without an image it draws a built-in screen: the green BEEPBOOP 14-segment logo
 * and the unit name, with a segment "busy" bar that sweeps (reading "STARTING OTTO"
 * once an `otto` process exists) until OTTO's first frame shows up in the
 * framebuffer, then exits without touching the screen again.
 *
 * Only libc (+ the bundled public-domain stb_image.h for PNG), so it starts in a
 * few milliseconds on a Pi 2B.
 *
 *   beepboop-splash [options] [/dev/fbN | --find]
 *     --find         wait (up to 30 s) for the PiTFT framebuffer, found by driver name
 *                    (ili9340 / mi0283qt / yx240qv29, as otto-run.sh); the boot service uses this
 *     --keep-console don't move the text console (fbcon) off the screen
 *     --image FILE   splash picture (default /etc/beepboop/splash.png); "none" = built-in
 *     --ppm FILE     render to a PPM file instead of a framebuffer (for mockups)
 *     --frame N      with --ppm: which animation frame to render (default 12)
 *     --final        with --ppm: render the final "STARTING OTTO" frame
 *     --hold         keep animating; don't stop when OTTO starts
 *     --timeout S    give up waiting for OTTO after S seconds (default 120)
 *     --unit NAME    unit name under the logo (default DMTR-1)
 *
 * Build: cc -O2 -o beepboop-splash beepboop-splash.c -lm
 *
 * OTTO is by Bitfield Audio and the OTTO contributors (github.com/bitfieldaudio/OTTO).
 */
#define _GNU_SOURCE
#include <ctype.h>
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <linux/fb.h>
#include <math.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>

#define STB_IMAGE_IMPLEMENTATION
#define STBI_ONLY_PNG
#define STBI_NO_STDIO_WARNINGS
#define STBI_NO_HDR
#define STBI_NO_LINEAR
#include "stb_image.h"

#define W 320
#define H 240

typedef struct { float r, g, b; } rgb;

/* Colours from OTTO's UI theme (otto/src/lib/graphics/ui.hpp). */
static const rgb C_BG = {0x07, 0x09, 0x0a};
static const rgb C_GHOST = {0x0d, 0x11, 0x10};
static const rgb C_CELL = {0x16, 0x1d, 0x1a};
static const rgb C_MID = {0x83, 0x90, 0x8a};
static const rgb C_MINT = {0xb9, 0xff, 0xd5};
static const rgb C_GREEN = {0x3d, 0xf0, 0x8a};
static const rgb C_RED = {0xff, 0x4a, 0x5c};

static rgb canvas[H][W];
static float glow[H][W]; /* lit-segment mask for the title's halo */

/* ---------- 14-segment font (same shapes as hardware/case/segfont.scad) ---------- */

/* Segment endpoints in a unit cell, x right, y up, w = 1, h = 2 (scaled later).
 * a top, b upper right, c lower right, d bottom, e lower left, f upper left,
 * g1/g2 middle halves, h/j upper diagonals, i/l centre verticals, k/m lower diagonals,
 * plus the case logo's chamfered corners so B and D don't read as 8 and 0. */
enum { SA, SB, SC, SD, SE, SF, SG1, SG2, SH, SI, SJ, SK, SL, SM, S_AS, S_DS, S_X1, S_X2, S_BS, S_CS, NSEG };
static const float SEGP[NSEG][4] = {
    [SA] = {0, 2, 1, 2},       [SB] = {1, 2, 1, 1},     [SC] = {1, 1, 1, 0},     [SD] = {0, 0, 1, 0},
    [SE] = {0, 1, 0, 0},       [SF] = {0, 2, 0, 1},     [SG1] = {0, 1, .5, 1},   [SG2] = {.5, 1, 1, 1},
    [SH] = {0, 2, .5, 1},      [SI] = {.5, 2, .5, 1},   [SJ] = {1, 2, .5, 1},    [SK] = {0, 0, .5, 1},
    [SL] = {.5, 1, .5, 0},     [SM] = {1, 0, .5, 1},    [S_AS] = {0, 2, .55, 2}, [S_DS] = {0, 0, .55, 0},
    [S_X1] = {.55, 2, 1, 1.55}, [S_X2] = {.55, 0, 1, .45}, [S_BS] = {1, 1.55, 1, 1}, [S_CS] = {1, 1, 1, .45},
};
#define B(s) (1u << (s))
#define STD14 (B(SA) | B(SB) | B(SC) | B(SD) | B(SE) | B(SF) | B(SG1) | B(SG2) | B(SH) | B(SI) | B(SJ) | B(SK) | B(SL) | B(SM))

static uint32_t glyph(char ch) {
    switch (toupper((unsigned char)ch)) {
    case 'A': return B(SA) | B(SB) | B(SC) | B(SE) | B(SF) | B(SG1) | B(SG2);
    case 'B': return B(S_AS) | B(S_X1) | B(S_BS) | B(S_CS) | B(S_X2) | B(S_DS) | B(SE) | B(SF) | B(SG1) | B(SG2);
    case 'C': return B(SA) | B(SD) | B(SE) | B(SF);
    case 'D': return B(S_AS) | B(S_X1) | B(S_BS) | B(S_CS) | B(S_X2) | B(S_DS) | B(SE) | B(SF);
    case 'E': return B(SA) | B(SD) | B(SE) | B(SF) | B(SG1) | B(SG2);
    case 'F': return B(SA) | B(SE) | B(SF) | B(SG1) | B(SG2);
    case 'G': return B(SA) | B(SC) | B(SD) | B(SE) | B(SF) | B(SG2);
    case 'H': return B(SB) | B(SC) | B(SE) | B(SF) | B(SG1) | B(SG2);
    case 'I': return B(SA) | B(SD) | B(SI) | B(SL);
    case 'J': return B(SB) | B(SC) | B(SD) | B(SE);
    case 'K': return B(SE) | B(SF) | B(SG1) | B(SJ) | B(SM);
    case 'L': return B(SD) | B(SE) | B(SF);
    case 'M': return B(SB) | B(SC) | B(SE) | B(SF) | B(SH) | B(SJ);
    case 'N': return B(SB) | B(SC) | B(SE) | B(SF) | B(SH) | B(SM);
    case 'O': case '0': return B(SA) | B(SB) | B(SC) | B(SD) | B(SE) | B(SF);
    case 'P': return B(SA) | B(SB) | B(SE) | B(SF) | B(SG1) | B(SG2);
    case 'Q': return B(SA) | B(SB) | B(SC) | B(SD) | B(SE) | B(SF) | B(SM);
    case 'R': return B(SA) | B(SB) | B(SE) | B(SF) | B(SG1) | B(SG2) | B(SM);
    case 'S': case '5': return B(SA) | B(SC) | B(SD) | B(SF) | B(SG1) | B(SG2);
    case 'T': return B(SA) | B(SI) | B(SL);
    case 'U': return B(SB) | B(SC) | B(SD) | B(SE) | B(SF);
    case 'V': return B(SE) | B(SF) | B(SK) | B(SJ);
    case 'W': return B(SB) | B(SC) | B(SE) | B(SF) | B(SK) | B(SM);
    case 'X': return B(SH) | B(SJ) | B(SK) | B(SM);
    case 'Y': return B(SH) | B(SJ) | B(SL);
    case 'Z': return B(SA) | B(SD) | B(SJ) | B(SK);
    case '1': return B(SI) | B(SL);
    case '2': return B(SA) | B(SB) | B(SD) | B(SE) | B(SG1) | B(SG2);
    case '3': return B(SA) | B(SB) | B(SC) | B(SD) | B(SG2);
    case '4': return B(SB) | B(SC) | B(SF) | B(SG1) | B(SG2);
    case '6': return B(SA) | B(SC) | B(SD) | B(SE) | B(SF) | B(SG1) | B(SG2);
    case '7': return B(SA) | B(SB) | B(SC);
    case '8': return B(SA) | B(SB) | B(SC) | B(SD) | B(SE) | B(SF) | B(SG1) | B(SG2);
    case '9': return B(SA) | B(SB) | B(SC) | B(SD) | B(SF) | B(SG1) | B(SG2);
    case '-': return B(SG1) | B(SG2);
    default: return 0;
    }
}

static inline float clampf(float v, float lo, float hi) { return v < lo ? lo : v > hi ? hi : v; }

static inline void blend(int x, int y, rgb c, float a) {
    if (x < 0 || y < 0 || x >= W || y >= H || a <= 0) return;
    rgb *p = &canvas[y][x];
    p->r += (c.r - p->r) * a;
    p->g += (c.g - p->g) * a;
    p->b += (c.b - p->b) * a;
}

/* One LCD-style segment from (x0,y0) to (x1,y1) in pixels: thickness t, pointed
 * 45-degree ends pulled in by gap, anti-aliased by signed distance. */
static void segment(float x0, float y0, float x1, float y1, float t, float gap, rgb c, float alpha, int to_glow) {
    float dx = x1 - x0, dy = y1 - y0, L = sqrtf(dx * dx + dy * dy);
    if (L < 1e-3f) return;
    float ux = dx / L, uy = dy / L;
    int bx0 = (int)floorf(fminf(x0, x1) - t), bx1 = (int)ceilf(fmaxf(x0, x1) + t);
    int by0 = (int)floorf(fminf(y0, y1) - t), by1 = (int)ceilf(fmaxf(y0, y1) + t);
    for (int y = by0; y <= by1; y++)
        for (int x = bx0; x <= bx1; x++) {
            float px = x + .5f - x0, py = y + .5f - y0;
            float u = px * ux + py * uy, v = fabsf(-px * uy + py * ux);
            /* full width from gap to L-gap, 45-degree points reaching t/2 further out */
            float sd = fmaxf(v - t / 2, fmaxf((v - (u - gap + t / 2)) * .7071f, (v - (L - gap - u + t / 2)) * .7071f));
            float cov = clampf(.5f - sd, 0, 1);
            if (cov <= 0) continue;
            blend(x, y, c, cov * alpha);
            if (to_glow && x >= 0 && y >= 0 && x < W && y < H) glow[y][x] = fmaxf(glow[y][x], cov);
        }
}

typedef struct {
    float h;     /* glyph height in px */
    float w;     /* glyph width */
    float t;     /* segment thickness */
    float pitch; /* space between glyphs */
    int ghost;   /* draw unlit segments too */
} font;

static void seg_char(float x, float y, const font *f, char ch, rgb c, int to_glow) {
    uint32_t on = glyph(ch);
    float sx = f->w, sy = f->h / 2, gap = f->t * .5f + fmaxf(.4f, f->t * .15f);
    for (int s = 0; s < NSEG; s++) {
        int lit = (on >> s) & 1;
        if (!lit && !(f->ghost && (STD14 >> s & 1))) continue;
        const float *p = SEGP[s];
        segment(x + p[0] * sx, y + f->h - p[1] * sy, x + p[2] * sx, y + f->h - p[3] * sy, f->t, gap,
                lit ? c : C_GHOST, 1, lit && to_glow);
    }
}

static float text_width(const font *f, const char *s) {
    size_t n = strlen(s);
    return n ? n * f->w + (n - 1) * f->pitch : 0;
}

/* Draws s with its top edge at y, horizontally centred on cx. */
static void seg_text_c(float cx, float y, const font *f, const char *s, rgb c, int to_glow) {
    float x = cx - text_width(f, s) / 2;
    for (; *s; s++, x += f->w + f->pitch) seg_char(x, y, f, *s, c, to_glow);
}

static void fill_rect(float x0, float y0, float x1, float y1, rgb c, float a) {
    for (int y = (int)y0; y < (int)ceilf(y1); y++)
        for (int x = (int)x0; x < (int)ceilf(x1); x++) blend(x, y, c, a);
}

/* ---------- layout ---------- */

static const font F_TITLE = {.h = 48, .w = 25, .t = 5.5f, .pitch = 9, .ghost = 1};
static const font F_UNIT = {.h = 24, .w = 14, .t = 3, .pitch = 6, .ghost = 1};
static const font F_STATUS = {.h = 14, .w = 8, .t = 2, .pitch = 4, .ghost = 0};

#define TITLE_Y 48
#define UNIT_Y 116
#define BAR_Y 166
#define BAR_H 10
#define BAR_N 16
#define BAR_CW 13
#define BAR_GAP 4
#define STATUS_Y 188

static const char *unit_name = "DMTR-1";

static void draw_static(void) {
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) canvas[y][x] = C_BG, glow[y][x] = 0;

    /* four-part strip, like the encoder colours on OTTO's screens, all green here */
    for (int i = 0; i < 4; i++) fill_rect(i * 80 + 2, 0, i * 80 + 78, 3, C_GREEN, .8f);

    seg_text_c(W / 2.f, TITLE_Y, &F_TITLE, "BEEPBOOP", C_GREEN, 1);

    /* soft halo around the lit title segments: two box-blur passes of the mask */
    static float tmp[H][W];
    for (int pass = 0; pass < 2; pass++) {
        const int r = 4;
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                float s = 0;
                for (int k = -r; k <= r; k++) s += glow[y][x + k < 0 ? 0 : x + k >= W ? W - 1 : x + k];
                tmp[y][x] = s / (2 * r + 1);
            }
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                float s = 0;
                for (int k = -r; k <= r; k++) s += tmp[y + k < 0 ? 0 : y + k >= H ? H - 1 : y + k][x];
                glow[y][x] = s / (2 * r + 1);
            }
    }
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float g = glow[y][x] * .35f;
            canvas[y][x].r = fminf(255, canvas[y][x].r + C_GREEN.r * g);
            canvas[y][x].g = fminf(255, canvas[y][x].g + C_GREEN.g * g);
            canvas[y][x].b = fminf(255, canvas[y][x].b + C_GREEN.b * g);
        }
    /* redraw the lit title on top so the halo doesn't wash it out */
    seg_text_c(W / 2.f, TITLE_Y, &F_TITLE, "BEEPBOOP", C_GREEN, 0);

    seg_text_c(W / 2.f, UNIT_Y, &F_UNIT, unit_name, C_MINT, 0);

}

/* Busy bar: a bright cell sweeping back and forth with a fading tail. */
/* final: 0 sweeping, 1 full bar "STARTING OTTO", 2 "NO OTTO". otto: sweeping, OTTO is loading. */
static void draw_bar(int frame, int final, int otto) {
    const float total = BAR_N * BAR_CW + (BAR_N - 1) * BAR_GAP;
    const float x0 = (W - total) / 2;
    fill_rect(0, BAR_Y - 2, W, STATUS_Y + F_STATUS.h + 3, C_BG, 1);
    int period = 2 * (BAR_N - 1);
    int ph = frame % period, pos = ph < BAR_N ? ph : period - ph;
    for (int i = 0; i < BAR_N; i++) {
        float x = x0 + i * (BAR_CW + BAR_GAP);
        fill_rect(x, BAR_Y, x + BAR_CW, BAR_Y + BAR_H, C_CELL, 1);
        float a;
        if (final) a = 1;
        else {
            int d = abs(i - pos);
            a = d == 0 ? 1 : d == 1 ? .45f : d == 2 ? .18f : 0;
        }
        if (a > 0) fill_rect(x, BAR_Y, x + BAR_CW, BAR_Y + BAR_H, final ? C_MINT : C_GREEN, a);
    }
    seg_text_c(W / 2.f, STATUS_Y, &F_STATUS, final == 2 ? "NO OTTO - SEE MANUAL" : final || otto ? "STARTING OTTO" : "BOOTING",
               final == 2 ? C_RED : C_MID, 0);
}

/* Loads a PNG into the canvas, scaled to fit (aspect kept) and centred on black.
 * Returns 0 on success. */
static int load_image(const char *path) {
    int iw, ih, n;
    unsigned char *px = stbi_load(path, &iw, &ih, &n, 3);
    if (!px) return -1;
    float sc = fminf((float)W / iw, (float)H / ih);
    int dw = (int)(iw * sc + .5f), dh = (int)(ih * sc + .5f), ox = (W - dw) / 2, oy = (H - dh) / 2;
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            rgb c = {0, 0, 0};
            if (x >= ox && x < ox + dw && y >= oy && y < oy + dh) {
                int sx = (int)((x - ox) / sc), sy = (int)((y - oy) / sc);
                if (sx >= iw) sx = iw - 1;
                if (sy >= ih) sy = ih - 1;
                const unsigned char *p = px + ((size_t)sy * iw + sx) * 3;
                c = (rgb){p[0], p[1], p[2]};
            }
            canvas[y][x] = c;
        }
    stbi_image_free(px);
    return 0;
}

/* ---------- output ---------- */

static int write_ppm(const char *path) {
    FILE *f = fopen(path, "wb");
    if (!f) { perror(path); return 1; }
    fprintf(f, "P6\n%d %d\n255\n", W, H);
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            unsigned char px[3] = {(unsigned char)clampf(canvas[y][x].r + .5f, 0, 255),
                                   (unsigned char)clampf(canvas[y][x].g + .5f, 0, 255),
                                   (unsigned char)clampf(canvas[y][x].b + .5f, 0, 255)};
            fwrite(px, 1, 3, f);
        }
    return fclose(f) ? 1 : 0;
}

typedef struct {
    uint8_t *mem;
    size_t len;
    struct fb_var_screeninfo var;
    struct fb_fix_screeninfo fix;
} fb_t;

static int fb_open(fb_t *fb, const char *dev) {
    int fd = open(dev, O_RDWR);
    if (fd < 0) { perror(dev); return -1; }
    if (ioctl(fd, FBIOGET_VSCREENINFO, &fb->var) || ioctl(fd, FBIOGET_FSCREENINFO, &fb->fix)) {
        perror("fb ioctl");
        close(fd);
        return -1;
    }
    fb->len = fb->fix.smem_len;
    fb->mem = mmap(NULL, fb->len, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    close(fd);
    if (fb->mem == MAP_FAILED) { perror("mmap"); return -1; }
    if (fb->var.bits_per_pixel != 16 && fb->var.bits_per_pixel != 24 && fb->var.bits_per_pixel != 32) {
        fprintf(stderr, "unsupported %u bpp\n", fb->var.bits_per_pixel);
        return -1;
    }
    return 0;
}

static inline uint32_t chan(float v, const struct fb_bitfield *bf) {
    uint32_t max = (1u << bf->length) - 1;
    return ((uint32_t)(clampf(v, 0, 255) * max / 255.f + .5f)) << bf->offset;
}

/* Copies canvas rows y0..y1 to the framebuffer, nearest-scaled if the fb isn't 320x240. */
static void fb_blit(fb_t *fb, int y0, int y1) {
    unsigned xres = fb->var.xres, yres = fb->var.yres, bpp = fb->var.bits_per_pixel / 8;
    for (unsigned fy = 0; fy < yres; fy++) {
        int cy = (int)(fy * H / yres);
        if (cy < y0 || cy >= y1) continue;
        uint8_t *row = fb->mem + (size_t)(fy + fb->var.yoffset) * fb->fix.line_length + (size_t)fb->var.xoffset * bpp;
        for (unsigned fx = 0; fx < xres; fx++) {
            const rgb *p = &canvas[cy][fx * W / xres];
            uint32_t v = chan(p->r, &fb->var.red) | chan(p->g, &fb->var.green) | chan(p->b, &fb->var.blue);
            if (bpp == 2) ((uint16_t *)row)[fx] = (uint16_t)v;
            else if (bpp == 4) ((uint32_t *)row)[fx] = v;
            else row[fx * 3] = v, row[fx * 3 + 1] = v >> 8, row[fx * 3 + 2] = v >> 16;
        }
    }
    msync(fb->mem, fb->len, MS_ASYNC);
}

static int otto_running(void) {
    DIR *d = opendir("/proc");
    if (!d) return 0;
    struct dirent *e;
    int found = 0;
    while (!found && (e = readdir(d))) {
        if (!isdigit((unsigned char)e->d_name[0])) continue;
        char path[300], comm[32] = "";
        snprintf(path, sizeof path, "/proc/%s/comm", e->d_name);
        FILE *f = fopen(path, "r");
        if (!f) continue;
        if (fgets(comm, sizeof comm, f)) found = strcmp(comm, "otto\n") == 0;
        fclose(f);
    }
    closedir(d);
    return found;
}

/* PiTFT framebuffer index from sysfs driver names, or -1. */
static int find_pitft(void) {
    for (int i = 0; i < 8; i++) {
        char path[64], name[64] = "";
        snprintf(path, sizeof path, "/sys/class/graphics/fb%d/name", i);
        FILE *f = fopen(path, "r");
        if (!f) continue;
        if (!fgets(name, sizeof name, f)) name[0] = 0;
        fclose(f);
        if (strstr(name, "ili9340") || strstr(name, "mi0283qt") || strstr(name, "yx240qv29")) return i;
    }
    return -1;
}

/* Keeps the kernel text console from drawing over the splash (and later OTTO): consoles
 * mapped to our framebuffer move to another framebuffer (HDMI) if there is one, otherwise
 * fbcon is unbound from the VTs. Needs root; failures are only logged. */
static void move_console_off(int fd, int idx) {
    int other = -1;
    for (int i = 0; i < 8 && other < 0; i++) {
        char path[64];
        snprintf(path, sizeof path, "/sys/class/graphics/fb%d", i);
        if (i != idx && access(path, F_OK) == 0) other = i;
    }
    int moved = 0, mapped = 0;
    for (unsigned con = 1; con <= 63; con++) {
        struct fb_con2fbmap m = {.console = con};
        if (ioctl(fd, FBIOGET_CON2FBMAP, &m) || (int)m.framebuffer != idx) continue;
        mapped++;
        if (other >= 0) {
            m.framebuffer = other;
            if (ioctl(fd, FBIOPUT_CON2FBMAP, &m) == 0) moved++;
        }
    }
    if (mapped && moved == mapped) {
        fprintf(stderr, "beepboop-splash: text console moved to fb%d\n", other);
        return;
    }
    if (!mapped) return;
    /* no other framebuffer: unbind fbcon ("frame buffer device") from the VTs */
    for (int i = 0; i < 8; i++) {
        char path[80], name[80] = "";
        snprintf(path, sizeof path, "/sys/class/vtconsole/vtcon%d/name", i);
        FILE *f = fopen(path, "r");
        if (!f) continue;
        if (!fgets(name, sizeof name, f)) name[0] = 0;
        fclose(f);
        if (!strstr(name, "frame buffer")) continue;
        snprintf(path, sizeof path, "/sys/class/vtconsole/vtcon%d/bind", i);
        f = fopen(path, "w");
        if (f && fputs("0", f) >= 0 && fclose(f) == 0) fprintf(stderr, "beepboop-splash: text console unbound from fb%d\n", idx);
        else {
            if (f) fclose(f);
            fprintf(stderr, "beepboop-splash: can't unbind the text console: %s\n", strerror(errno));
        }
    }
}

static volatile sig_atomic_t stop;
static void on_signal(int s) { (void)s; stop = 1; }

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec / 1e9;
}

int main(int argc, char **argv) {
    const char *dev = "/dev/fb1", *ppm = NULL, *image = "/etc/beepboop/splash.png";
    int frame = 12, final = 0, hold = 0, find = 0, keep_console = 0;
    static char found_dev[32];
    double timeout = 120;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--ppm") && i + 1 < argc) ppm = argv[++i];
        else if (!strcmp(argv[i], "--frame") && i + 1 < argc) frame = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--image") && i + 1 < argc) image = argv[++i];
        else if (!strcmp(argv[i], "--final")) final = 1;
        else if (!strcmp(argv[i], "--find")) find = 1;
        else if (!strcmp(argv[i], "--keep-console")) keep_console = 1;
        else if (!strcmp(argv[i], "--hold")) hold = 1;
        else if (!strcmp(argv[i], "--timeout") && i + 1 < argc) timeout = atof(argv[++i]);
        else if (!strcmp(argv[i], "--unit") && i + 1 < argc) unit_name = argv[++i];
        else if (argv[i][0] != '-') dev = argv[i];
        else { fprintf(stderr, "usage: %s [--image FILE|none] [--ppm FILE [--frame N|--final]] [--hold] [--timeout S] [--unit NAME] [--keep-console] [/dev/fbN|--find]\n", argv[0]); return 2; }
    }

    int have_image = strcmp(image, "none") != 0 && access(image, R_OK) == 0;
    if (have_image && load_image(image)) {
        fprintf(stderr, "beepboop-splash: can't read %s (%s), using the built-in screen\n", image, stbi_failure_reason());
        have_image = 0;
    }
    if (!have_image) draw_static();
    if (ppm) {
        if (!have_image) draw_bar(frame, final, 0);
        return write_ppm(ppm);
    }

    signal(SIGTERM, on_signal);
    signal(SIGINT, on_signal);
    if (find) {
        int idx = -1;
        for (int i = 0; i < 600 && !stop && (idx = find_pitft()) < 0; i++) usleep(50 * 1000);
        if (idx < 0) { fprintf(stderr, "beepboop-splash: no PiTFT framebuffer after 30 s\n"); return 1; }
        snprintf(found_dev, sizeof found_dev, "/dev/fb%d", idx);
        dev = found_dev;
        /* sysfs entry comes first, the /dev node a moment later */
        for (int i = 0; i < 100 && access(dev, W_OK) != 0; i++) usleep(20 * 1000);
    }

    fb_t fb;
    if (fb_open(&fb, dev)) return 1;
    if (!keep_console) {
        int fd = open(dev, O_RDWR);
        if (fd >= 0) {
            move_console_off(fd, atoi(dev + strcspn(dev, "0123456789")));
            close(fd);
        }
    }
    if (have_image) {
        fb_blit(&fb, 0, H);
        return 0;
    }
    /* Keep sweeping until OTTO actually draws (it starts several seconds before its first
     * frame on a Pi 2B). OTTO's first frame is spotted by watching a few framebuffer rows
     * outside the bar for changes; then we stop without touching the screen again. */
    static const int probe_rows[] = {20, 70, 130, 215};
    enum { NPROBE = sizeof probe_rows / sizeof probe_rows[0] };
    static uint8_t probe[NPROBE][W * 4];
    size_t row_bytes = (size_t)fb.var.xres * (fb.var.bits_per_pixel / 8);
    if (row_bytes > sizeof probe[0]) row_bytes = sizeof probe[0];
    uint8_t *rows[NPROBE];
    for (int i = 0; i < NPROBE; i++)
        rows[i] = fb.mem + (size_t)(probe_rows[i] * fb.var.yres / H + fb.var.yoffset) * fb.fix.line_length +
                  (size_t)fb.var.xoffset * (fb.var.bits_per_pixel / 8);

    double t0 = now(), otto_since = 0;
    int otto = 0;
    draw_bar(0, 0, 0);
    fb_blit(&fb, 0, H);
    for (int i = 0; i < NPROBE; i++) memcpy(probe[i], rows[i], row_bytes);
    for (int f = 1; !stop; f++) {
        usleep(70 * 1000); /* ~14 fps: plenty for a sweep, light on a Pi 2B over SPI */
        if (!hold) {
            for (int i = 0; i < NPROBE; i++)
                if (memcmp(probe[i], rows[i], row_bytes)) return 0; /* OTTO is drawing */
            if (f % 4 == 0) {
                if (!otto && otto_running()) otto = 1, otto_since = now();
                if (!otto && now() - t0 > timeout) { final = 2; break; }
                /* OTTO running but never drew (no screen, or it hung): leave the full bar */
                if (otto && now() - otto_since > 60) { final = 1; break; }
            }
        }
        draw_bar(f, 0, otto);
        fb_blit(&fb, BAR_Y - 2, STATUS_Y + (int)F_STATUS.h + 3);
    }
    if (stop) return 0; /* stopped from outside: OTTO may own the screen, don't paint */
    draw_bar(0, final, 0);
    fb_blit(&fb, BAR_Y - 2, STATUS_Y + (int)F_STATUS.h + 3);
    return 0;
}
