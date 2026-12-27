# Room faceplate (Raspberry Pi Touch Display 2, 7")

Six printed parts replace an M&S MC602 room station plate. They hold a 7" Touch Display 2 in portrait, with the Pi 5 and the small boards inside the wall box. The design was checked for collisions against Raspberry Pi's official Touch Display 2 STEP model (RP-009154-DD-2), and its key dimensions against the mechanical drawing in the 7" product brief (RP-010429-MM-3, page 4).

| File | What it is | Print |
| --- | --- | --- |
| `room-front-bezel.stl` | Front bezel, 155 × 248 × 20 mm, with carrier posts, speaker screw posts, amp posts and a round mic cup with a sound post | Face-down on textured PEI |
| `room-display-carrier.stl` | Rigid frame that screws to the display's four mounting tabs and to the bezel, 149 × 156 × 4 mm, with flush outer edges: 10.5 mm side rails, 13.7 mm top bar, 16 mm bottom bar, 15 × 16 mm corner pads | Flat |
| `room-wall-back-plate.stl` | Back plate, 149.4 × 242.4 × 12 mm. Screws to the wall box | Flat, wall side down |
| `room-speaker-retainer.stl` | Plate that holds the speaker, 76 × 16 × 3.6 mm, screwed to two bezel posts | Flat |
| `room-mic-retainer.stl` | Round clip that holds the mic board, Ø16.3 × 2 mm, with a cross-shaped opening for the mic chip, small parts and header (at least 1.4 mm of plastic around the opening) | Flat |
| `room-electronics-shelf.stl` | L-shaped shelf for the buck converter, 100 × 9 × 40 mm, with six zip-tie slots | Flange flat on the bed |
| `room-faceplate-assembly.step` | All parts in place, plus reference blocks for the display and Pi (do not print those) | — |
| `room-faceplate.f3d` | Editable Autodesk Fusion design | — |

## How each part is held

| Part | Held by |
| --- | --- |
| 7" display | The display's four M2.5 mounting tabs (70.7 × 140 mm apart, on the back pan) are screwed to the **display carrier** with 4 × M2.5 screws. The carrier is screwed to four posts on the bezel with 4 × M3 self-tapping screws straight into 2.5 mm pilot holes (no inserts). Its corners are enlarged to 15 × 16 mm pads so the screw counterbores keep 3.75–4.75 mm of material all round. The top and bottom bars are widened to 13.7 mm and 15 mm, leaving 2.7–6 mm of material around the display screw counterbores. The top bar stops 0.5 mm short of the shelf insert bosses; the bottom bar has a 2 mm underside pocket over the bottom wall-box screw so its head clears. The glass sits flush against the inside of the bezel's front face, so the display cannot move forward or back when the touchscreen is pressed. A 0.7 mm locating frame around the glass edge centres it. |
| Pi 5 | Screwed to the display's own Pi standoffs as Raspberry Pi intends. It sits in the wall box through the back plate's 108 × 146 mm cutout. |
| Speaker (≤ 40 × 28 × 12 mm) | Sits in its frame behind the grille. The speaker retainer plate presses on its back and is fixed with 2 × M3 self-tapping screws into 2.5 mm pilot holes in two 7 × 7 mm posts on the bezel, like the display carrier. Its 16 × 16 mm screw tabs keep 4.75 mm of material around the screw counterbores. Put foam between the plate and a shallower speaker to take up the gap. |
| Mic board (round INMP441 module, Ø14 mm, 2 × 3 header pins) | Sits in a round cup (14.6 mm inside where the board sits, widening to 16.6 mm behind it for the retainer) behind the mic port, sound hole facing the port, with the pin rows running left to right. The header strips and long pins point back (mic-chip side); only the 2.6 mm solder stubs face the front, so the board rests on a 2.9 mm sound post (4.2 mm wide, between the two pin rows) with a 2 mm sound hole through it. The round mic retainer snaps in behind the board past two small bumps and presses on its edge; its opening clears the mic chip, small parts, header strips and long pins. Solder the wires to the long pins (no room behind for push-on jumper plugs). Checked against the module's STEP model with the header flipped to the back: it touches only the sound post and the retainer, and the long pins clear the back plate by 2.5 mm. |
| Amp (Adafruit-style MAX98357A, 17.5 × 18.5 mm) | Screwed to two Ø5 mm posts on the bezel, to the right of the speaker when viewed from the front (the mic is on the left), with 2 × M2 × 5 mm self-tapping screws into 1.6 mm pilot holes. The posts are 12.7 mm apart side by side, 11 mm below the bottom of the display glass. The board's underside faces the front, 3.8 mm off the bezel so the soldered pin ends clear it. Its screw-terminal edge (with the mounting holes) faces up toward the Pi; the header row is at the bottom. It is clear of the back plate's screws: 10 mm from the nearest bezel screw and 50 mm from the bottom wall-box screw head. The board's mounting holes are 2.5 mm with plating, so M2.5 screws don't pass; use M2. Checked against the board's STEP model with a standard header (plastic and long pins on the component side): the terminal block and long pins clear the back plate by about 0.7 mm, so solder wires to the pins close to the plastic and lead them sideways, not off the pin tips. |
| Buck converter (24 × 63 mm board) | Zip-tied to the electronics shelf, which hangs into the top of the wall box. Lay the board flat on the shelf plate, long side across, centred, and run up to three zip ties across its 24 mm width through the slot pairs at the middle and 22 mm either side of it (slots 5.5 × 2.2 mm, above and below the board, for ties up to 4.8 mm wide). It is the only part on the shelf. The shelf fixes to the back plate with two M3 × 6 screws into M3 heat-set inserts in small bosses. |
| Bezel | Slides over the back plate and is fixed with four M3 screws, two through its bottom edge and two through its top edge, into M3 heat-set inserts in matching bosses on the back plate. The top screws stop the faceplate being pulled forward from the top. |

