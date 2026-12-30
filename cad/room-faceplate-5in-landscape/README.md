# Room faceplate, 5" landscape

The standard room faceplate for the 5" screen. It's the 5" version of the
[7" landscape faceplate](../room-faceplate-7in-landscape/README.md), with the same parts:

- **Screen:** Raspberry Pi Touch Display 2, 5", turned sideways (1280 × 720), with the Pi 5 on its back and a **HiFiBerry Amp4 Pro** stacked on the Pi.
- **Speaker:** PUI Audio AS09008PO-11-R (8 Ω, 5 W rated / 8 W max), screwed to the bezel through its own slots.
- **Mic:** a USB mini mic dongle behind a mic port.

It is sized for the real wall opening, 123 × 158 mm (assumed centred between the
two wall screws), with about 90 mm of depth.

**Bezel 155 × 186 × 20 mm.** The glass is 12 mm from the top. The 82 mm strip
under the screen has the speaker grille in the middle and the mic port at the
bottom right. The dongle lies in a channel that runs up the right of the speaker.

Checked for collisions against Raspberry Pi's 5" display STEP model (its back pan, mounting brackets and Pi standoffs placed as built: Pi USB/Ethernet end on the left seen from the front), a Pi 5 +
Amp4 Pro stack, PUI's STEP model of the speaker, the mic dongle, the wall screw
heads and the wall around the opening. The only contacts are the intended ones:

- glass in its frame
- carrier on its posts and on the screen's back-pan rim
- speaker on its posts
- foam gasket between the speaker and the bezel
- dongle under its clip

The Pi stack has 15.7 mm to spare at the top of the opening.

| File | What it is | Print |
| --- | --- | --- |
| `room5in-landscape-front-bezel.stl` | Front bezel, 155 × 186 × 20 mm: glass locating frame, carrier posts, speaker grille and four speaker posts, mic port, dongle channel and clip posts | Face-down on textured PEI |
| `room5in-landscape-display-carrier.stl` | Frame, 132 × 111 × 4 mm. It presses the screen's back-pan rim into the bezel and screws to four bezel posts. The Pi, its standoffs and the pan's four raised mounting brackets sit in its opening. The opening is symmetric, with notches at both ends for the cross-wise pair of brackets, so the screen fits either way round | Flat |
| `room5in-landscape-wall-back-plate.stl` | Back plate, 149.4 × 180.4 × 12 mm. A 112 × 154 mm cut-out passes the Pi stack and the speaker. On the left (seen from the front), where the USB cables run, it widens by 5 mm, out to the carrier opening's edge and over the carrier opening's height only, to make room for the USB cables | Flat, wall side down |
| `room5in-landscape-mic-dongle-clip.stl` | 31 × 6 × 2 mm bar that holds the dongle in its channel | Flat |
| `room5in-landscape-faceplate-assembly.step` | All printed parts in place | — |
| `room5in-landscape-faceplate.f3d` | Editable Fusion design. Reference bodies for the screen, Pi stack, speaker and dongle are hidden | — |
| `build-5in-landscape-fusion.py` | The Fusion script that builds the design (all dimensions at the top) | — |

## Assembly

| Part | Held by |
| --- | --- |
| Display, Pi and Amp4 Pro | Fit the heatsink to the Pi. Screw the Pi to the screen's four standoffs with its USB/Ethernet ports facing the screen's bottom edge, then fit the Amp4 Pro on the Pi. Wire the display's power lead to the Amp4 Pro's 5V output (see [wiring](../../docs/wiring.md#2-room-station-x7)). The glass sits in a locating frame. The carrier presses the screen's back-pan rim and is fixed with 4 × M3 × 8 self-tapping screws into the bezel posts, heads in counterbores. |
| Speaker | Solder the wires on first. Stick a 2 mm closed-cell foam strip round the speaker's front lip and set it face-down over the grille, solder tabs to the left. Four Ø6.5 posts in the frame's corners set a 1.5 mm gasket gap. Fix it with 4 × M3 × 5 self-tapping screws through its slots, with small washers. Wire it to the Amp4 Pro's **left** channel. |
| USB mic dongle | Plug it into a short USB-A extension. Lay it face-down in its channel with the dongle at the bottom (closed) end, over the mic port, and the extension running up and out of the open top end. Screw the clip across the channel, just above the dongle body, with 2 × M2 × 5 self-tapping screws. Route the extension through the back plate cut-out to a Pi USB port. |
| Front bezel | 4 × M3 screws into heat-set inserts in the back plate's bosses (top and bottom, 80 mm apart). |

The speaker's back is open to the wall cavity. A loose wad of acoustic foam
behind it cuts how much carries into the room behind. (Setting `BACK_BOX = True`
in the build script adds an optional closed back box.)

## Software

Install with `DISPLAY_SIZE` 5 and rotation **90**. If the picture is upside down, use **270**.
