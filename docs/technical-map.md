# Technical map — LG 34GX90SA

This document is the complete technical picture of the device: what it is, how
it boots, what runs, how the software is organized, and where its privilege
boundaries are. It is written as device documentation.

## Scope and method

The information comes from the device's shipped files, service definitions,
process table, partition table, configuration, and runtime metadata. No vendor
source code is included, and no live instrumentation was used. The device was
not modified while this information was collected.

The device is a snapshot of one unit running webOS 9.1.1. Values, services, and
behavior can differ across firmware versions, regions, and installed apps. The
document describes observed behavior and the underlying software structure; it
is not a modification guide.

## At a glance

- **Device:** 34-inch LG OLED monitor, 3440×1440 @ 240 Hz, Realtek RTD2885P,
  4× ARM Cortex-A73, Mali-G57 GPU, aarch64 kernel, 32-bit ARM userspace,
  webOS 9.1.1, 15.6 GB eMMC, 1.72 GiB RAM.
- **Storage:** A/B partitions with dm-verity for read-only system images;
  writable data on ext4 (`/var`, `/media`).
- **Software set:** 118 apps (116 general + 2 special-purpose), 23 packaged
  services, 382 general service-bus names, 3,935 ELF files.
- **Network:** second-screen protocol on 3000/3001, DIAL on 36866/18181,
  UPnP/mDNS/SSDP, a remote shell on 22 in the current state.
- **Privilege boundaries:** a privileged service loader and the second-screen
  protocol form the main boundary (summarized in section 8).
- **Current state:** Homebrew Channel 0.8.0, root service, key-based remote
  shell on 22, telnet disabled, Quick Start+ on, Wake-on-WLAN on, LG update,
  ad, ACR, telemetry and ThinQ domains blocked (~490 hosts), ACR/LivePick/
  nudge/rdxd/uploadd/sportsalarm stopped and DLNA renderer/AirPlay/Miracast
  masked at boot.

---

## 1. Device identity

| Field | Value |
|---|---|
| Model | `34GX90SA-WB.AMILMSN` |
| Product family | LG GX90SA / 34-inch OLED monitor |
| Panel | OLED, 34-inch class, 3440×1440 (21:9), 240 Hz, HDR, VRR capable |
| Panel size | 800 × 330 mm |
| SoC | Realtek RTD2885P (`KID24UA1`) |
| CPU | 4× ARM Cortex-A73 (ARMv8-A), 1.8 GHz max / 540 MHz min, r1p0 |
| CPU architecture | aarch64 kernel; 32-bit ARM userspace |
| GPU | ARM Mali-G57, 1 core, r0p1 |
| Kernel | Linux 5.4.96-223.29.1.oeta.kid24u.oled.1 |
| OS | webOS 9.1.1 |
| Software / boot version | 9.00.69 / 9.00.69 |
| RAM | 1,756,200 kB (~1.72 GiB), 599 MiB swap |
| Storage | 15,634,268,160-byte eMMC (30,535,680 sectors; about 15.6 GB) |
| Display link | DisplayPort; host 3440×1440 @ 240.09 Hz; device DPRX 240.21 Hz |
| UI framebuffer | 1920×1608 (webOS UI plane; not the panel mode) |
| Tuner | None; the device reports `tunerless` / `monitor` |
| Wi-Fi | `wlan0`, 802.11ax capable, DHCP |
| Bluetooth | Supported |
| Wired Ethernet | Not present in this configuration |

The model string and SoC identification come from the kernel command line and
device tree. The panel mode is confirmed by the connected host's display server
and DRM mode list; the device's own DisplayPort receiver and framebuffer confirm
the link and UI plane.

---

## 2. Storage and boot layout

The device has 60 MMC partitions plus device-mapper mappings. The read-only
system images are verified with dm-verity; writable data lives on ext4.

### 2.1 Main partitions

