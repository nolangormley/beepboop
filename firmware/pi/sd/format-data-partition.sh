#!/bin/sh
# Format BEEPBOOP's data partition (made by add-data-partition.sh) and move OTTO's data onto it.
# Run on the Pi, once, with the root still writable:  sudo sh format-data-partition.sh
set -eu
[ "$(id -u)" -eq 0 ] || { echo "run with sudo"; exit 1; }
dev=/dev/mmcblk0p3
user=${SUDO_USER:-beep}
[ -b "$dev" ] || { echo "no $dev: run add-data-partition.sh on the card image first"; exit 1; }
if [ -n "$(blkid -o value -s TYPE "$dev" 2>/dev/null)" ]; then
    echo "$dev already has a file system: $(blkid "$dev")"
else
    mkfs.ext4 -q -L bbdata "$dev"
fi
mkdir -p /data
findmnt -n /data >/dev/null || mount /data
mkdir -p /data/otto
systemctl stop beepboop-otto
cp -an /opt/beepboop/otto/data/. /data/otto/
chown -R "$user:$user" /data/otto
du -sh /data/otto
systemctl start beepboop-otto
echo "== done. OTTO now keeps its data in /data/otto"
