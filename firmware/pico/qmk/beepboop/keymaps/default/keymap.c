// BEEPBOOP DMTR-1: QMK keymap for the Pico (RP2040). DRAFT, not compiled yet.
// Sends the keycodes OTTO's pi2 evdev input expects (see otto BUILD.md "Input: USB keyboard / Pico with QMK").
// LAYOUT arguments are in MATRIX order: R0 C0..C5, R1 C0..C5, ... (key names in the comments).
#include QMK_KEYBOARD_H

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

void keyboard_post_init_user(void) {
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
