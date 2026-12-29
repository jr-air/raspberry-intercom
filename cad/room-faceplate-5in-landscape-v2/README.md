# Room faceplate, 5" landscape, AS09008PO speaker + Amp4 Pro

The 5" version of the [7" landscape faceplate](../room-faceplate-7in-landscape/README.md),
with the same set-up:

- **Screen:** Raspberry Pi Touch Display 2, 5", turned sideways (1280 × 720).
- **Speaker:** PUI Audio AS09008PO-11-R (8 Ω, 5 W rated / 8 W max). It comes in two versions: a closed printed back box, or a no-box bezel.
- **Amp:** a HiFiBerry Amp4 Pro on the Pi, run off the 22 V rail. There's no buck converter and no shelf.
- **Mic:** a USB mini mic dongle behind a mic port.

It is sized for the real wall opening, 123 × 158 mm (assumed centred between the
two wall screws), with about 90 mm of depth. The earlier
[5" landscape faceplate](../room-faceplate-5in-landscape/README.md), with the
small Amazon speaker and the I2S mic and amp boards, is unchanged.

**Bezel 155 × 186 × 20 mm**, the same size as the earlier 5" landscape. The glass
is 12 mm from the top. The 82 mm strip under the screen has the speaker grille in
the middle and the mic port at the bottom right. The dongle lies in a channel that
runs up the right of the speaker.

Checked for collisions against Raspberry Pi's 5" display STEP model, a Pi 5 +
Amp4 Pro stack, PUI's STEP model of the AS09008PO, the mic dongle, the wall
screw heads and the wall around the opening. Both versions were checked. The only
contacts are the intended ones: glass in its frame, carrier on its posts and on
the screen's back-pan rim, back box on its posts (or the speaker on its slot
posts), gasket between speaker and bezel, and dongle under its clip.

Clearances:

| Between | Gap |
| --- | --- |
| Back box and wall opening | 6.4 mm |
| Back box and back plate cut-out | 3 mm |
| Back box and carrier | 0.55 mm |
| Pi stack and top of the opening | 15.7 mm |

| File | What it is | Print |
| --- | --- | --- |
| `room5in-landscape-v2-front-bezel.stl` | Front bezel, 155 × 186 × 20 mm: glass locating frame, carrier posts, speaker grille, back-box posts, mic port, dongle channel and clip posts | Face-down on textured PEI |
| `room5in-landscape-v2-display-carrier.stl` | Frame, 132 × 111 × 4 mm. It presses the screen's back-pan rim into the bezel and screws to the four bezel posts. The Pi, its standoffs and the pan's bosses sit in its opening, and its bottom bar stays above the back box | Flat |
| `room5in-landscape-v2-wall-back-plate.stl` | Back plate, 149.4 × 180.4 × 12 mm. A 112 × 154 mm cut-out passes the Pi stack and the back box | Flat, wall side down |
| `room5in-landscape-v2-speaker-back-box.stl` | Closed box, 98.6 × 55.1 × 44.3 mm (the same box as the 7"). It has two screw ears on the left and two along the bottom, because the dongle channel takes the right side | Floor on the bed, supports under the four ears |
| `room5in-landscape-v2-mic-dongle-clip.stl` | 31 × 6 × 2 mm bar that holds the dongle in its channel | Flat |
| `room5in-landscape-v2-front-bezel-nobox.stl` | **No-box version** of the front bezel: four short posts take the speaker's own slots in place of the back-box posts. Print it instead of the bezel and back box above | Face-down on textured PEI |
| `room5in-landscape-v2-faceplate-assembly.step` | All printed parts in place (back-box version) | — |
| `room5in-landscape-v2-faceplate.f3d`, `room5in-landscape-v2-faceplate-nobox.f3d` | Editable Fusion designs of both versions. Reference bodies for the screen, Pi stack, speaker and dongle are hidden | — |
| `build-5in-landscape-v2-fusion.py` | The Fusion script that builds the design (all dimensions at the top). Set `BACK_BOX = False` for the no-box version | — |

## How each part is held

| Part | Held by |
| --- | --- |
| 5" display, Pi and Amp4 Pro | Screw the Pi to the screen's four standoffs first, with the USB/Ethernet ports facing the screen's bottom edge, then fit the Amp4 Pro on the Pi. The glass sits in a locating frame: the bezel's left wall locates the left edge and a frame does the other three sides. The carrier presses the screen's back-pan rim and is fixed with 4 × M3 × 8 self-tapping screws into the four bezel posts, heads in counterbores. |
| AS09008PO speaker, back box | Solder the wires on first. Stick a 2 mm closed-cell foam strip round the speaker's front lip, then set the speaker face-down over the grille with its solder tabs to the left. Fit the back box over it: its pocket captures the frame and squeezes the foam to 1.5 mm, which seals the speaker to the grille and leaves the cone's surround about 1.5 mm clear. 4 × M3 × 5 self-tapping screws go through the box's ears into the bezel posts. Lead the wires out through the Ø4 hole by the solder tabs and seal it with hot glue. |
| AS09008PO speaker, no box | The same foam strip. Four Ø6.5 posts in the frame's corners set the same 1.5 mm gap. Use 4 × M3 × 5 self-tapping screws through the speaker's slots, with small washers. The speaker's back is open to the wall cavity, so calls carry further into the room behind. A loose wad of acoustic foam or mineral wool behind it helps. |
| USB mic dongle | Plug it into a short USB-A extension. Lay it face-down in its channel with the dongle at the bottom (closed) end, over the mic port, and the extension running up and out of the open top end. Screw the clip across the channel, just above the dongle body, with 2 × M2 × 5 self-tapping screws. Route the extension through the back plate cut-out to the Pi's USB port. |
| Front bezel | 4 × M3 screws into heat-set inserts in the back plate's bosses (top and bottom, 80 mm apart), as on the other room bezels. |

## Assumptions to check

- **Mic dongle:** it's assumed to pick up sound through its flat face. If yours has its sound hole on the end, tell me and the channel can be turned.
- **Wall opening:** it's assumed to be centred between the wall screws.
- **Installer:** it needs a room option for "Amp4 Pro + USB mic", the same as the 7" landscape.

## Software

Install with `DISPLAY_SIZE` 5 and rotation **90**. If the picture is upside down, use **270**. Audio is set up like the master's, with the volume capped so that 100% stays safe for the speaker.