| Partition | Size | Role |
|---|---:|---|
| `mmcblk0` | 15.6 GB | whole eMMC |
| `mmcblk0p6`, `p7` | 20 MiB each | small boot/parameter partitions |
| `mmcblk0p21`, `p22` | 24 MiB each | A/B small images |
| `mmcblk0p29`, `p41` | 2,416,384 KiB each | A/B system images |
| `mmcblk0p36`, `p37`, `p48`, `p49` | 512 MiB each | A/B larger images |
| `mmcblk0p54` | 600 MiB | snapshot/resume area |
| `mmcblk0p55` | 250 MiB | snapshot/resume area |
| `mmcblk0p58` | 112 MiB | database area |
| `mmcblk0p59` | 1,000 MiB | data area |
| `mmcblk0p60` | 6.2 GB | app/media area |

### 2.2 Verified image chain

The read-only images use a linear mapping followed by dm-verity:

| Image | Linear | Verity | Mount |
|---|---|---|---|
| System image | `dm-0` | `dm-1` | `/` (squashfs) |
| Fonts | `dm-2` | `dm-3` | `/mnt/fonts`, `/usr/share/fonts` |
| `otncabi` | `dm-4` | `dm-5` | `/mnt/otncabi` |
| `otycabi` | `dm-6` | `dm-7` | `/mnt/otycabi` |
| `bsppart` | `dm-8` | `dm-9` | `/overlay/bsppart` |

`/etc`, `/lib`, `/mnt`, `/usr`, and `/var` are overlay mounts whose lower layer
is the read-only `bsppart` image. `/var` is also an ext4 mount on
`mmcblk0p59`, so it is writable. `/usr`, `/lib`, and `/etc` are read-only.

### 2.3 Mounts

| Mount | Type | Device | Notes |
|---|---|---|---|
| `/` | squashfs | `dm-1` | read-only system image |
| `/var` | ext4 | `mmcblk0p59` | writable data |
| `/media` | ext4 | `mmcblk0p60` | writable apps/media |
| `/mnt/lg/db8` | ext4 | `mmcblk0p58` | databases |
| `/mnt/lg/appstore` | ext4 | `mmcblk0p60` | app store/preload |
| `/mnt/fonts` | squashfs | `dm-3` | read-only fonts |
| `/mnt/otncabi` | squashfs | `dm-5` | preloaded apps |
| `/mnt/otycabi` | squashfs | `dm-7` | small read-only image |
| `/overlay/bsppart` | squashfs | `dm-9` | read-only lower layer |

The A/B layout (`p29`/`p41`, `p36`/`p37`, `p48`/`p49`) lets the bootloader fall
back to a known-good slot. The active slot is selected by the bootloader.

The read-only images are integrity-checked. Writing to them, or changing
immutable attributes on system files, can make the device unbootable. This
document contains metadata only; it does not provide partition images or write
instructions.

---

## 3. Runtime architecture

webOS is a Linux userland with four visible layers:

1. **init / bootd**
   `/sbin/init` starts `bootd`, which mounts filesystems and starts the system
   services and the webOS service bus.

2. **webOS service bus**
   `ls-hubd` is the local service bus. Services are described by `services.d`
   definitions and role/manifest files. `luna-send` and `luna-send-pub` are
   command-line clients. Core services include `LunaSysService`,
   `SettingsService`, `luna-packagemanager`, `appinstalld`, `update`,
   `mojodb-luna`, and the network adapter.

3. **WebAppMgr / Chromium**
   `/usr/bin/WebAppMgr` launches the Chromium-based runtime. The heavy
   rendering code is in `libcbe.so` and the `libWebAppMgr*` libraries. It hosts
   web, QML, Flutter, and native_builtin apps.

4. **Native media/display/network services**
   `surface-manager`, `audiooutputd`, `audiod`, `videooutputd`,
   `webos-bluetooth-service`, `connmand`, `wpa_supplicant`,
   `webos-connman-adapter`, `iconnectivity`, `upnpd`, `mdnsd`, and `ssc`.

### 3.1 Observed processes

