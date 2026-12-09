# Services

The device exposes a mix of native, Node.js, and web-based services through its
webOS service bus.

| Metric | Value |
|---|---:|
| General packaged services | 19 |
| Special-purpose packaged services | 4 |
| Packaged services (total) | 23 |
| Service-bus names (general) | 382 |

The `com.webos.service.jsserver` loader is a separate service definition, not a
packaged service directory; it is listed in `data/special-components.tsv` and
described in `docs/technical-map.md`.

## Service categories

| Category | Examples | Notes |
|---|---|---|
| Application management | `com.webos.applicationManager`, `com.webos.service.packagemanager`, `com.webos.appInstallService` | launch, install, package state |
| Settings | `com.webos.settingsservice`, `com.webos.service.settingsui` | picture, sound, network, general settings |
| Media | `com.webos.media`, `com.webos.service.assetmanager`, `com.webos.service.mediadiscovery` | playback, media indexing |
| Network | `com.webos.service.wifi`, `com.webos.service.connectionmanager`, `com.webos.service.wan` | Wi-Fi, connectivity |
| Display/audio | `com.webos.service.audio`, `com.webos.service.videooutput`, `com.webos.service.tvpower` | output, power, volume |
| Input | `com.webos.service.networkinput`, `com.webos.service.ime` | remote, keyboard/IME |
| Smart home | `com.webos.service.matter`, `com.webos.service.homeconnect`, `com.webos.service.iotclient` | Matter, Home Connect, IoT |
| Store/content | `com.webos.service.billing`, `com.webos.service.tvstorepolicy` | billing, store policy |
| Broadcast | `com.webos.service.broadcastchannelmixer`, `com.webos.service.gibbs`, `com.webos.service.gibbips` | channel/broadcast integration |
| Special-purpose | `com.webos.service.jsserver`, `com.webos.service.secondscreen.gateway`, `jsservicelauncher`, `org.webosbrew.hbchannel.service`, `com.palm.service.devmode` | loader, second-screen gateway, add-on/developer services |

The exact set of active services depends on the firmware, region, installed
apps, and current power state.

## Data

- `data/services.tsv` — packaged service name, package name, file count, size
  (23 entries, including the special-purpose services).
- `data/service-names.tsv` — general service-bus names, including aliases
  (382).
- `data/special-components.tsv` — special-purpose apps and services, versions,
  and roles.

The service list is metadata only. It does not include service source code,
private configuration, or credentials.