## Hardware per room

| Item | Qty |
| --- | --- |
| M3 heat-set inserts (M3 × 5–6 mm long) | 6 (2 top and 2 bottom back plate bosses, 2 shelf bosses) |
| M2.5 × 5 mm screws, display tabs to carrier (pan or button head) | 4 |
| M3 × 8 mm self-tapping (thread-forming for plastic) pan or button-head screws: carrier to bezel posts (4), speaker retainer (2) | 6 |
| M3 × 8 mm screws, bezel top and bottom edges | 4 |
| M3 × 6 mm screws, shelf | 2 |
| M2 × 5 mm self-tapping (thread-forming for plastic) pan-head screws, amp to bezel posts | 2 |

Screw heads on the carrier sit in 2.5 mm counterbores so they clear the back plate.

## Assembly order

1. Press the M3 heat-set inserts into the four back plate bosses (two top, two bottom) and the two shelf bosses (iron at about 230–250 °C). The bezel's carrier posts take screws directly.
2. Screw the carrier to the display's four mounting tabs (M2.5 × 5).
3. Mount the Pi 5 on the display's standoffs, connect the ribbon, power and audio wiring.
4. Lay the display face-down into the bezel and screw the carrier to the four posts (M3 × 8 self-tapping). Drive them gently; stop when snug so the threads in the plastic aren't stripped.
5. Fit the speaker and screw the speaker retainer to its two posts (M3 × 8 self-tapping, snug only). Screw the amp to its two posts (M2 × 5 self-tapping, snug only). Fit the mic board (pins already soldered and wired) onto the sound post and snap the round mic retainer in behind it. If the retainer is loose, a dab of hot glue holds it.
6. Screw the electronics shelf to the back plate, then zip-tie the buck converter to it (two or three ties across its width).
7. Screw the back plate to the wall box (holes 167 mm apart), feeding cables through the cutout.
8. Slide the bezel over the back plate and fit the four M3 screws, two in the top edge and two in the bottom edge.

## Fits

- Wall box opening 120 W × 158 H × 80 D mm; old plate 151 × 202 mm, fully covered. Sticks out 20 mm from the wall.
- The display's outer edge beyond the back pan is only the 0.7 mm cover glass; the bezel does not clamp it there.
- Display window 89 × 157 mm, centred on the glass like the 86.94 × 154.56 mm visible area (17.38 mm border at each end), leaving about 1.2 mm of margin all round. Checked: no part of the visible screen is hidden.
- Display mounting tabs: 70.71 × 140 mm, symmetric about the glass centre, so the display can be fitted either way up. Pick the way that shows the picture upright (or rotate the picture in software); the Pi stays inside the back plate cutout both ways.
- Wall-box screw holes are counterbored so the screw heads clear the carrier.

## Check on the first print

- The carrier screws pull the display snugly against the bezel without rocking.
- Your speaker and mic board fit their frames, and the mic retainer snaps in without cracking.
- If anything is too tight or too loose, report the measurement and the design can be adjusted.

## Printing (Bambu Lab H2S)

- ASA with chamber heating (Bambu ASA profile) for all parts; PETG also works for the hidden back plate, carrier, shelf and retainers.
- Two bezels fit per 340 × 320 mm plate.
- Let parts cool in the closed chamber before removing them to avoid warping.
- At least 4 walls on the retainers and carrier so the mic clip and screw holes are solid.
