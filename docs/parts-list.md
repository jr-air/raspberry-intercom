# Parts list

Estimated total: **$2,215.52** (prices checked December 2026; "Estimate" rows are approximate, "Listed" rows are list prices). Rows with Qty 0 are alternatives.

The same data is in [parts-list.csv](parts-list.csv) for spreadsheets.

## Room stations ($1,449.00)

| Item | Qty | Unit | Total | Price basis | Where to buy | Notes |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Room: Raspberry Pi 5 (4GB) | 7 | $110.00 | $770.00 | Listed | Raspberry Pi resellers | 4GB for headroom on future Chromium/Home Assistant updates. RAM can't be upgraded later. |
| Room: Raspberry Pi Touch Display 2, 7" | 7 | $60.00 | $420.00 | Listed | [Raspberry Pi](https://raspberrypi.com/products/touch-display-2) | 120.24 x 189.32 mm, 720x1280 portrait, Pi mounts on its back. List price; some resellers charge more. |
| Room: high-endurance microSD, 32GB | 7 | $12.00 | $84.00 | Estimate | Amazon | Or boot from a small SSD/eMMC for longer life. |
| Room: large passive heatsink for Pi 5 (no fan) | 7 | $8.00 | $56.00 | Estimate | Raspberry Pi resellers / Amazon | Silent. Test one station for 24h first; add the official Active Cooler only if it runs above ~70C. |
| Room: MAX98357A I2S amplifier | 7 | $6.00 | $42.00 | Estimate | Amazon / Adafruit | About 3W at 5V. Swap for a 24V class-D board if you want more volume. |
| Room: INMP441 I2S microphone | 7 | $4.00 | $28.00 | Estimate | Amazon / AliExpress | Round module (Ø14 mm). Sits on a sound post in a round cup behind the faceplate mic port; wires must be soldered to its pins. |
| Room: slim enclosed speaker, 40 x 28 mm, max 12 mm deep | 7 | $4.00 | $28.00 | Estimate | Amazon / AliExpress | Fits the faceplate speaker frame. |
| Room: USB-C power pigtail, 20 AWG, 15-20 cm | 7 | $3.00 | $21.00 | Estimate | Amazon | Buck converter to the Pi's USB-C input (VBUS + GND). Thin 24-26 AWG pigtails cause undervoltage at 3A. |
| Alt room screen: Raspberry Pi Touch Display 2, 5" | 0 | $40.00 | $0.00 | Listed | [Raspberry Pi](https://raspberrypi.com/products/touch-display-2) | Cheaper, but needs a different faceplate. |

## Master ($404.52)

