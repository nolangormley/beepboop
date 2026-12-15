#!/bin/sh
# Cross-compile the splash for the Pi (static armhf, runs on any Pi 2B..5 32/64-bit userland
# that can run armhf). Needs arm-linux-gnueabihf-gcc (Ubuntu/Debian: gcc-arm-linux-gnueabihf).
# Output: beepboop-splash.armhf next to this script (committed, so the Pi needs no compiler).
# For a desktop build and mockups:  cc -O2 -o beepboop-splash beepboop-splash.c -lm
set -eu
cd "$(dirname "$0")"
arm-linux-gnueabihf-gcc -O2 -march=armv7-a -mfpu=neon-vfpv4 -mfloat-abi=hard -static -s \
    -Wno-unused-function -o beepboop-splash.armhf beepboop-splash.c -lm
echo "wrote $(pwd)/beepboop-splash.armhf"
