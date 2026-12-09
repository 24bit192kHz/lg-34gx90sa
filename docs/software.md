# Software overview

## Operating system

| Field | Value |
|---|---|
| Platform | webOS |
| Version | 9.1.1 |
| Software/boot version | 9.00.69 |
| Kernel | 5.4.96-223.29.1.oeta.kid24u.oled.1 |
| CPU | 4× ARM Cortex-A73, 1.8 GHz max / 540 MHz min |
| GPU | ARM Mali-G57, 1 core |
| Architecture | aarch64 kernel, 32-bit ARM userspace |
| Package manager | webOS package manager (Luna service bus) |
| Browser engine | WebAppMgr / Chromium (32-bit ARM) |
| Home screen | Flutter (`flutter-client`) |

## Runtime layers

1. **init / bootd** — `/sbin/init` starts `bootd`, which brings up mounts,
   system services, and the webOS service bus.
2. **webOS service bus** — `ls-hubd` provides the local service bus. Services
   are described by `services.d` definitions and role/manifest files under
   `/usr/share/luna-service2`. `luna-send` and `luna-send-pub` are command-line
   clients.
3. **WebAppMgr / Chromium** — `/usr/bin/WebAppMgr` launches the Chromium-based
   runtime. It hosts web, QML, Flutter, and native_builtin applications. The
   heavy rendering code is in `libcbe.so` and the `libWebAppMgr*` libraries.
4. **Native services** — display, audio, video, networking, Bluetooth, media
   databases, app installation, settings, and update services.

## Installed software

| Metric | Value |
|---|---:|
| General system apps | 116 |
| Special-purpose apps | 2 |
| Installed apps (total) | 118 |
| App types | web, native, qml, flutter |
| General packaged services | 19 |
| Special-purpose services | 4 |
| Packaged services (total) | 23 |
| Service-bus names (general) | 382 |
| ELF files in system directories | 3,935 |
| ELF architectures | 3,857 ARM32, 78 AArch64 |

See `docs/apps.md`, `docs/services.md`, `data/special-components.tsv`, and
`data/` for the tables.

## Process model

A running device typically shows:

- `init`, `bootd`, `ls-hubd`
- `LunaSysService`, `SettingsService`, `luna-packagemanager`,
  `appinstalld`, `update`
- one or more `mojodb-luna` database processes
- `WebAppMgr` and its child processes
- `flutter-client` for the home screen
- `surface-manager`, `audiooutputd`, `audiod`, `videooutputd`
- `connmand`, `wpa_supplicant`, `webos-connman-adapter`, `iconnectivity`
- `webos-bluetooth-service`, `upnpd`, `mdnsd`, `ssc`

Exact process sets vary with the active app and power state.

## Notes

- The platform uses a mix of 64-bit kernel and 32-bit user-space binaries.
- Many system services are native; some are Node.js or web apps.
- The app and service inventories in this repository are metadata snapshots,
  not a guarantee that every component is active at all times.
