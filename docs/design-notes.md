# Design notes

Why the system is built the way it is. The decisions were made while planning the replacement of an M&S Systems MC602 wired intercom (7 room stations, 1 master, 1 door station).

## System layout

| Station | Hardware | Software |
| --- | --- | --- |
| 7 rooms | Raspberry Pi 5 (4GB) + 7" Touch Display 2, MAX98357A amp, INMP441 mic, slim 40 × 28 mm speaker | Pi OS Lite, Chromium kiosk, PipeWire echo cancel, baresip |
| Master | Raspberry Pi 5 (4GB) + 10.1" Touch Display 2, HiFiBerry Amp4 Pro, two 3" speakers, ReSpeaker XVF3800 USB mic | Same as rooms, louder audio |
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

- Each room has a home-run 4-conductor cable back to the old master location. One pair carries **24V DC** from a central supply (about 150W, fused per run); a 24V → 5V 5A buck converter sits behind each screen. Data goes over Wi-Fi. The second pair is spare (can be paralleled to halve voltage drop).
- At ~8W per station, 22 AWG wire over a 150 ft run drops about 1.6V at 24V, well within the buck converter's input range. 48V was considered and rejected: harder-to-find converters for little gain.
- The master runs its Pi, screen and amp from a separate 20V 4A supply on the 110V at the master location, keeping its higher audio load off the shared 24V bus.
- The old MC602 master was hardwired to 120V. Turn off its breaker before removing it.

## Audio

- Rooms: ~3W into a slim speaker — clear and loud enough for voice, thin for music. Options for real music: a bigger 2.5–3" faceplate speaker with a 24V amp, or a ceiling speaker per room driven by a 24V class-D amp.
- Echo cancellation runs in software (PipeWire WebRTC) on the rooms and in hardware (XVF3800) on the master.
- Calls auto-answer like the old intercom. For bedroom privacy, a do-not-disturb switch on the dashboard checked by the hub dialplan is preferred over manual answer.

## Cooling

The Pi sits in the 80 mm deep wall box behind the display. Use a large passive heatsink, no fan. Test one station for 24 hours in the wall: `vcgencmd measure_temp` should stay under ~70 °C and `vcgencmd get_throttled` should report `0x0`. Add the official Active Cooler only to stations that run hot.

## Faceplates

Room faceplate files are in [`cad/room-faceplate`](../cad/room-faceplate). The master faceplate (10.1" screen, two 3" speakers) is still to be designed; it needs the old master's wall opening size, screw spacing and faceplate size.
