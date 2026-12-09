# Storage and partitions

The device uses a 15.6 GB eMMC with 60 MMC partitions and device-mapper
mappings. The read-only system images are verified with dm-verity; the writable
data areas are ext4.

## Main partition layout

| Partition | Size | Role |
|---|---:|---|
| `mmcblk0` | 15.6 GB | whole eMMC |
| `mmcblk0p6`, `p7` | 20 MiB each | small boot/parameter partitions |
| `mmcblk0p21`, `p22` | 24 MiB each | A/B small images |
| `mmcblk0p29`, `p41` | 2,416,384 KiB each | A/B system images |
| `mmcblk0p36`, `p37`, `p48`, `p49` | 512 MiB each | A/B larger images |
| `mmcblk0p54` | 600 MiB | snapshot/resume area |
| `mmcblk0p55` | 250 MiB | snapshot/resume area |
| `mmcblk0p58` | 112 MiB | database area (`/mnt/lg/db8`, `/var/db`) |
| `mmcblk0p59` | 1,000 MiB | data area (`/var`, `/home`, `/mnt/lg/*`) |
| `mmcblk0p60` | 6.2 GB | app/media area (`/media`, `/mnt/lg/appstore`) |

## Verified system images

The read-only system images follow a linear + dm-verity pattern:

| Image | Linear device | Verity device | Mount |
|---|---|---|---|
| System image | `dm-0` | `dm-1` | `/` (squashfs, read-only) |
| Fonts | `dm-2` | `dm-3` | `/mnt/fonts`, `/usr/share/fonts` |
| `otncabi` | `dm-4` | `dm-5` | `/mnt/otncabi` |
| `otycabi` | `dm-6` | `dm-7` | `/mnt/otycabi` |
| `bsppart` | `dm-8` | `dm-9` | `/overlay/bsppart` |

`/etc`, `/lib`, `/mnt`, `/usr`, and `/var` are overlay mounts whose lower layer
is the read-only `bsppart` image. `/var` is also an ext4 mount on
`mmcblk0p59`, so it is writable. `/usr`, `/lib`, and `/etc` are read-only from
the device's perspective.

## Mount summary

| Mount | Type | Device | Notes |
|---|---|---|---|
| `/` | squashfs | `/dev/dm-1` | read-only system image, 1.4 GB |
| `/var` | ext4 | `/dev/mmcblk0p59` | writable, about 966 MB |
| `/media` | ext4 | `/dev/mmcblk0p60` | writable, about 5.7 GB |
| `/mnt/lg/db8` | ext4 | `/dev/mmcblk0p58` | database area |
| `/mnt/lg/appstore` | ext4 | `/dev/mmcblk0p60` | app store/preload |
| `/mnt/fonts` | squashfs | `/dev/dm-3` | read-only fonts |
| `/mnt/otncabi` | squashfs | `/dev/dm-5` | read-only preloaded apps |
| `/mnt/otycabi` | squashfs | `/dev/dm-7` | read-only small partition |
| `/overlay/bsppart` | squashfs | `/dev/dm-9` | read-only lower layer |

## A/B slots

The device exposes paired system and data images (`p29`/`p41`, `p36`/`p37`,
`p48`/`p49`). This allows the bootloader to fall back to a known-good slot.
The active slot is selected by the bootloader and recorded in the kernel
command line.

## Safety

The system images are dm-verity protected and mounted read-only. Writing to
them, or using tools that change immutable attributes, can make the device
unbootable. The inventory in this repository is metadata only; it does not
contain partition images or write instructions.
