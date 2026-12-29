# Design notes

Why the system is built the way it is. The decisions were made while planning the replacement of an M&S Systems MC602 wired intercom (7 room stations, 1 master, 1 door station).

## System layout

| Station | Hardware | Software |
| --- | --- | --- |
| 7 rooms | Raspberry Pi 5 (4GB) + 7" or 5" Touch Display 2 (landscape), HiFiBerry Amp4 Pro, PUI AS09008PO speaker (8 ohm, 5W), USB mini mic dongle | Pi OS Lite, Chromium kiosk, PipeWire echo cancel, baresip |
| Master | Raspberry Pi 5 (4GB) + 10.1" Touch Display 2, HiFiBerry Amp4 Pro, four PUI speakers (two in series per side), reSpeaker Flex XVF3800 USB mic | Same as rooms, stereo |
| Door | ESP32-S3 + INMP441 + MAX98357A, weatherproof speaker, push button | ESPHome intercom / SIP |
| Hub | Raspberry Pi 5 (4GB) or existing server | Home Assistant + Asterisk (SIP) + Music Assistant |

Calls are SIP: every station registers an extension on Asterisk (rooms 201–207, master 200, door 299). The touch screens show a Home Assistant dashboard per room.

## Why Raspberry Pi instead of ESP32-P4 for the rooms

ESP32-P4 touch panels (CrowPanel, Guition, Waveshare) were about $45 per room versus about $170 for a Pi, and could work. The Pi was chosen for long-term software support:

- SIP calling (Asterisk, baresip) and PipeWire echo cancellation are mature and widely used.
- The screen is an ordinary browser showing Home Assistant, so the UI changes without firmware.
- ESP32-P4 intercom support depended mainly on one community ESPHome project, and ESPHome's P4 support was still new.
- 4GB RAM was chosen over 2GB for headroom on future browser and Home Assistant updates (RAM cannot be upgraded later).

## Wiring and power

- Each room has a home-run 4-conductor cable back to the old master location. One pair carries **22V DC** from a central Mean Well LRS-350-24 trimmed to 22V, fused per run. Data goes over Wi-Fi. The second pair is spare (can be paralleled to halve voltage drop).
- Every station, rooms and master, has a HiFiBerry Amp4 Pro on its Pi. It runs straight off the 22V run, drives the speaker, and powers the Pi and display from its own 5V, 5A regulator, so there are no buck converters behind the screens.
- 22V rather than 24V: the Amp4 Pro is rated 24V absolute maximum, and 22V leaves margin while suiting its 8 ohm speakers. At roughly 15W per station, 22 AWG over a 150 ft run drops about 3V, which the Amp4 Pro's 12-24V input absorbs.
- The old MC602 master was hardwired to 120V. Turn off its breaker before removing it.

## Audio

- Rooms: a 90 × 50 mm PUI AS09008PO (8 ohm, 5W rated, 8W max, 85 dB) on the Amp4 Pro's left channel. The Amp4 Pro could deliver far more on 22V, so the installer caps its digital volume at -10 dB to keep 100% in software within the speaker's rating.
- The speaker screws to the bezel through its own slots and is sealed to the grille with a 2 mm foam gasket. Its back is open to the wall cavity, so some sound carries into the room behind. A loose wad of acoustic foam behind it helps.
- Mics: a USB mini mic dongle in each room, behind a mic port in the bezel. Echo cancellation runs in software (PipeWire WebRTC) on every station.
- Calls auto-answer like the old intercom. For bedroom privacy, a do-not-disturb switch on the dashboard checked by the hub dialplan is preferred over manual answer.

## Cooling

The Pi and Amp4 Pro sit in the open wall mount behind the display (123 × 158 mm, about 90 mm deep). Use a low-profile passive heatsink that fits under the Amp4 Pro, no fan. Test one station for 24 hours in the wall: `vcgencmd measure_temp` should stay under ~70 °C and `vcgencmd get_throttled` should report `0x0`. Add the official Active Cooler only to stations that run hot.

## Faceplates

Room faceplates: [`cad/room-faceplate-7in-landscape`](../cad/room-faceplate-7in-landscape) and [`cad/room-faceplate-5in-landscape`](../cad/room-faceplate-5in-landscape). Master faceplate: [`cad/master-faceplate`](../cad/master-faceplate).
