# Raspberry Pi intercom

A replacement for an M&S Systems MC602 wired home intercom: a touch-screen Raspberry Pi 5 in each room, reusing the existing in-wall wiring for power and Wi-Fi for audio, with Home Assistant and Asterisk on a hub.

- **7 room stations:** Raspberry Pi 5 (4GB) + 7" Touch Display 2, I2S amp and mic, hands-free calls with echo cancellation, a Home Assistant dashboard.
- **Master:** Raspberry Pi 5 + 10.1" Touch Display 2 with a 2 × 30W HiFiBerry amp and stereo speakers.
- **Door:** ESP32-S3 with mic, speaker and button.
- **Power:** 24V DC over one pair of the old intercom cable to each room, stepped down to 5V behind each screen.

## Repository contents

| Path | Contents |
| --- | --- |
| [`docs/wiring.md`](docs/wiring.md) | Wiring diagrams: 24V power distribution, room station and master station |
| [`docs/parts-list.md`](docs/parts-list.md) / [`.csv`](docs/parts-list.csv) | Full parts list with prices (about $2,216 total) |
| [`docs/room-station-install.md`](docs/room-station-install.md) | Step-by-step software install for a room station |
| [`docs/design-notes.md`](docs/design-notes.md) | Why it is built this way: power, audio, cooling, Pi vs ESP32 |
| [`scripts/install-room-station.sh`](scripts/install-room-station.sh) | One-shot installer for a room station **or the master** (it asks which) |
| [`hub/`](hub/) | Asterisk set-up on Home Assistant: panel extensions, intercom dialplan, REST user |
| [`home-assistant/`](home-assistant) | Room panel dashboard for Home Assistant, plus do-not-disturb helpers and intercom scripts |
| [`cad/room-faceplate/`](cad/room-faceplate) | 3D-printable room faceplate (bezel, display carrier, back plate, speaker and mic retainers, electronics shelf): STL, STEP and Fusion files |
| [`cad/master-faceplate/`](cad/master-faceplate) | 3D-printable master faceplate for the 10.1" display (center bezel, two end caps, display carrier, speaker and mic retainers): STL, STEP and Fusion files |

## Quick start: one room station

1. Flash **Raspberry Pi OS Lite (64-bit)** with Raspberry Pi Imager, setting the hostname, user, Wi-Fi and SSH ([Step 1](docs/room-station-install.md#step-1-install-the-operating-system)).
2. Copy and run the installer as the normal user (not with sudo):

```bash
scp scripts/install-room-station.sh pi@intercom-room1.local:
ssh pi@intercom-room1.local
chmod +x install-room-station.sh && ./install-room-station.sh
```

It asks for the room name, hostname, SIP extension and password, hub address and dashboard URL, installs everything, and reboots. After the reboot it detects the speaker and mic, sets up echo cancellation and starts the intercom (log: `~/intercom-setup.log`).

3. Other modes once installed:

```bash
intercom-room-setup --status        # room, extension, services, temperature
intercom-room-setup --reconfigure   # new room / hostname / extension (use on cloned cards)
intercom-room-setup --audio         # re-detect speaker and mic
```

## Status

| Part | Status |
| --- | --- |
| Parts list | Done |
| Room faceplate | Designed; test-print one before printing all seven |
| Room install guide and script | Written; not yet tested on hardware |
| Master faceplate | Designed: 3-piece print, checked against the 10.1" display STEP ([`cad/master-faceplate/`](cad/master-faceplate/)) |
| Room panel dashboard | Done; call buttons log only until Asterisk is set up |
| Hub setup (Home Assistant + Asterisk dialplan) | To do |
| Door station firmware | To do |
