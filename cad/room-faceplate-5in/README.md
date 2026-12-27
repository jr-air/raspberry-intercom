# Room faceplate, 5" (Raspberry Pi Touch Display 2, 5", portrait)

A smaller version of the [7" room faceplate](../room-faceplate/README.md) for the
5" Touch Display 2 (91.5 × 143.4 mm, 720 × 1280 portrait, the same resolution as
the 7"). It fits the same wall box (screws 167 mm apart, 108 × 146 mm opening) and
uses the Amazon speaker (27 × 30 × 15 mm with ears 37 mm apart), the round INMP441
mic mount and the MAX98357A amp.

For the screen turned sideways (1280 × 720), see the
[5" landscape faceplate](../room-faceplate-5in-landscape/README.md).

**Bezel 155 × 203 mm** (the 7" is 155 × 248): the screen's glass sits 17.5 mm from
the top, with the mic, speaker and amp in a strip below it. The Pi mounts on the
screen's own standoffs, USB end up as on the 7"; the screen is that far down so the
Pi stays inside the wall-box opening (it ends 1.9 mm below the opening's top edge). The speaker is off-centre (right
of the middle) because the wall box's bottom screw is in the middle, right where a
centred speaker would need its opening in the back plate.

Checked for collisions against Raspberry Pi's 5" display STEP model, the mic and amp
STEP models, the Amazon speaker, a Pi 5 and the wall-box screw heads: the only
contacts are the intended ones (glass in its frame, carrier on its posts and on the
screen's back-pan rim, mic board on its sound post, Pi on the screen's standoffs).

| File | What it is | Print |
| --- | --- | --- |
| `room5in-front-bezel.stl` | Front bezel, 155 × 203 × 20 mm: glass locating frame, carrier posts, speaker frame with grille and ear posts, round mic cup with sound post, amp posts | Face-down on textured PEI |
| `room5in-display-carrier.stl` | U-shaped frame, 115 × 132.5 × 4 mm, like the 7" carrier: it presses the screen into the bezel and screws to the four bezel posts. The Pi sits in its 67.6 mm wide opening | Flat |
| `room5in-wall-back-plate.stl` | Back plate, 149.4 × 197.4 × 12 mm, screws to the wall box | Flat, wall side down |
| `room5in-mic-retainer.stl` | Round mic clip, Ø16.3 × 2 mm (same as the 7") | Flat |
| `room5in-electronics-shelf.stl` | Shelf for the buck converter with six zip-tie slots (same as the 7") | Flange flat on the bed |
| `room5in-faceplate-assembly.step` | All printed parts in place | — |
| `room5in-faceplate.f3d` | Editable Autodesk Fusion design (reference blocks for the screen, its Pi standoffs and the Pi are hidden bodies) | — |
| `build-5in-fusion.py` | The Fusion script that builds the design from scratch (all dimensions at the top) | — |

## How each part is held

| Part | Held by |
| --- | --- |
| 5" display and Pi | The Pi is screwed to the screen's own four standoffs first (with the screws that come with the display, USB end up, as on the 7"), so screen and Pi go in as one unit. The glass sits in a locating frame on the back of the bezel, and the display carrier, a U-shaped frame like the 7" one, presses the screen's flat back-pan rim (2.2 mm down each side, 5 mm along the bottom) against the bezel. It's fixed with 4 × M3 × 8 self-tapping screws into the four bezel posts, heads in 2.5 mm counterbores. The carrier doesn't screw into the screen and nothing sits between the screen and the Pi: the Pi, its standoffs and the screen's bosses are all inside the carrier's opening. It has no top bar because the Pi reaches the top of the screen. |
| Pi 5 | Sits 2.5 mm behind the screen's back, inside the carrier's opening, and reaches through the back plate's opening into the wall box (it ends 1.9 mm below the opening's top edge). |
| Amazon speaker | In its frame behind the grille, ears screwed to two posts (M2.5 self-tapping into 2.0 mm pilots). Its back reaches through an opening in the back plate. |
| Mic board | Same round cup, sound post and retainer as the 7" (header on the mic-chip side, wires soldered to the long pins). |
| Amp | Two Ø5 mm posts right of the speaker, M2 × 5 self-tapping screws, terminal edge up. |
| Buck converter | Zip-tied to the shelf (as the 7"). |
| Bezel | Slides over the back plate and is fixed with four M3 screws into heat-set inserts: two through the bottom edge (at X ±45) and two through the top edge (at X ±40). The bottom ones are wider apart than the top ones so they clear the speaker and the mic. |

## Hardware per room

| Item | Qty |
| --- | --- |
| M3 heat-set inserts | 6 (4 bezel bosses, 2 shelf bosses) |
| Pi to the screen's standoffs | the 4 screws supplied with the display |
| M2.5 × 5–6 mm self-tapping screws, speaker ears | 2 |
| M3 × 8 mm self-tapping screws, carrier to bezel posts | 4 |
| M3 × 8 mm screws, bezel top and bottom edges | 4 |
| M3 × 6 mm screws, shelf | 2 |
| M2 × 5 mm self-tapping screws, amp | 2 |

## Software

Install it like a 7" room station. When the installer (v2.19 or later) asks
**"Touch Display 2 size: 7 or 5"**, answer **5**: it then uses the 5" overlay
(`dtoverlay=vc4-kms-dsi-ili9881-5inch`) instead of the 7" one. The 5" has the same
720 × 1280 resolution, so the room dashboards work unchanged, just about 30 % smaller
on the glass. If the picture comes up upside down, set the rotation to 180 with
`intercom-room-setup --rotate`.
