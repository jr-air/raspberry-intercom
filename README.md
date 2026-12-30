# Raspberry Pi intercom

A replacement for an M&S Systems MC602 wired home intercom: a touch-screen Raspberry Pi 5 in each room, reusing the existing in-wall wiring for power and Wi-Fi for audio, with Home Assistant and Asterisk on a hub.

- **7 room stations:** Raspberry Pi 5 (4GB) + 7" or 5" Touch Display 2 in landscape, a HiFiBerry Amp4 Pro driving a PUI AS09008PO speaker, a USB mini mic dongle, hands-free calls with echo cancellation, and a Home Assistant dashboard. Optional voice assistant on any panel: a wake word, then Whisper, OpenAI and Piper through Home Assistant.
- **Master:** Raspberry Pi 5 + 10.1" Touch Display 2 with a HiFiBerry Amp4 Pro, stereo speakers and a reSpeaker Flex USB mic array.
- **Door:** ESP32-S3 with mic, speaker and button.
- **Power:** 22V DC over one pair of the old intercom cable to each station. Each Amp4 Pro runs off it and powers its Pi, so there are no buck converters behind the screens.

## Repository contents

| Path | Contents |
| --- | --- |
| [`docs/wiring.md`](docs/wiring.md) | Wiring diagrams: 22V power distribution, room station and master station |
| [`docs/parts-list.md`](docs/parts-list.md) / [`.csv`](docs/parts-list.csv) | Full parts list with prices (about $3,013 total) |
| [`docs/room-station-install.md`](docs/room-station-install.md) | Step-by-step software install for a room station |
| [`docs/voice-assistant.md`](docs/voice-assistant.md) | Optional voice assistant: Linux Voice Assistant + microWakeWord on the panel, Whisper, OpenAI and Piper on Home Assistant |
| [`docs/design-notes.md`](docs/design-notes.md) | Why it is built this way: power, audio, cooling, Pi vs ESP32 |
| [`scripts/install-room-station.sh`](scripts/install-room-station.sh) | One-shot installer for a room station **or the master** (it asks which) |
| [`hub/`](hub/) | Asterisk set-up on Home Assistant: panel extensions, intercom dialplan, REST user |
| [`home-assistant/`](home-assistant) | Room panel dashboard for Home Assistant, plus do-not-disturb helpers and intercom scripts |
| [`cad/room-faceplate-7in-landscape/`](cad/room-faceplate-7in-landscape) | 3D-printable room faceplate for the 7" display in landscape (bezel, display carrier, back plate, mic dongle clip): STL, STEP, Fusion files and build script |
| [`cad/room-faceplate-5in-landscape/`](cad/room-faceplate-5in-landscape) | The same for the 5" display |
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
intercom-room-setup --voice         # add the voice assistant (docs/voice-assistant.md)
```

## Status

| Part | Status |
| --- | --- |
| Parts list | Done |
| Room faceplates (7" and 5" landscape) | Designed and collision-checked; test-print one before printing all seven |
| Room install guide and script | Written; not yet tested on hardware |
| Master faceplate | Designed: 3-piece print, checked against the 10.1" display STEP ([`cad/master-faceplate/`](cad/master-faceplate/)) |
| Room panel dashboard | Done; call buttons log only until Asterisk is set up |
| Hub setup (Home Assistant + Asterisk dialplan) | To do |
| Voice assistant (wake word, Whisper, OpenAI, Piper) | Written ([`docs/voice-assistant.md`](docs/voice-assistant.md)); not yet tested on hardware |
| Door station firmware | To do |
