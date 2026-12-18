#!/bin/sh
# Package the Pi install bundle on the build machine.
# Usage: firmware/pi/make-bundle.sh <otto-armhf binary> [otto source dir]
# Writes beepboop-pi-bundle.tar.gz in the current directory.
set -eu
bin=$1
otto=${2:-$(dirname "$0")/../../otto}
pi=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d ./bundle.XXXXXX)
trap 'rm -rf "$work"' EXIT

mkdir -p "$work/beepboop/otto" "$work/beepboop/pi"
cp "$bin" "$work/beepboop/otto/otto"
cp -r "$otto/resources" "$otto/data" "$work/beepboop/otto/"
cp "$pi/beepboop-keys.py" "$pi/beepboop-keys.service" "$pi/beepboop-otto.service" "$pi/otto-run.sh" \
    "$pi/beepboop-readonly" "$pi/beepboop.default" "$work/beepboop/pi/"
cp -r "$pi/sd" "$work/beepboop/pi/"
cp -r "$pi/splash" "$work/beepboop/pi/"
cp "$pi/install.sh" "$work/beepboop/"
COPYFILE_DISABLE=1 tar -czf beepboop-pi-bundle.tar.gz -C "$work" beepboop
echo "wrote beepboop-pi-bundle.tar.gz"
