// BEEPBOOP: QMK keymap for the Pico (RP2040). Compiles against QMK master (Dec 2026); untested on hardware.
// Sends the keycodes OTTO's pi2 evdev input expects (see otto BUILD.md "Input: USB keyboard / Pico with QMK").
// LAYOUT arguments are in MATRIX order: R0 C0..C5, R1 C0..C5, ... (key names in the comments).
#include QMK_KEYBOARD_H
#include "host.h"
#include "uart.h"
#include "analog.h"

enum layers { BASE, FN };

// piano keys, pitch order C..D#' = OTTO seq/piano keys 0..15
#define SQ0  LALT(KC_Q)
#define SQ1  LALT(KC_W)
#define SQ2  LALT(KC_E)
#define SQ3  LALT(KC_R)
#define SQ4  LALT(KC_T)
#define SQ5  LALT(KC_Y)
#define SQ6  LALT(KC_U)
#define SQ7  LALT(KC_I)
#define SQ8  LALT(KC_O)
#define SQ9  LALT(KC_P)
#define SQ10 LALT(KC_C)
#define SQ11 LALT(KC_V)
#define SQ12 LALT(KC_B)
#define SQ13 LALT(KC_N)
#define SQ14 LALT(KC_M)
#define SQ15 LALT(KC_COMM)
// channel keys 0..9 (FN layer, on the white keys)
#define CH0 LALT(KC_3)
#define CH1 LALT(KC_4)
#define CH2 LALT(KC_6)
#define CH3 LALT(KC_7)
#define CH4 LALT(KC_8)
#define CH5 LALT(KC_S)
#define CH6 LALT(KC_D)
#define CH7 LALT(KC_G)
#define CH8 LALT(KC_H)
#define CH9 LALT(KC_J)

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    // BASE
    //  L1 Play   C      E      G      B      D'
    //  L2 Rec    D      F      A      C'     E' Shift
    //  L3 Plus   C#     D#     F#     A#     C#'
    //  L4 Minus  L6 Fn  F2 Syn G#     F5 FX1 D#'
    //  L5 Master F1 Arp F3 Env F4 Voi F6 FX2 F7 Sends
    [BASE] = LAYOUT(
        KC_P,    SQ0,     SQ4,     SQ7,     SQ11,    SQ14,
        KC_F5,   SQ2,     SQ5,     SQ9,     SQ12,    KC_LSFT,
        KC_UP,   SQ1,     SQ3,     SQ6,     SQ10,    SQ13,
        KC_DOWN, MO(FN),  KC_2,    SQ8,     KC_5,    SQ15,
        KC_M,    KC_1,    KC_3,    KC_4,    KC_6,    KC_7
    ),
    // FN (hold L6)
    //  white keys = channels 0-9; black keys = Page A-D, Sigma, Omega, Twist 1; L1 = Twist 2
    //  F1..F7 = Slots, Sequencer, Sampler, Looper, Mixer, Settings, External
    [FN] = LAYOUT(
        KC_F11,  CH0,     CH2,     CH4,     CH6,     CH8,
        _______, CH1,     CH3,     CH5,     CH7,     CH9,
        _______, KC_Z,    KC_X,    KC_C,    KC_F8,   KC_F9,
        _______, _______, KC_F1,   KC_V,    KC_F4,   KC_F10,
        _______, KC_8,    KC_F2,   KC_F3,   KC_F6,   KC_F7
    )
};

// encoders left to right = OTTO blue, green, yellow, red; clockwise = +1
#if defined(ENCODER_MAP_ENABLE)
const uint16_t PROGMEM encoder_map[][NUM_ENCODERS][NUM_DIRECTIONS] = {
    [BASE] = { ENCODER_CCW_CW(KC_A, KC_Q), ENCODER_CCW_CW(KC_S, KC_W), ENCODER_CCW_CW(KC_D, KC_E), ENCODER_CCW_CW(KC_F, KC_R) },
    [FN]   = { ENCODER_CCW_CW(KC_A, KC_Q), ENCODER_CCW_CW(KC_S, KC_W), ENCODER_CCW_CW(KC_D, KC_E), ENCODER_CCW_CW(KC_F, KC_R) },
};
#endif

// encoder push switches (KY-040 SW) are on their own pins, outside the matrix
static const pin_t    enc_sw[4] = {GP15, GP18, GP21, GP27};
static const uint16_t enc_kc[4] = {LCTL(KC_Q), LCTL(KC_W), LCTL(KC_E), LCTL(KC_R)};
static bool           enc_last[4];
static uint16_t       enc_t[4];

// ---- serial link to the Pi (v3.13) ----
// The Pico isn't plugged into the Pi any more: every keyboard report also goes out on
// UART0 (GP0 TX -> Pi GPIO15/RXD pin 10, GP1 RX <- Pi GPIO14/TXD pin 8), 115200 8N1.
// Frame (10 bytes): 0xB0 0x0B mods k0 k1 k2 k3 k4 k5 xor(mods..k5).
// beepboop-keys on the Pi turns the frames back into key presses (firmware/pi/).
// USB still works as normal when the Pico is plugged into a computer.
static host_driver_t *usb_driver;
static host_driver_t  link_driver;

static void link_send_keyboard(report_keyboard_t *r) {
    uint8_t f[10] = {0xB0, 0x0B, r->mods};
    uint8_t x     = r->mods;
    for (int i = 0; i < 6; i++) {
        f[3 + i] = r->keys[i];
        x ^= r->keys[i];
    }
    f[9] = x;
    uart_transmit(f, sizeof f);
    usb_driver->send_keyboard(r);
}

// Battery sense: pack voltage (after the power switch) through 120k / 33k into GP28.
// Once a second, frame (10 bytes): 0xB0 0x0C lo hi 0 0 0 0 0 xor(lo..), where lo/hi is the
// average 10-bit ADC reading (0-1023 = 0-3.3 V at the pin). The Pi scales it to pack volts.
#define BATTERY_PIN GP28
#define BATTERY_PERIOD_MS 1000
static uint16_t battery_t;

static void link_send_battery(void) {
    uint32_t sum = 0;
    for (int i = 0; i < 8; i++) sum += analogReadPin(BATTERY_PIN);
    uint16_t raw = sum / 8;
    uint8_t  f[10] = {0xB0, 0x0C, raw & 0xFF, raw >> 8};
    f[9] = f[2] ^ f[3];
    uart_transmit(f, sizeof f);
}

// QMK sets its USB host driver after keyboard_post_init_user, so wrap the driver from the main loop.
void housekeeping_task_user(void) {
    if (timer_elapsed(battery_t) >= BATTERY_PERIOD_MS) {
        battery_t = timer_read();
        link_send_battery();
    }
    if (host_get_driver() == &link_driver) return;
    usb_driver                = host_get_driver();
    link_driver               = *usb_driver;
    link_driver.send_keyboard = link_send_keyboard;
    host_set_driver(&link_driver);
}

void keyboard_post_init_user(void) {
    uart_init(115200);

    for (int i = 0; i < 4; i++) {
        gpio_set_pin_input_high(enc_sw[i]);
        enc_last[i] = true;
    }
}

void matrix_scan_user(void) {
    for (int i = 0; i < 4; i++) {
        bool v = gpio_read_pin(enc_sw[i]);
        if (v != enc_last[i] && timer_elapsed(enc_t[i]) > 20) {   // 20 ms debounce
            enc_t[i]    = timer_read();
            enc_last[i] = v;
            if (!v) tap_code16(enc_kc[i]);                         // pressed (active low)
        }
    }
}
