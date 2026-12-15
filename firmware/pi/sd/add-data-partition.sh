#!/bin/sh
# Add the writable BEEPBOOP data partition to an SD card image of the Pi.
#
# Shrinks the root partition (2) to ROOT_SIZE, adds partition 3 (ext4, label "bbdata") in the rest of
# the card, mounts it at /data in the image's fstab, and copies OTTO's data to /data/otto.
# The card's root can then be made read-only (beepboop-readonly on) without losing recordings or settings.
#
# Runs in a privileged Linux container (it needs loop devices), on a copy of the card image:
#   docker run --rm --privileged -v "$PWD":/work -w /work debian:bookworm \
#     sh firmware/pi/sd/add-data-partition.sh beepboop.img 8G
set -eu
img=$1
root_size=${2:-8G}
[ -f "$img" ] || { echo "no image $img"; exit 1; }

command -v sfdisk >/dev/null && command -v resize2fs >/dev/null ||
    { apt-get update -qq && apt-get install -y -qq fdisk e2fsprogs >/dev/null; }

part_field() { sfdisk -d "$img" | grep "^$img$1 " | sed -n "s/.*$2= *\([0-9]*\).*/\1/p"; }
p2_start=$(part_field 2 start)
p2_size=$(part_field 2 size)
[ -n "$p2_start" ] || { echo "no partition 2 in $img"; exit 1; }
[ -z "$(part_field 3 start)" ] || { echo "$img already has a partition 3"; exit 1; }
total=$(( $(stat -c %s "$img") / 512 ))

loop_at() { losetup -f --show -o $(( $1 * 512 )) --sizelimit $(( $2 * 512 )) "$img"; }

echo "== check and shrink the root file system to $root_size"
root=$(loop_at "$p2_start" "$p2_size")
trap 'umount /mnt/root /mnt/data 2>/dev/null || true; losetup -d "$root" 2>/dev/null || true' EXIT
e2fsck -f -y "$root"
resize2fs "$root" "$root_size"
fs_blocks=$(dumpe2fs -h "$root" 2>/dev/null | sed -n 's/^Block count: *//p')
fs_block_size=$(dumpe2fs -h "$root" 2>/dev/null | sed -n 's/^Block size: *//p')
losetup -d "$root"

# New partition 2 ends on a 4 MiB boundary after the file system; partition 3 fills the rest
align=8192
new_p2_size=$(( (fs_blocks * fs_block_size / 512 + align - 1) / align * align ))
p3_start=$(( p2_start + new_p2_size ))
p3_size=$(( (total - p3_start) / align * align ))
[ "$p3_size" -gt $(( 1024 * 1024 * 2 )) ] || { echo "less than 1 GB left for the data partition"; exit 1; }

echo "== partitions: root ${new_p2_size} sectors, data ${p3_size} sectors"
sfdisk -d "$img" > /tmp/table
sed -i "s|^\($img\)2 : start= *$p2_start, size= *$p2_size,|\12 : start=$p2_start, size=$new_p2_size,|" /tmp/table
echo "${img}3 : start=$p3_start, size=$p3_size, type=83" >> /tmp/table
sfdisk --no-reread "$img" < /tmp/table

echo "== format the data partition"
data=$(loop_at "$p3_start" "$p3_size")
mkfs.ext4 -q -L bbdata "$data"
root=$(loop_at "$p2_start" "$new_p2_size")
mkdir -p /mnt/root /mnt/data
mount "$root" /mnt/root
mount "$data" /mnt/data

echo "== fstab and OTTO's data"
mkdir -p /mnt/root/data
grep -q "LABEL=bbdata" /mnt/root/etc/fstab ||
    echo "LABEL=bbdata  /data  ext4  defaults,noatime  0  2" >> /mnt/root/etc/fstab
owner=$(stat -c %u:%g /mnt/root/opt/beepboop/otto 2>/dev/null || echo 1000:1000)
mkdir -p /mnt/data/otto
[ -d /mnt/root/opt/beepboop/otto/data ] && cp -a /mnt/root/opt/beepboop/otto/data/. /mnt/data/otto/
chown -R "$owner" /mnt/data/otto
du -sh /mnt/data/otto
umount /mnt/data /mnt/root
losetup -d "$data" "$root"
trap - EXIT
echo "== done. Write $img back to the card."
