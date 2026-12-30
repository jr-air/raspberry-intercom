# Room faceplate, 7" landscape

The standard room faceplate for the 7" screen. The 5" version is in
[`../room-faceplate-5in-landscape`](../room-faceplate-5in-landscape). It holds:

- **Screen:** Raspberry Pi Touch Display 2, 7", turned sideways (1280 × 720), with the Pi 5 on its back and a **HiFiBerry Amp4 Pro** stacked on the Pi.
- **Speaker:** PUI Audio AS09008PO-11-R (90 × 50 × 38.5 mm, 8 Ω, 5 W rated / 8 W max), screwed to the bezel through its own slots. The Backyard station uses the water-resistant -WR version, which is the same size.
- **Mic:** a USB mini mic dongle (Adafruit 3367 or similar) behind a mic port.

It is sized for the real wall opening: an open metal mount 123 × 158 mm (assumed
centred between the two wall screws, 167 mm apart), with about 90 mm to the drywall
on the far side. The Pi and Amp4 Pro sit in the top of the opening. The speaker
sits in the bottom, under the screen.

**Bezel 202 × 207 × 20 mm.** The glass is 12 mm from the top. The 75 mm strip
under the screen has the speaker grille in the middle and the mic port on the
right.

Checked for collisions against Raspberry Pi's 7" display STEP model (including its
back pan, mounting tabs and Pi standoffs, placed as built and confirmed by measurement:
the Pi's USB/Ethernet end is on the left seen from the front, 48.4 mm from the glass's
left edge), a Pi 5 + Amp4 Pro stack, PUI's STEP model
of the speaker, the mic dongle, the wall screw heads and the wall around the
opening. The only contacts are the intended ones:

- glass in its frame
- carrier on its posts and on the screen's four mounting tabs
- speaker on its posts
- foam gasket between the speaker and the bezel
- dongle under its clip

The Pi's USB/Ethernet jacks clear the back plate's original cut-out edge by 7 mm; the left widening adds room for the USB plug and cable. The speaker reaches 21.4 mm into the
wall.

| File | What it is | Print |
| --- | --- | --- |
| `room7in-landscape-front-bezel.stl` | Front bezel, 202 × 207 × 20 mm: glass locating frame, carrier posts, speaker grille and four speaker posts, mic port, dongle channel and clip posts | Face-down on textured PEI |
| `room7in-landscape-display-carrier.stl` | Frame, 156 × 140 × 4 mm. It presses the screen's four mounting tabs into the bezel and screws to four bezel posts. The Pi, its standoffs and the display cable sit in its opening | Flat |
| `room7in-landscape-wall-back-plate.stl` | Back plate, 196 × 202 × 12 mm, screws to the wall mount. A 112 × 154 mm cut-out passes the Pi stack and the speaker. On the left (seen from the front), where the USB cables run, it widens by 10 mm, out to the carrier opening's edge and over the carrier opening's height only, to make room for the USB cables | Flat, wall side down |
| `room7in-landscape-mic-dongle-clip.stl` | 8 × 36 × 2 mm bar that holds the dongle against the mic port | Flat |
| `room7in-landscape-faceplate-assembly.step` | All printed parts in place | — |
| `room7in-landscape-faceplate.f3d` | Editable Autodesk Fusion design. Reference bodies for the screen, Pi stack, speaker and dongle are hidden | — |
| `build-7in-landscape-fusion.py` | The Fusion script that builds the design from scratch (all dimensions at the top) | — |

## Assembly

| Part | Held by |
| --- | --- |
| Display, Pi and Amp4 Pro | Fit the heatsink to the Pi. Screw the Pi to the screen's four standoffs with its USB/Ethernet ports facing the screen's bottom edge, as Raspberry Pi's instructions say, then fit the Amp4 Pro on the Pi. Wire the display's power lead to the Amp4 Pro's 5V output (see [wiring](../../docs/wiring.md#2-room-station-x7)). The glass sits in a locating frame: the bezel's left wall locates the left edge and a 2 mm frame does the other three sides. The carrier presses the screen's four mounting tabs and is fixed with 4 × M3 × 8 self-tapping screws into the bezel posts, heads in counterbores. |
| Speaker | Solder the wires on first. Stick a 2 mm closed-cell foam strip (about 2 mm wide) round the speaker's front lip and set it face-down over the grille, solder tabs to the left. Four Ø6.5 posts in the frame's corners sit on the flange, squeezing the foam to 1.5 mm. That seals the speaker to the grille and leaves the cone's surround about 1.5 mm clear. Fix it with 4 × M3 × 5 self-tapping screws through its slots, with small washers since the slots are 4.5 mm wide. Wire it to the Amp4 Pro's **left** channel. |
| USB mic dongle | Plug the dongle into a short USB-A extension. Lay it face-down in its channel with the dongle body at the closed (right) end, over the mic port, and the extension running towards the middle. Screw the clip across it with 2 × M2 × 5 self-tapping screws. Route the extension through the back plate cut-out to a Pi USB port. |
| Front bezel | 4 × M3 screws into heat-set inserts in the back plate's bosses (top and bottom, 80 mm apart). |

The speaker's back is open to the wall cavity, so calls carry into the room on
the other side of the wall more than with a sealed box. A loose wad of acoustic
foam or mineral wool behind the speaker cuts most of that. (Setting
`BACK_BOX = True` in the build script adds an optional closed back box.)

## Assumptions to check

- **Mic dongle:** it's assumed to pick up sound through its flat face.
- **Wall opening:** it's assumed to be centred between the wall screws. If one is offset, the Pi has about 9 mm to spare at the top.

## Software

Install with `DISPLAY_SIZE` 7 and rotation **90**. If the picture comes out upside down, use **270**. The installer sets up the Amp4 Pro and the USB mic, and caps the amp at -10 dB so that 100% stays safe for the speaker.
