# Applications

The system image contains 116 general system applications in the system and
developer app directories. Two special-purpose apps are documented separately
in `data/special-components.tsv`, for a total of **118 installed apps**.

| Type | Count |
|---|---:|
| web | 72 |
| native | 29 |
| qml | 12 |
| flutter | 2 |
| unknown | 1 |

The special-purpose apps are the trusted invisible overlay
`com.webos.app.voiceweb` and the Homebrew Channel app. Store-installed
applications and preloaded regional stubs are listed separately where
available.

## Largest applications by code size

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

## Notable system apps

| App | Version | Type | Role |
|---|---|---:|---|
| `com.webos.app.home` | 2.0.0 | flutter | Home screen |
| `com.palm.app.settings` | 4.0.1 | web | Settings UI |
| `com.palm.app.firstuse` | 4.0.0 | web | First-use/OOBE |
| `com.webos.app.browser` | 9.0.0 | native_builtin | Web Browser |
| `com.webos.app.mediadiscovery` | 1.0.0 | web | Media discovery |
| `com.webos.app.lifeonscreen` | 1.0.0 | web | Ambient/life screen |
| `com.webos.app.voice` | 3.0.0 | native | Voice assistant |
| `com.webos.app.tvuserguide` | 2.0.0 | web | On-device user guide |

## Preloaded apps

The immutable `otncabi` image contains 231 preloaded app IDs, including the
browser, discovery, membership, and regional/store app stubs:

- `data/preloaded-apps.txt`

## Data

- `data/apps.tsv` — id, folder, version, type, title, total/code/asset bytes,
  file count.
- `data/preloaded-apps.txt` — preloaded app IDs.

The metadata was read from `appinfo.json`/`package.json` and directory sizes.
Store-installed applications and the contents of app packages are not included.
