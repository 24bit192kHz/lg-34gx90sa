# Hardware

| Field | Value |
|---|---|
| Model | `34GX90SA-WB.AMILMSN` |
| Product family | LG GX90SA / 34-inch OLED monitor |
| Panel | OLED, 34-inch class |
| System-on-chip | Realtek RTD2885P (`KID24UA1`) |
| CPU | 4× ARM Cortex-A73 (ARMv8-A), 1.8 GHz max, 540 MHz min, r1p0 |
| CPU architecture | aarch64 kernel; 32-bit ARM userspace |
| GPU | ARM Mali-G57, 1 core, r0p1 |
| Kernel | Linux 5.4.96-223.29.1.oeta.kid24u.oled.1 |
| Memory | 1,756,200 kB (~1.72 GiB) RAM, 599 MiB swap |
| Storage | 15,634,268,160-byte eMMC (30,535,680 sectors; about 15.6 GB) |
| Display | 34-inch OLED, 3440×1440 (21:9), 240 Hz, HDR, VRR capable |
| Panel size | 800 × 330 mm (34-inch class) |
| Display link | DisplayPort; host reports 3440×1440 @ 240.09 Hz; device DPRX reports 240.21 Hz |
| UI framebuffer | 1920×1608 (mode `1920x804p-64`); this is the webOS UI plane, not the panel mode |
| Tuner | None; the device reports `tunerless` and `monitor` |
| Wi-Fi | 5 GHz 802.11ax (Wi-Fi 6) capable; `wlan0` |
| Bluetooth | Supported; `webos-bluetooth-service` |
| Wired | No built-in Ethernet port reported |

## Platform notes

- The CPU is four ARM Cortex-A73 cores (ARMv8-A) running up to 1.8 GHz, with a
  540 MHz minimum. The kernel is 64-bit aarch64, but most user-space software
  is 32-bit ARM.
- The GPU is a single-core ARM Mali-G57 (r0p1) exposed through the `mali0`
  device.
- The device reports 60 MMC partitions plus device-mapper devices. The system
  images use dm-verity and A/B slots.
- The display is a 34-inch OLED panel at 3440×1440 (21:9), 240 Hz, with HDR and
  VRR capability. The connected host reports 3440×1440 @ 240.09 Hz; the device's
  DisplayPort receiver reports 240.21 Hz.
- The webOS UI framebuffer is 1920×1608 (mode `1920x804p-64`). That is a UI
  plane, not the panel's native mode.
- The model is a monitor/TV hybrid: it has webOS apps and networking, but no
  tuner.

## Measurement sources

- `/proc/cpuinfo`, `lscpu`, `/proc/meminfo`, `/proc/partitions`,
  `/proc/cmdline`
- `/sys/class/block/*/size`
- `/sys/class/misc/mali0/device/gpuinfo`
- `/sys/class/graphics/fb0/*`
- `dmesg` display/DPRX lines
- connected host's display server and DRM mode list (panel mode)
- `uname -a`, `df -h`, `mount`
- device-tree `model` and `compatible`
- webOS system properties and build strings

Values were observed on webOS 9.1.1. Different firmware versions may report
different strings or partition sizes.