| Item | Qty | Unit | Total | Price basis | Where to buy | Notes |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Master: Raspberry Pi 5 (4GB) | 1 | $110.00 | $110.00 | Listed | Raspberry Pi resellers |  |
| Master screen: Raspberry Pi Touch Display 2, 10.1" | 1 | $80.00 | $80.00 | Listed | [Waveshare](https://www.waveshare.com/product/displays/lcd-oled/10.1inch-raspberry-pi-touch-display-2.htm) | 161.8 x 247.3 mm, 1200x1920 portrait. Pi 5 only (uses 4 DSI lanes). Needs its own faceplate. |
| Alt master screen: Raspberry Pi Touch Display 2, 7" | 0 | $60.00 | $0.00 | Listed | [Raspberry Pi](https://raspberrypi.com/products/touch-display-2) | Uses the same faceplate as the rooms. |
| Master: microSD + passive heatsink | 1 | $20.00 | $20.00 | Estimate | As room parts |  |
| Master audio: HiFiBerry Amp4 Pro (2 x 30W) | 1 | $74.90 | $74.90 | Listed | [HiFiBerry](https://www.hifiberry.com/shop/boards/amp4pro/) | Class-D DAC/amp HAT. Also powers the Pi 5 and display from one 12-24V supply, so no buck converter. Display's 5V leads need a stacking header or the HAT's 5V pads. |
| Master power: 20V 4A supply (runs off the 110V) | 1 | $35.00 | $35.00 | Estimate | HiFiBerry / Mean Well | Keeps the master's audio off the shared 24V bus. 12-20V is recommended with 4 ohm speakers. Needs a receptacle at the master location. |
| Master speakers: PUI Audio AS07104PO-LW152-R, 71 x 41 x 26 mm, 4 ohm, 3W (5W max), 86 dBA, wire leads | 4 | $6.18 | $24.72 | Listed | [DigiKey 668-1444-ND](https://www.digikey.com/en/products/detail/pui-audio-inc/AS07104PO-LW152-R/4835136) | Two stacked in each end cap of the master faceplate, wired in series per side (8 ohm per channel) |
| Master mic: reSpeaker Flex XVF3800 Linear-4 (USB) | 1 | $54.90 | $54.90 | Listed | [Seeed Studio](https://www.seeedstudio.com/reSpeaker-Flex-XVF3800-Linear-4-p-6738.html) | 4 mics in a 110 mm row with 180 degree front pickup. The mic board sits behind the slots above the display, and the core board goes in the wall box on its 20 cm ribbon. Replaces the round 99 mm XVF3800, which does not fit. |
| Master hardware: M3 x 12 bolts + nuts (6), M3 x 8 self-tapping (11), M3 x 5-6 self-tapping (8), M2.5 x 6 (4), 2 wall-box screws, foam tape, 1 mm closed-cell foam (mic gasket) | 1 | $5.00 | $5.00 | Estimate | Amazon / hardware store | See cad/master-faceplate/README.md. |

## Door station ($52.00)

| Item | Qty | Unit | Total | Price basis | Where to buy | Notes |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Door: ESP32-S3 dev board (N16R8) | 1 | $12.00 | $12.00 | Estimate | Amazon / AliExpress | No screen at the door, so an ESP32 is still the simplest choice. |
| Door: INMP441 I2S microphone | 1 | $4.00 | $4.00 | Estimate | Amazon / AliExpress |  |
| Door: MAX98357A I2S amplifier | 1 | $6.00 | $6.00 | Estimate | Amazon / Adafruit |  |
| Door: weatherproof 2" speaker | 1 | $10.00 | $10.00 | Estimate | Amazon / Parts Express |  |
| Door: doorbell pushbutton | 1 | $10.00 | $10.00 | Estimate | Amazon / hardware store | Or reuse the existing door station button if it still works. |
| Door: weatherproof housing | 1 | $10.00 | $10.00 | Estimate | Print in ASA or buy a box |  |

## Hub ($150.00)

| Item | Qty | Unit | Total | Price basis | Where to buy | Notes |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Hub: Raspberry Pi 5 (4GB) + PSU + case + SSD | 1 | $150.00 | $150.00 | Estimate | Raspberry Pi resellers | 4GB board is $110 list. Runs Home Assistant and Asterisk. Skip if you already have a server. |

## Power ($90.00)

| Item | Qty | Unit | Total | Price basis | Where to buy | Notes |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Power: 24V DC supply, ~150W (e.g. Mean Well LRS-150-24) | 1 | $30.00 | $30.00 | Estimate | Amazon / Digi-Key | 8 Pi stations at ~8W each plus the door is about 70W. Mount in a proper enclosure. |
| Power: 24V to 5V 5A buck converter | 9 | $5.00 | $45.00 | Estimate | Amazon / AliExpress | 7 rooms + door + 1 spare (the master is powered by its Amp4 Pro). Rated for at least 30V input. |
| Power: fused distribution (fuse holders, terminal blocks) | 1 | $15.00 | $15.00 | Estimate | Amazon / hardware store | One fuse per station run. |

## Build ($70.00)

| Item | Qty | Unit | Total | Price basis | Where to buy | Notes |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Faceplates: ASA filament, 1 kg | 2 | $25.00 | $50.00 | Estimate | Any filament seller | 8 bezels + back plates + door housing, printed on the Bambu H2S with chamber heating. |
| Misc: M2.5 x 5 and M3 x 6/8 screws, M3 heat-set inserts (6 per room), M3 x 8 self-tapping screws (6 per room), M2 x 5 self-tapping screws (2 per room, amp), M2.5 nylon standoffs, foam tape, ferrules, wire | 1 | $20.00 | $20.00 | Estimate | Amazon |  |