| Process | Role |
|---|---|
| `/usr/sbin/ls-hubd` | service bus |
| `/usr/sbin/bootd` | boot/service orchestration |
| `/usr/sbin/LunaSysService` | system service |
| `/usr/sbin/SettingsService` | settings backend |
| `/usr/sbin/luna-packagemanager` | package manager |
| `/usr/sbin/appinstalld` | app install/update |
| `/usr/sbin/update` | software update |
| `/usr/sbin/mojodb-luna` (×5) | databases (main, media, account, EPG, temp) |
| `/usr/bin/WebAppMgr` + children | Chromium/web app runtime |
| `/usr/bin/flutter-client -i com.webos.app.home` | Flutter home screen |
| `/usr/bin/surface-manager -platform starfish` | display/compositor |
| `/usr/sbin/audiooutputd`, `audiod`, `videooutputd` | audio/video |
| `/usr/sbin/connmand`, `wpa_supplicant`, `webos-connman-adapter`, `iconnectivity` | network/Wi-Fi |
| `/usr/sbin/webos-bluetooth-service` | Bluetooth |
| `/usr/sbin/upnpd`, `mdnsd`, `ssc` | UPnP / mDNS / second screen |
| Homebrew Channel service | add-on service (current state) |
| Dropbear processes | remote shell (current state) |
| `/usr/sbin/xinetd` | launches network services |

The process set varies with the active app, power state, and installed
services.

### 3.2 WebAppMgr launcher

The small `/usr/bin/WebAppMgr` binary is a launcher. It initializes the webOS
runtime, creates a platform factory, sets it on the runtime, constructs the
`WebOSMain` object, and runs it with the process arguments. The rendering
engine and plugins are in `libcbe.so`, `libWebAppMgr*`, and
`/usr/lib/webappmanager/plugins`.

The observed runtime command line includes:

- `--no-sandbox`
- `--no-unsandboxed-zygote`
- `--user-data-dir=/var/lib/wam`
- `--remote-debugging-port=9998`
- `--user-agent-spoof=/mnt/otncabi/usr/palm/applications/com.webos.app.browser`

The engine hosts web, QML, Flutter, and native_builtin apps. The launcher is
thin; the browser and rendering behavior comes from the libraries and plugins.

---

## 4. Services and the service bus

### 4.1 Packaged services

The general set contains **19 packaged services**. The complete packaged set is
**23** after adding the four special-purpose services in section 6.4; the
`com.webos.service.jsserver` loader definition is also described there. Examples:

| Service | Size | Notes |
|---|---:|---|
| `com.webos.service.sportsalert` | 6.77 MB | sports alerts |
| `com.webos.service.homeconnect` | 4.81 MB | Home Connect |
| `com.webos.service.matter` | 4.53 MB | Matter/CHIP |
| `com.webos.service.google.signin` | 2.51 MB | Google sign-in |
| `com.webos.service.settingsui` | 1.89 MB | settings UI bridge |
| `com.webos.service.iotclient` | 0.87 MB | IoT client |
| `com.webos.service.apiadapter` | 0.59 MB | API adapter |
| `com.webos.service.hbbtv.serviceendpoints` | 0.46 MB | HbbTV endpoints |
| `com.webos.service.apiadapter.pub` | 0.37 MB | public API adapter |
| `com.webos.service.ssg.ssdpmanager` | 0.37 MB | SSDP/DIAL |
| `com.webos.service.tvstorepolicy` | 0.21 MB | store policy |
| `com.webos.service.assetmanager` | 0.19 MB | assets |
| `com.webos.service.dial` | 0.08 MB | DIAL |
| `com.webos.service.firstuse` | 0.07 MB | first-use |
| `com.webos.service.billing` | 0.05 MB | billing |
| `com.webos.service.familycare` | 0.03 MB | family care |
| `com.webos.service.magicnum` | 13 KB | magic number |
| `com.webos.app.igallery.preview` | 37 KB | gallery preview |

### 4.2 Service-bus names

The service definitions produce **382 service-bus names, including aliases**.
They cover:

- application management and package installation
- settings, picture, sound, network
- media, playback, assets, discovery
- display, audio, video, power
- remote input, keyboard/IME
- Matter, Home Connect, IoT
- billing, store policy
- broadcast/channel integration
- DIAL, SSDP, HbbTV
- database services

