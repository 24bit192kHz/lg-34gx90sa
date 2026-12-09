# Data collection and limitations

## Method

The inventory was collected from a device we own on 2026-12-09, running webOS
9.1.1. The collection was **read-only**:

- shell commands such as `uname`, `df`, `mount`, `cat /proc/...`,
  `find`, `stat`, `ls`, `sha256sum`
- Python 3 inventory scripts that read files, walk directories, and emit
  TSV/JSON metadata
- no writes to the device's system images, partitions, or configuration
- no device modification as part of the inventory pass

Serial numbers, MAC addresses, IP addresses, and account information were
removed from the published data.

## What was collected

| Data | File |
|---|---|
| Platform facts, partitions, mounts | `data/system.txt` |
| General system app metadata | `data/apps.tsv` (116) |
| Special-purpose apps/services | `data/special-components.tsv` |
| Packaged service metadata | `data/services.tsv` (23) |
| Service-bus names | `data/service-names.tsv` |
| ELF inventory | `data/binaries.tsv` |
| Preloaded app IDs | `data/preloaded-apps.txt` |

The total installed set is **118 apps** (116 general + 2 special-purpose) and
**23 packaged services** (19 general + 4 special-purpose). The general app table
stays focused on system applications; the special-purpose entries are listed
separately with their versions and roles.

## What was not collected or published

- LG proprietary source code, applications, or binaries
- Firmware images or partition dumps
- App packages, assets, or store content
- Credentials, tokens, serial numbers, MAC addresses, or IP addresses
- Device-specific pairing or account data

## Limitations

- The data is a snapshot of one device and one firmware version. Values may
  differ on other models, regions, or updates.
- App and service sizes include vendor assets; they are not code-only metrics.
- Some services are native and some are script-based; the metadata does not
  describe runtime behavior.
- Store-installed applications and encrypted app containers are not included.
- The inventory does not establish that every listed component is active at
  runtime.
- Sizes are reported in bytes and may change with firmware updates or app
  updates.

## Data dictionary

### `data/apps.tsv`

`id`, `folder`, `version`, `type`, `title`, `total_bytes`, `code_bytes`,
`asset_bytes`, `file_count`.

### `data/services.tsv`

`name`, `package_name`, `file_count`, `total_bytes` — 23 entries, including the
special-purpose services.

### `data/special-components.tsv`

`component`, `kind` (app/service), `version`, `role` — the two special-purpose
apps and the special-purpose services.

### `data/service-names.tsv`

`service` — one general service-bus name per line (382 names).

### `data/binaries.tsv`

`path`, `size`, `class` (ELF32/ELF64), `endian`, `type` (exec/dyn/rel),
`machine` (ARM/AArch64).

## License

The documentation and scripts are MIT-licensed. The data is factual metadata;
LG trademarks and vendor material remain the property of their respective
owners.
