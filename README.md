# LG 34GX90SA device notes

Unofficial documentation and inventory metadata for the **LG 34GX90SA-WB**
34-inch OLED monitor/TV running **webOS 9.1.1**.

This project collects factual hardware, software, partition, app, and binary
inventory information in a read-only, reproducible form. It is intended as
reference material for owners, developers, and researchers who want to
understand the device.

## What is included

- Hardware and platform notes
- Storage and partition layout
- webOS software/runtime overview
- App inventory (IDs, versions, types, sizes)
- Service inventory (service names, versions, sizes)
- Binary inventory (paths, sizes, architecture, ELF type)
- Full technical map, including the device's privilege boundaries (summary)
  and current state
- Read-only Python inventory scripts

## What is not included

This repository contains **original documentation and inventory metadata only**.
It does **not** include:

- LG proprietary source code, applications, or binaries
- Firmware images or partition dumps
- Device credentials, serial numbers, or MAC addresses
- Step-by-step instructions for modifying, unlocking, or bypassing device
  protections

The technical map documents observed behavior and the device's privilege
boundaries for understanding. It is not a modification guide.

LG, webOS, and related marks are trademarks of LG Electronics. This project is
not affiliated with or endorsed by LG Electronics.

## Layout

```
README.md
LICENSE
CONTRIBUTING.md
docs/
  technical-map.md     the complete device map
  hardware.md          hardware and platform
  partitions.md        storage and partition layout
  software.md          webOS runtime overview
  apps.md              app inventory summary
  services.md          service inventory summary
  network.md           connectivity features
  data.md              collection method and limitations
data/
  system.txt           platform facts
  apps.tsv             general system apps (metadata)
  special-components.tsv special-purpose apps/services
  services.tsv         packaged services (metadata)
  service-names.tsv    service-bus names
  binaries.tsv         ELF inventory (paths/sizes/architecture)
  preloaded-apps.txt   preloaded app IDs
scripts/
  collect_inventory.py read-only inventory collector
  socket_map.py        listening-socket to process map
```

## Technical map

For the complete picture, read **`docs/technical-map.md`**. It covers:

- hardware and storage layout
- boot and runtime architecture
- services and the service bus
- apps and native software
- the device's privilege boundaries (summary only)
- current add-on/remote-access state
- security observations and limitations

## Data collection

The inventory was collected from a device we own using read-only commands and
Python scripts. No proprietary code or binaries are redistributed. Serial
numbers and MAC addresses were removed. See `docs/data.md` for details,
coverage, and limitations.

## License

Original documentation and scripts in this repository are licensed under the
**MIT License** (see `LICENSE`). The license applies only to material created
for this project. LG software, firmware, applications, binaries, and trademarks
remain the property of their respective owners.

## Contributing

Corrections and additional factual metadata are welcome. Please keep
contributions read-only in nature and avoid proprietary code, credentials, or
device-modification instructions. See `CONTRIBUTING.md`.
