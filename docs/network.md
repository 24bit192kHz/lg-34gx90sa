# Connectivity

The device is designed as a network-connected OLED monitor/TV.

## Wireless

| Feature | Notes |
|---|---|
| Wi-Fi | 802.11ax (Wi-Fi 6) capable; 5 GHz operation observed |
| Bluetooth | Supported; used for remotes, audio, and accessories |
| AirPlay | Supported by the AirPlay app/service |
| Miracast / screen share | Supported |
| DIAL | Discovery/launch protocol used by companion apps |
| Matter | Supported by the Matter service |
| mDNS / SSDP | Used for local discovery |
| UPnP | Supported by the UPnP service |

## Network configuration

- The device obtains its address via DHCP on the local network.
- The Wi-Fi interface is `wlan0`.
- Hostname and mDNS name are derived from the device identity.

## Data

This project does not publish the device's IP address, MAC address, Wi-Fi
credentials, or pairing keys. If you are documenting your own device, redact
those values before sharing.

## Notes

- Keep the device on a trusted local network.
- The availability of AirPlay, Miracast, DIAL, Matter, and UPnP depends on the
  region and installed apps.
- The device has no built-in Ethernet port in the configuration documented
  here.
