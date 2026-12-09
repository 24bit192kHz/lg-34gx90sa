# Scripts

Read-only inventory helpers used to produce the metadata in `data/`.

## `collect_inventory.py`

Run this on the device with Python 3. It reads system directories and prints
JSON metadata to stdout.

```sh
MODE=apps     python3 collect_inventory.py > apps.json
MODE=services python3 collect_inventory.py > services.json
MODE=binaries python3 collect_inventory.py > binaries.json
```

Modes:

- `apps` — app directories, `appinfo.json`/`package.json` metadata, sizes.
- `services` — packaged service metadata and sizes.
- `binaries` — ELF inventory under the system binary/library directories.

The script only reads files. It does not write to the device.

## `socket_map.py`

Run this on the device to print listening TCP/UDP sockets with the owning PID
and command line. It reads `/proc/net/*` and `/proc/*/fd` only.

```sh
python3 socket_map.py
```

## Notes

- These scripts are diagnostic helpers, not installers or device-management
  tools.
- Output may contain host-specific paths. Review and redact sensitive values
  before publishing.
- Python 3 is required; no third-party packages are used.