The tables are `data/services.tsv` (23 packaged services) and
`data/service-names.tsv` (382 general names). Special-purpose entries are in
`data/special-components.tsv`.

### 4.3 Network-facing service launcher

`xinetd` starts `/usr/bin/nsl` for several TCP ports. The `nsl` program takes a
port and a service name:

```
nsl <port> <service-name>
```

Its behavior:

1. Reads the port and service name from its arguments.
2. Creates `/tmp/nsl_socket_<pid>`.
3. Registers a per-connection name, `com.webos.service.nsl-<pid>`, on the
   service bus.
4. Attaches to the bus and registers a service-category heartbeat.
5. Calls the target service's heartbeat endpoint.
6. Passes the accepted socket descriptor to the service process.

This is the bridge that lets a TCP connection reach a Node.js service running
under the service bus.

The relevant xinetd entries:

| Port | Service | Backend |
|---:|---|---|
| 3000 | `ssg_http` | `nsl 3000 com.webos.service.secondscreen.gateway` |
| 3001 | `ssg_https` | `nsl 3001 com.webos.service.secondscreen.gateway` |
| 8000 | `hbbsep_http` | `nsl 8000 com.webos.service.hbbtv.serviceendpoints` (configured; not observed listening) |
| 8001 | `hbbsep_https` | `nsl 8001 ...hbbtv...` (configured; not observed) |
| 36866 | `dial_http` | `nsl 36866 com.webos.service.dial` |
| 18181 | `dial_tvapp` | `nsl 18181 com.webos.service.dial` |

### 4.4 Second-screen protocol

The `com.webos.service.secondscreen.gateway` service is a Node.js service
(`package.json`: version 0.2.0, main `second_screen_gateway.js`, dependency
`ws`). It implements the TV's second-screen/remote-control protocol (SSAP)
over the socket supplied by `nsl`.

The service's interface files describe a broad API:

- application launch/close, app info, foreground app
- system notifications, alerts, toasts
- remote input, pointer input, gamepad input
- audio output, mute, volume, media controls
- channel up/down, current channel, channel list
- external input, picture mode, panel resolution, power state
- app-to-app connections
- pairing with a client key and a TV-side confirmation prompt

The gateway translates protocol requests into service-bus calls such as
`luna://com.webos.applicationManager/launch`,
`luna://com.webos.applicationManager/getForegroundAppInfo`,
`luna://com.palm.db/find`, and
`luna://com.webos.service.config/getConfigs`.

---

## 5. Network exposure

Observed listening sockets on the device:

| Proto | Port | Process | Purpose |
|---|---:|---|---|
| TCP | 22 | Dropbear | remote shell with root access (key-only) |
| TCP | 9998 | `WebAppMgr` | web app inspector when developer mode is on (no authentication); closed in the current state by a boot hook |
| TCP | 3000 | `xinetd` → `nsl` → `secondscreen.gateway` | second-screen protocol, plain |
| TCP | 3001 | `xinetd` → `nsl` → `secondscreen.gateway` | second-screen protocol, TLS |
| TCP | 36866 | `xinetd` → `nsl` → `com.webos.service.dial` | DIAL HTTP |
| TCP | 18181 | `xinetd` → `nsl` → `com.webos.service.dial` | DIAL TV app |
| TCP | 1362/1370/1605 | `upnpd` | UPnP |
| TCP | 53 | `connmand` | DNS proxy |
| UDP | 53 | `connmand` | DNS |
| UDP | 1900 | `ssc`, `iconnectivity`, `upnpd` | SSDP |
| UDP | 5353 | `mdnsd`, `avahi-daemon`, `iconnectivity`, Matter service | mDNS |
| UDP | 56700 | `iconnectivity` | local discovery |
| UDP | 30001 | `webos-bluetooth-service` | Bluetooth |
| UDP | 5550 | Matter service | Matter |

