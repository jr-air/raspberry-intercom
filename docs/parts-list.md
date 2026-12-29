# Parts list

Estimated total: **$3,013.27** (prices checked December 2026; "Estimate" rows are approximate, "Listed" rows are list prices). Rows with Qty 0 are alternatives.

Every room station uses the same parts: a Raspberry Pi 5 with a HiFiBerry Amp4 Pro on top (running off 22V and powering the Pi), a USB mini mic dongle, a PUI AS09008PO speaker and a Touch Display 2 (7" or 5") in a landscape faceplate.

The same data is in [parts-list.csv](parts-list.csv) for spreadsheets.

## Room stations ($2,262.40)

| Item | Qty | Unit | Total | Price basis | Where to buy | Notes |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Room: Raspberry Pi 5 (4GB) | 7 | $110.00 | $770.00 | Listed | Raspberry Pi resellers | 4GB for headroom on future Chromium/Home Assistant updates. RAM can't be upgraded later. |
| Room: Raspberry Pi Touch Display 2, 7" | 7 | $60.00 | $420.00 | Listed | [Raspberry Pi](https://raspberrypi.com/products/touch-display-2) | Mounted landscape in the 7" landscape faceplate (cad/room-faceplate-7in-landscape). The Pi mounts on its back. |
| Alt room screen: Raspberry Pi Touch Display 2, 5" | 0 | $40.00 | $0.00 | Listed | [Raspberry Pi](https://raspberrypi.com/products/touch-display-2) | Mounted landscape in the 5" landscape faceplate (cad/room-faceplate-5in-landscape). Same parts otherwise. |
| Room: high-endurance microSD, 32GB | 7 | $12.00 | $84.00 | Estimate | Amazon | Or boot from a small SSD/eMMC for longer life. |
| Room: low-profile passive heatsink for Pi 5 (no fan) | 7 | $8.00 | $56.00 | Estimate | Raspberry Pi resellers / Amazon | Must fit under the Amp4 Pro HAT. Test one station for 24h; add the official Active Cooler only if it runs above ~70C. |
| Room audio: HiFiBerry Amp4 Pro (2 x 30W) | 7 | $114.25 | $799.75 | Listed | [PiShop.us](https://www.pishop.us/product/hifiberry-amp4-pro/) | Class-D DAC/amp HAT. Runs off the 22V run and powers the Pi 5 and display (5V, up to 5A), so no buck converter. $74.90 direct from HiFiBerry before shipping and import charges. |
| Room mic: USB mini microphone dongle (Adafruit 3367) | 7 | $5.95 | $41.65 | Listed | [Adafruit](https://www.adafruit.com/product/3367) | Driverless USB mic, 22 x 18 x 7 mm. SparkFun COM-18488 is the same type. Lies face-down in the bezel channel behind the mic port. |
| Room mic: short USB-A extension, 15-20 cm (right-angle plug) | 7 | $4.00 | $28.00 | Estimate | Amazon | Pi USB-A port to the mic dongle. |
| Room speaker: PUI Audio AS09008PO-11-R, 90 x 50 x 38.5 mm, 8 ohm, 5W (8W max), 85 dB | 6 | $7.00 | $42.00 | Estimate | [DigiKey / Mouser](https://www.digikey.com/en/products/detail/pui-audio-inc/AS09008PO-11-R/13969315) | Screws to four bezel posts through its own slots, sealed to the grille with a 2 mm foam gasket. Wired to the Amp4 Pro left channel. |
| Backyard speaker: PUI Audio AS09008PO-11-WR-R (water-resistant cone) | 1 | $7.00 | $7.00 | Estimate | DigiKey / Mouser | Same size and ratings, for the Backyard station. |
| Room power: 18-20 AWG lead to the Amp4 Pro DC input | 7 | $2.00 | $14.00 | Estimate | Amazon | From the in-wall pair to the Amp4 Pro. Match the connector on your board. |

## Master ($408.87)

| Item | Qty | Unit | Total | Price basis | Where to buy | Notes |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Master: Raspberry Pi 5 (4GB) | 1 | $110.00 | $110.00 | Listed | Raspberry Pi resellers |  |
| Master screen: Raspberry Pi Touch Display 2, 10.1" | 1 | $80.00 | $80.00 | Listed | [Waveshare](https://www.waveshare.com/product/displays/lcd-oled/10.1inch-raspberry-pi-touch-display-2.htm) | 161.8 x 247.3 mm, 1200x1920 portrait, mounted landscape. Pi 5 only (uses 4 DSI lanes). Needs its own faceplate. |
| Master: microSD + low-profile passive heatsink | 1 | $20.00 | $20.00 | Estimate | As room parts |  |
| Master audio: HiFiBerry Amp4 Pro (2 x 30W) | 1 | $114.25 | $114.25 | Listed | [PiShop.us](https://www.pishop.us/product/hifiberry-amp4-pro/) | Runs off the shared 22V supply (own 3A fuse) and powers the Pi 5 and display. |
| Master speakers: PUI Audio AS07104PO-LW152-R, 71 x 41 x 26 mm, 4 ohm, 3W (5W max), 86 dBA, wire leads | 4 | $6.18 | $24.72 | Listed | [DigiKey 668-1444-ND](https://www.digikey.com/en/products/detail/pui-audio-inc/AS07104PO-LW152-R/4835136) | Two stacked in each end cap of the master faceplate, wired in series per side (8 ohm per channel). |
| Master mic: reSpeaker Flex XVF3800 Linear-4 (USB) | 1 | $54.90 | $54.90 | Listed | [Seeed Studio](https://www.seeedstudio.com/reSpeaker-Flex-XVF3800-Linear-4-p-6738.html) | 4 mics in a 110 mm row with 180 degree front pickup. The mic board sits behind the slots above the display, and the core board goes in the wall box on its 20 cm ribbon. |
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

## Power ($65.00)

| Item | Qty | Unit | Total | Price basis | Where to buy | Notes |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Power: Mean Well LRS-350-24, output trimmed to 22V | 1 | $40.00 | $40.00 | Estimate | Amazon / Digi-Key | Feeds all 8 stations and the door (roughly 15W per station). Trim to 22V with nothing connected: the Amp4 Pro is rated 24V absolute maximum. Mount in a proper enclosure. |
| Power: 24V to 5V buck converter (door station) | 2 | $5.00 | $10.00 | Estimate | Amazon / AliExpress | For the ESP32 door station only, plus a spare. Rated for at least 30V input. |
| Power: fused distribution (fuse holders, terminal blocks) | 1 | $15.00 | $15.00 | Estimate | Amazon / hardware store | One fuse per run: 2A per room, 3A for the master, 1A for the door. |

## Build ($75.00)

| Item | Qty | Unit | Total | Price basis | Where to buy | Notes |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Faceplates: ASA filament, 1 kg | 2 | $25.00 | $50.00 | Estimate | Any filament seller | 8 bezels + back plates + door housing, printed on the Bambu H2S with chamber heating. |
| Room hardware: per room 4 M3 heat-set inserts + 4 M3 x 8 screws (bezel), 4 M3 x 8 self-tapping (display carrier), 4 M3 x 5 self-tapping + washers (speaker), 2 M2 x 5 self-tapping (mic clip), 2 mm closed-cell foam tape (speaker gasket), ferrules, wire | 1 | $25.00 | $25.00 | Estimate | Amazon | See the faceplate READMEs. |
