# Room faceplate, 7" landscape, AS09008PO speaker + Amp4 Pro

A landscape version of the [7" room faceplate](../room-faceplate/README.md), built
around the Amp4 Pro set-up:

- **Screen:** Raspberry Pi Touch Display 2, 7", turned sideways (1280 × 720).
- **Speaker:** PUI Audio AS09008PO-11-R (90 × 50 × 38.5 mm, 8 Ω, 5 W rated / 8 W max) in a closed printed back box.
- **Amp:** a HiFiBerry Amp4 Pro on the Pi, run off the 22 V rail. It also powers the Pi, so there is no buck converter and no electronics shelf.
- **Mic:** a USB mini mic dongle (Adafruit 3367 or SparkFun COM-18488) behind a mic port.

It is sized for the real wall opening: an open metal mount 123 × 158 mm (assumed
centred between the two wall screws, 167 mm apart), with about 90 mm to the drywall
on the far side. The Pi sits in the top of the opening and the speaker in the bottom,
under the screen.

**Bezel 202 × 207 × 20 mm** (the portrait 7" is 155 × 248). The glass is 12 mm
from the top, as on the portrait 7". The 75 mm strip under the screen has the
speaker grille in the middle and the mic port on the right.

Checked for collisions against Raspberry Pi's 7" display STEP model (including its
sheet-metal back pan and Pi standoffs), a Pi 5 + Amp4 Pro stack, the speaker, the mic
dongle, the wall screw heads and the wall around the opening. The only contacts are
the intended ones: glass in its frame, carrier on its posts and on the screen's four
mounting tabs, back box on its posts, gasket between speaker and bezel, and the
dongle under its clip. The speaker check uses PUI's own STEP model of the
AS09008PO-11-WR-R. Nothing goes more than 26.4 mm into the wall (the back box). The Pi
stack is about 24 mm deep and clears the back plate by 7 mm.

| File | What it is | Print |
| --- | --- | --- |
| `room7in-landscape-front-bezel.stl` | Front bezel, 202 × 207 × 20 mm: glass locating frame, carrier posts, speaker grille (Ø2.4 holes over the cone), back-box posts, mic port, dongle channel and clip posts | Face-down on textured PEI |
| `room7in-landscape-display-carrier.stl` | Frame, 156 × 140 × 4 mm. It presses the screen's four mounting tabs into the bezel and screws to the four bezel posts. The Pi, its standoffs and the display cable sit in its 128 × 62 mm opening | Flat |
| `room7in-landscape-wall-back-plate.stl` | Back plate, 196 × 202 × 12 mm, screws to the wall mount. A 112 × 154 mm cut-out passes the Pi stack and the back box | Flat, wall side down |
| `room7in-landscape-speaker-back-box.stl` | Closed box, 98.6 × 55.1 × 44.3 mm, with four screw ears. Its top pocket holds the speaker's frame, and it has 5.6 mm of room past the solder tabs at the left end | Floor on the bed, supports under the four ears |
| `room7in-landscape-mic-dongle-clip.stl` | 8 × 36 × 2 mm bar that holds the dongle against the mic port | Flat |
| `room7in-landscape-faceplate-assembly.step` | All printed parts in place | — |
| `room7in-landscape-faceplate.f3d` | Editable Autodesk Fusion design. Reference bodies for the screen, its tabs and standoffs, the Pi stack, speaker and dongle are hidden | — |
| `build-7in-landscape-fusion.py` | The Fusion script that builds the design from scratch (all dimensions at the top). Set `BACK_BOX = False` at the top for the no-box version | — |
| `room7in-landscape-front-bezel-nobox.stl` | **No-box version** of the front bezel: the same, but the back-box posts are replaced by four short posts that take the speaker's own mounting slots. Print it instead of the bezel and back box above | Face-down on textured PEI |
| `room7in-landscape-faceplate-nobox.f3d` | Editable Fusion design of the no-box version | — |

## How each part is held

| Part | Held by |
| --- | --- |
| 7" display, Pi and Amp4 Pro | Screw the Pi to the screen's four standoffs first, with the USB/Ethernet ports facing the screen's bottom edge as Raspberry Pi's instructions say, then fit the Amp4 Pro on the Pi. The glass sits in a locating frame: the bezel's left wall locates the left edge and a 2 mm frame does the other three sides. The carrier presses the screen's four mounting tabs and is fixed with 4 × M3 × 8 self-tapping screws into the four bezel posts, heads in counterbores. |
| AS09008PO speaker | Solder the wires on first. Stick a 2 mm closed-cell foam strip (about 2 mm wide) round the speaker's front lip, then set the speaker face-down over the grille with its solder tabs to the left (towards the screen's left edge). Fit the back box over it: its top pocket captures the speaker's frame and presses the flange's back face, squeezing the foam to 1.5 mm. That seals the speaker to the grille and leaves the cone's surround about 1.5 mm clear of the bezel face. 4 × M3 × 5 self-tapping screws go through the box's ears into four bezel posts. Lead the wires out through the Ø4 hole in the box floor, next to the solder tabs, and seal it with hot glue. |
| AS09008PO speaker, no-box version | Solder the wires on, stick the same 2 mm foam strip round the front lip, and set the speaker face-down over the grille. Four Ø6.5 posts in the frame's corners (between the cone and the lip) sit on the flange's front face and set the same 1.5 mm gasket gap. Fix it with 4 × M3 × 5 self-tapping screws through the speaker's slots from behind, with small washers since the slots are 4.5 mm wide. The back of the speaker is open to the wall cavity, so calls will be heard more clearly in the room on the other side of the wall. A loose wad of acoustic foam or mineral wool behind the speaker cuts most of that. |
| USB mic dongle | Plug the dongle into a short USB-A extension. Lay it face-down in its channel with the dongle body at the closed (right) end, over the mic port, and the extension running towards the middle. Screw the clip across it with 2 × M2 × 5 self-tapping screws. Route the extension through the back plate cut-out to the Pi's USB port. |
| Front bezel | 4 × M3 screws into heat-set inserts in the back plate's bosses (top and bottom, 80 mm apart), as on the other room bezels. |

## Assumptions to check

- **Mic dongle:** the dongle is assumed to pick up sound through its flat face. If yours has its sound hole on the end, tell me and the channel can be turned.
- **Wall opening:** the opening is assumed to be centred between the two wall screws. If a room's opening is offset or smaller, the Pi has 9 mm to spare at the top and the back box 3 mm at the bottom.

## Software

- Install with `DISPLAY_SIZE` 7, rotation **90**. If the picture is upside down, run `--rotate` and choose **270**. The installer sets the matching touch rotation.
- Audio is set up like the master's: `dtoverlay=hifiberry-amp4pro,slave`, HDMI audio off, a USB mic, and the Amp4 Pro's digital volume capped so that 100% stays safe for the speaker. At 22 V the Amp4 Pro can far exceed the speaker's 8 W maximum. The installer only offers this for the master so far, so it needs a room option for "Amp4 Pro + USB mic" before the first build.