`WebAppMgr` is started with `--no-sandbox`, `--no-unsandboxed-zygote`,
`--user-data-dir=/var/lib/wam`, and
`--remote-debugging-port=9998`. With developer mode enabled, port 9998
listens on all interfaces without authentication (observed in the current
state); with developer mode off it was not observed listening.

The device is intended for a trusted home network. The second-screen protocol,
DIAL, UPnP, mDNS, and SSDP are discovery/control surfaces; the remote shell
port is an administrative surface.

---

## 6. Applications

The general system/developer set contains **116 apps**. The complete installed
set is **118** after adding the two special-purpose apps in section 6.4:

| Type | Count |
|---|---:|
| web | 72 |
| native | 29 |
| qml | 12 |
| flutter | 2 |
| unknown | 1 |

### 6.1 Largest apps by code size

| App | Version | Type | Code | Total | Files |
|---|---|---:|---:|---:|---:|
| `com.webos.app.tvuserguide` | 2.0.0 | web | 61.4 MB | 79.6 MB | 9,706 |
| `com.webos.app.channelsetting` | — | web | 13.8 MB | 22.5 MB | 184 |
| `com.palm.app.settings` | 4.0.1 | web | 8.5 MB | 20.8 MB | 202 |
| `com.webos.app.lifeonscreen` | 1.0.0 | web | 6.0 MB | 102.3 MB | 678 |
| `com.webos.app.homeconnect` | — | web | 5.9 MB | 18.3 MB | 1,290 |
| `com.webos.app.roomconnect-full` | — | web | 5.3 MB | 8.6 MB | 206 |
| `com.webos.app.roomconnect` | — | web | 5.3 MB | 8.6 MB | 205 |
| `airplay` | 1.0.0 | native | 3.6 MB | 30.6 MB | 202 |
| `com.webos.app.voice` | 3.0.0 | native | 3.6 MB | 10.3 MB | 492 |
| `com.webos.app.mediadiscovery` | 1.0.0 | web | 3.6 MB | 44.5 MB | 162 |

### 6.2 Notable apps

| App | Version | Type | Role |
|---|---|---:|---|
| `com.webos.app.home` | 2.0.0 | flutter | home screen |
| `com.palm.app.settings` | 4.0.1 | web | settings |
| `com.palm.app.firstuse` | 4.0.0 | web | first-use/OOBE |
| `com.webos.app.browser` | 9.0.0 | native_builtin | web browser |
| `com.webos.app.mediadiscovery` | 1.0.0 | web | media discovery |
| `com.webos.app.lifeonscreen` | 1.0.0 | web | ambient/life screen |
| `com.webos.app.voice` | 3.0.0 | native | voice assistant |
| `com.webos.app.tvuserguide` | 2.0.0 | web | user guide |

### 6.3 Preloaded and store apps

- The `otncabi` image contains **231 preloaded app IDs**, including the browser,
  discovery, membership, and regional/store stubs.
- Store-installed apps live in an encrypted app area. Their contents were not
  included in this dataset.

The general app metadata is in `data/apps.tsv`; special-purpose entries are in
`data/special-components.tsv`; preloaded IDs are in `data/preloaded-apps.txt`.

### 6.4 Complete component set

The full installed set adds two special-purpose apps to the 116 general apps:

| Component | Kind | Version | Role |
|---|---|---|---|
| `com.webos.app.voiceweb` | app | 1.0.0 | system overlay app |
| `org.webosbrew.hbchannel` | app | 0.8.0 | Homebrew Channel |

The full packaged-service set adds four special-purpose services to the 19
general services (total 23):

| Component | Kind | Version | Role |
|---|---|---|---|
| `com.webos.service.secondscreen.gateway` | service | 0.2.0 | second-screen protocol gateway |
| `jsservicelauncher` | service | — | service bootstrap support |
| `org.webosbrew.hbchannel.service` | service | — | Homebrew Channel root service |
| `com.palm.service.devmode` | service | 1.0.0 | developer mode |

The `com.webos.service.jsserver` loader is a separate service definition (not a
packaged service directory) and is part of the privilege boundary summarized in section 8. These entries are
included because they matter to that boundary and the current add-on state.

---

## 7. Native software

