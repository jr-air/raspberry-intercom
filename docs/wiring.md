# Wiring

Three diagrams: how 24V reaches the rooms, the room station, and the master.
Pin numbers are **physical pin numbers** on the Pi's 40-pin header (pin 1 is at
the end of the header farthest from the USB ports, on the inner row).

> **Safety:** the old MC602 master was wired to 110/120V. Turn its breaker off
> before you touch anything at the master location. If you're not comfortable
> wiring mains, have an electrician fit the 24V supply, or use a plug-in 24V
> supply instead.

## 1. Power distribution (at the master location)

![Power distribution](img/wiring-power.svg)

- One **Mean Well LRS-150-24** (24V, 6.5A) feeds a fuse block with a 0V bus.
- Each room run and the door run gets its own **2A fuse** on pair A. A short in
  one room then only takes out that room.
- The **master is not on this supply.** It runs from its own 20V brick (below),
  which keeps its louder amplifier off the shared 24V line.
- Label both ends of every run before you disconnect the old system.

## 2. Room station (x7)

![Room station wiring](img/wiring-room.svg)

### In-wall cable to buck converter to Pi

| From | To | Notes |
| --- | --- | --- |
| Pair A, +24V | Buck IN+ | |
| Pair A, 0V | Buck IN- | |
| Pair B (2 wires) | — | Insulate and fold back, or parallel them with pair A to halve the voltage drop on long runs |
| Buck OUT+ (5.1V) | USB-C pigtail VBUS (red) | 20 AWG pigtail, 15-20 cm |
| Buck OUT- | USB-C pigtail GND (black) | |

Set the buck to **5.1-5.2V with nothing connected** before plugging in the Pi.
Only set `PSU_MAX_CURRENT=5000` if the buck is genuinely rated for 5A or more
([install guide, Step 1](room-station-install.md#step-1-install-the-operating-system)).

### Pi to display, amp and mic

| Pi pin | Signal | Goes to |
| --- | --- | --- |
| DISP 1 port | DSI | Display DSI connector (ribbon supplied with the display) |
| 4 | 5V | Display power lead, red |
| 6 | GND | Display power lead, black |
| 2 | 5V | MAX98357A VIN |
| 34 | GND | MAX98357A GND |
| 36 (GPIO16) | Amp enable | MAX98357A SD |
| 40 (GPIO21) | I2S audio out | MAX98357A DIN |
| 12 (GPIO18) | I2S bit clock | MAX98357A BCLK **and** INMP441 SCK |
| 35 (GPIO19) | I2S word select | MAX98357A LRC **and** INMP441 WS |
| 38 (GPIO20) | I2S audio in | INMP441 SD |
| 1 | 3.3V | INMP441 VDD (**3.3V only**: 5V destroys the mic) |
| 39 | GND | INMP441 GND, and INMP441 L/R (left channel) |

- MAX98357A **GAIN**: leave it open for 9 dB. Tie it to GND through a 100 kΩ
  resistor for 15 dB if the speaker is too quiet.
- MAX98357A **+ / -** go to the speaker. Neither side is ground, so never connect
  a speaker lead to GND.
- If you plug the ribbon into **DISP 0** instead, tell the install script
  (it asks which port).
- The amp and mic share one I2S bus, driven by `dtoverlay=googlevoicehat-soundcard`.

## 3. Master station

![Master station wiring](img/wiring-master.svg)

| From | To | Notes |
| --- | --- | --- |
| 110V receptacle | 20V 4A supply (plug-in brick) | |
| 20V supply | Amp4 Pro DC input | Amp4 Pro accepts 12-24V. 12-20V is the recommended range with 4 ohm speakers |
| Amp4 Pro (stacked on the Pi 5) | Pi 5 | Powers the Pi through the header, so the Pi gets no separate supply |
| Amp4 Pro L+ / L- | Left speaker pair + / - | Two PUI AS07104PO in series (top + to L+, top - to bottom +, bottom - to L-): 8 ohm, left end cap |
| Amp4 Pro R+ / R- | Right speaker pair + / - | Same series wiring, right end cap. Do not bridge L and R |
| Pi DISP 1 port | 10.1" display DSI connector | |
| Amp4 Pro 5V output / GND | Display power lead red / black | The HAT covers GPIO pins 4 and 6. See the note below |
| Pi USB-A port | reSpeaker Flex core board USB-C | USB audio: mic in. The mic needs no I2S pins |
| reSpeaker core board FPC | Linear mic board | 20 cm 24-pin ribbon, supplied |

- **Display power:** the Amp4 Pro covers GPIO pins 4 and 6, so the display can't
  plug into them. The Amp4 Pro has its own **5V output (up to 5A)** for extra
  hardware: connect the display's red/black lead there. Check the 5V/GND marking
  on your board. If it's bare pads, solder on a 2-pin header (or the lead itself).
  The same regulator also feeds the Pi and the USB mic, which is well within 5A.
- **Pins in use:** the Amp4 Pro uses GPIO 2 and 3 (I2C, pins 3 and 5) and
  GPIO 18-21 (pins 12, 35, 38, 40). GPIO16 is reserved. Don't wire anything
  else to those pins.
- Leave the reSpeaker core board's **speaker JST and 3.5 mm jack unconnected**.
  All audio out goes through the Amp4 Pro.
- Enable the amp with `dtoverlay=hifiberry-amp4pro,slave` and turn HDMI audio off with `dtoverlay=vc4-kms-v3d,noaudio` in `/boot/firmware/config.txt` (the installer does both, and also sets `display_auto_detect=0` and `force_eeprom_read=0` so the firmware doesn't load the HAT's own overlay from its EEPROM). On the Pi 5 the card must run as clock slave.
