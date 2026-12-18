#!/bin/sh
# Make room for the writable BEEPBOOP data partition in an SD card image of the Pi.
#
# Shrinks the root partition (2) to ROOT_SIZE, adds an empty partition 3 in the rest of the card and
# mounts it at /data in the image's fstab (nofail, so the Pi boots before it is formatted).
# Only the start of the image changes: write back the first "write back" bytes it prints, then run
# format-data-partition.sh on the Pi to format partition 3 and copy OTTO's data to /data/otto.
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
trap 'umount /mnt/root 2>/dev/null || true; losetup -d "$root" 2>/dev/null || true' EXIT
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

echo "== fstab"
root=$(loop_at "$p2_start" "$new_p2_size")
mkdir -p /mnt/root
mount "$root" /mnt/root
mkdir -p /mnt/root/data
grep -q "LABEL=bbdata" /mnt/root/etc/fstab ||
    echo "LABEL=bbdata  /data  ext4  defaults,noatime,nofail  0  2" >> /mnt/root/etc/fstab
umount /mnt/root
losetup -d "$root"
trap - EXIT
mib=$(( (p3_start * 512 + 1048575) / 1048576 ))
echo "== done. write back: the first $mib MiB of $img (dd ... bs=1m count=$mib), then run format-data-partition.sh on the Pi"