The system binary/library directories contain **3,935 ELF files**:

| Root | Files | ELF | Size |
|---|---:|---:|---:|
| `/usr/bin` | 788 | 697 | 152.8 MB |
| `/usr/sbin` | 406 | 391 | 262.6 MB |
| `/usr/lib` | 17,493 | 2,418 | 1,531.3 MB |
| `/lib` | 546 | 182 | 94.6 MB |
| `/usr/libexec` | 23 | 9 | 26.9 MB |
| `/sbin` | 146 | 138 | 28.1 MB |
| `/bin` | 117 | 111 | 41.8 MB |

Architecture split: **3,857 ARM32 + 78 AArch64**. The kernel is 64-bit, but
almost all user-space software is 32-bit ARM.

Largest ELF objects:

| Path | Size | Arch |
|---|---:|---|
| `/usr/lib/libcbe.so` | 125.4 MB | ARM |
| `/usr/lib/libginga-cbe.so` | 92.5 MB | ARM |
| `/usr/lib/libleaudio.so` | 49.0 MB | ARM |
| `/usr/lib/libmali.so` | 35.3 MB | ARM |
| `/usr/lib/libicudata.so.70` | 29.5 MB | ARM |
| `/usr/lib/libwebos_nnhal.so` | 23.7 MB | ARM |
| `/usr/bin/node` | 21.1 MB | ARM |
| `/usr/lib/libVSC.so` | 16.6 MB | ARM |
| `/usr/sbin/legacy-broadcast-dvb` | 16.1 MB | ARM |
| `/usr/sbin/videothumbnailer` | 13.8 MB | ARM |

### 7.1 Key executable properties

| Binary | Arch | PIE | NX | RELRO | Deps | Exports |
|---|---|---|---:|---:|---:|---:|
| `nsl` | ARM | yes | yes | full | 6 | 34 |
| `WebAppMgr` | ARM | yes | yes | full | 8 | 13 |
| `ls-hubd` | ARM | yes | yes | full | 9 | 552 |
| `SettingsService` | ARM | yes | yes | full | 10 | 855 |
| `appinstalld` | ARM | yes | yes | full | 12 | 2,709 |
| `luna-packagemanager` | ARM | yes | yes | full | 8 | 630 |
| `update` | ARM | yes | yes | full | 17 | 1,299 |
| `connmand` | ARM | yes | yes | full | 11 | 416 |
| `wpa_supplicant` | ARM | yes | yes | full | 7 | 2,496 |
| `node` | ARM | yes | yes | full | 13 | 33,838 |
| `dropbearmulti` | AArch64 | no | yes | partial | 0 | 0 (static) |

The stack-protector and fortify states are unknown because the relevant
symbols are not in the dynamic symbol tables. That is not evidence that they
are disabled.

The binary metadata is in `data/binaries.tsv`.

---

## 8. Privilege boundaries (summary)

The device's software trusts some services and apps more than others. A
privileged service loader and the second-screen protocol together form the
most important privilege boundary on this firmware. This document records that
the boundary exists; it intentionally does not describe how to cross it.
Keeping update blocking on freezes this firmware, including that boundary,
which is one more reason to keep the monitor's network services off untrusted
networks.

---

## 9. Current device state

The device currently has the following add-on state:

| Item | State |
|---|---|
| Homebrew Channel app | 0.8.0 (web) |
| Homebrew Channel service | running as root |
| Startup script | `/var/lib/webosbrew/startup.sh` present |
| Quick Start+ | on |
| Update blocking | on; LG update domains blocked in `/etc/hosts`, `softwareUpdateEnable` off |
| Ad/ACR/telemetry blocking | ~490 LG ad, ACR (Alphonso), telemetry, ThinQ and update hosts blocked in `/etc/hosts` (boot hook); LG clock (SDP) and connectivity-check hosts left open |
| ACR and related daemons | `acr2`, `livepick`, `livepickfull`, `nudge`, `rdxd`, `uploadd`, `sportsalarm` stopped at boot (runtime only); `admanager` and voice services left running because other services query them |
| Wake-on-WLAN | on (`wolwowlOnOff`); the Wi-Fi chip wakes the device on a magic packet from standby |
| DLNA renderer, AirPlay, Miracast | masked at boot (runtime mask, boot hook) |
| Wi-Fi | boot hook reconnects the saved network (connman does not auto-connect after boot) |
| Remote shell 22 | Dropbear, key-only, root access |
| Telnet | disabled |
| Root password | locked; key-based access |

