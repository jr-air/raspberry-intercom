# Wiring

Three diagrams: how 22V reaches the stations, the room station, and the master.
Every station is built the same way. A **HiFiBerry Amp4 Pro** sits on the Pi 5 and
runs off 22V. It drives the speaker and also powers the Pi and the display, so no
station needs a buck converter. Rooms use a **USB mini mic dongle**. The master
uses a reSpeaker Flex USB mic array.

> **Safety:** the old MC602 master was wired to 110/120V. Turn its breaker off
> before you touch anything at the master location. If you're not comfortable
> wiring mains, have an electrician fit the supply.

## 1. Power distribution (at the master location)

![Power distribution](img/wiring-power.svg)

- **Supply:** one **Mean Well LRS-350-24**, with its output trimmed to **22V**, feeds a fuse block with a 0V bus.
  - Trim it with nothing connected.
  - The Amp4 Pro's absolute maximum is 24V. HiFiBerry also recommends higher voltages for 8 ohm speakers, which every station uses.
- **Fuses:** each run gets its own fuse, so a short in one room only takes out that room.
  - Rooms: 2A each.
  - Master: 3A. It sits next to the supply.
  - Door station: 1A. It has its own small buck converter to 5V at the door.
- **Labels:** label both ends of every run before you disconnect the old system.

## 2. Room station (x7)

![Room station wiring](img/wiring-room.svg)

| From | To | Notes |
| --- | --- | --- |
| Pair A, +22V | Amp4 Pro DC input + | |
| Pair A, 0V | Amp4 Pro DC input - | |
| Pair B (2 wires) | — | Insulate and fold back, or parallel them with pair A to halve the voltage drop on long runs |
| Amp4 Pro (stacked on the Pi 5) | Pi 5 | Powers the Pi through the header, so the Pi gets no separate supply |
| Amp4 Pro **L+ / L-** | Speaker + / - | PUI AS09008PO-11-R, 8 ohm. Leave R+/R- unconnected. Never connect a speaker lead to ground |
| Amp4 Pro 5V output / GND | Display power lead red / black | The HAT covers GPIO pins 4 and 6. See the note below |
| Pi **DISP 1** port | Display DSI connector | Ribbon supplied with the display |
| Pi USB-A port | Short USB-A extension → USB mini mic dongle | The dongle lies in its channel behind the bezel's mic port |

- **Display power:** the Amp4 Pro covers GPIO pins 4 and 6, so the display can't plug into them. Connect its red/black lead to the Amp4 Pro's **5V output (up to 5A)** instead.
  - Check the 5V/GND marking on your board.
  - If it's bare pads, solder on a 2-pin header, or the lead itself.
  - The same regulator feeds the Pi, the display and the USB mic, which is well within 5A.
- **Pins in use:** the Amp4 Pro uses GPIO 2 and 3 (I2C, pins 3 and 5) and GPIO 18-21 (pins 12, 35, 38, 40). Don't wire anything else to those pins.
- **Display port:** if you plug the ribbon into **DISP 0** instead, tell the install script. It asks which port.
- **Boot config:** the installer enables the amp with `dtoverlay=hifiberry-amp4pro,slave` and turns HDMI audio off. It also caps the amp's digital volume at -10 dB, so that 100% in software stays within the speaker's rating.

## 3. Master station

![Master station wiring](img/wiring-master.svg)

| From | To | Notes |
| --- | --- | --- |
| Fuse block (3A fuse) | Amp4 Pro DC input | 22V from the shared supply |
| Amp4 Pro (stacked on the Pi 5) | Pi 5 | Powers the Pi through the header, so the Pi gets no separate supply |
| Amp4 Pro L+ / L- | Left speaker pair + / - | Two PUI AS07104PO in series (top + to L+, top - to bottom +, bottom - to L-): 8 ohm, left end cap |
| Amp4 Pro R+ / R- | Right speaker pair + / - | Same series wiring, right end cap. Do not bridge L and R |
| Pi DISP 1 port | 10.1" display DSI connector | |
| Amp4 Pro 5V output / GND | Display power lead red / black | As on the rooms |
| Pi USB-A port | reSpeaker Flex core board USB-C | USB audio: mic in |
| reSpeaker core board FPC | Linear mic board | 20 cm 24-pin ribbon, supplied |

- **reSpeaker outputs:** leave the reSpeaker core board's **speaker JST and 3.5 mm jack unconnected**. All audio out goes through the Amp4 Pro.
- **Boot config:** the installer enables the amp with `dtoverlay=hifiberry-amp4pro,slave` and turns HDMI audio off with `dtoverlay=vc4-kms-v3d,noaudio` in `/boot/firmware/config.txt`.
  - It also sets `display_auto_detect=0` and `force_eeprom_read=0`, so the firmware doesn't load the HAT's own overlay from its EEPROM.
  - On the Pi 5 the card must run as clock slave.
  - It caps the master amp at -12 dB.