The remote shell on 22 is the Homebrew Channel's Dropbear. It is an
administrative surface. Boot hooks live in `/var/lib/webosbrew/init.d`.

The update-block and Quick Start+ settings are part of the current add-on
configuration, not the base system image.

---

## 10. Security observations

1. **Second-screen protocol is the main remote surface.**
   Ports 3000/3001 accept the protocol; pairing uses a TV-side prompt, but a
   stored client key bypasses the prompt. The gateway exposes app launch,
   input, media, channel, and database methods.

2. **The service loader is a privilege boundary.**
   See section 8. Details are intentionally not documented here.

3. **WebAppMgr runs without the sandbox.**
   The runtime uses `--no-sandbox` and `--no-unsandboxed-zygote`, and requests
   `--remote-debugging-port=9998`. With developer mode enabled, the port
   listens on all interfaces without authentication; anyone on the network
   can inspect and script running web apps. Keep developer mode off unless
   it is needed.

4. **Remote shell port is open.**
   Port 22 provides key-only root access. Do not expose it to an
   untrusted network or forward them through a router.

5. **Homebrew service is root by design.**
   The Homebrew Channel service installs a root service definition and can
   modify service roles. Treat its configuration and authorized keys as
   root-equivalent.

6. **System images are integrity-checked.**
   The read-only images use dm-verity. Writing them, or changing immutable
   attributes on system files, can make the device unbootable.

7. **Update tradeoff.**
   The device currently blocks LG update domains. An update may change the
   service loader and second-screen behavior. Evaluate the tradeoff before
   updating.

---

## 11. Limitations and unknowns

- The map is a snapshot of one unit on webOS 9.1.1. Other firmware, regions,
  and app sets may differ.
- The device's shipped files and configuration were reviewed. Runtime checks
  were limited to process lists, listening sockets and a LAN packet capture of
  the device's own traffic; no on-device tracing was used.
- On stock firmware with Quick Start+, `acr2` (Alphonso ACR), `admanager`,
  `nudge`, `rdxd`, `uploadd`, `sportsalarm` and the voice services were all
  running, even with Live Plus off. Hosts-file blocking does not cover
  subdomains, so each looked-up hostname must be listed.
- Store-installed apps in the encrypted app area were not inspected.
- The Chromium engine (`libcbe.so`) and the full WebAppMgr internals were not
  reviewed in detail; the launcher and runtime configuration are documented.
- Some services are native and some are script-based; the map describes their
  roles, not every internal code path.
- App and service sizes include vendor assets; they are not code-only metrics.
- No vendor source code, binaries, app packages, or firmware images are
  included in this repository.

---

## 12. Data and evidence

| Path | Contents |
|---|---|
| `data/system.txt` | platform facts, partitions, mounts, counts |
| `data/apps.tsv` | 116 general app records |
| `data/special-components.tsv` | 2 special apps + special services |
| `data/services.tsv` | 23 packaged services |
| `data/service-names.tsv` | 382 service-bus names |
| `data/binaries.tsv` | 3,935 ELF entries |
| `data/preloaded-apps.txt` | 231 preloaded app IDs |
| `docs/hardware.md` | hardware details |
| `docs/partitions.md` | storage/partition details |
| `docs/software.md` | runtime overview |
| `docs/apps.md` | app summary |
| `docs/services.md` | service summary |
| `docs/network.md` | connectivity features |
| `docs/data.md` | collection method and data dictionary |

The data was collected read-only. Serial numbers, MAC addresses, IP addresses,
credentials, and app contents were removed. The original documentation and
scripts are MIT-licensed; LG trademarks and vendor material remain the property
of their respective owners.
