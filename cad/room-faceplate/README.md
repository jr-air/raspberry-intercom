# Room faceplate (Raspberry Pi Touch Display 2, 7")

Five printed parts replace an M&S MC602 room station plate. They hold a 7" Touch Display 2 in portrait, with the Pi 5 and the small boards inside the wall box.

| File | What it is | Print |
| --- | --- | --- |
| `room-front-bezel.stl` | Front bezel, 155 × 248 × 20 mm, with display snap clips, speaker posts and mic pocket | Face-down on textured PEI |
| `room-wall-back-plate.stl` | Back plate, 149.4 × 242.4 × 12 mm. Screws to the wall box | Flat, wall side down |
| `room-speaker-retainer.stl` | Clip-in bar that holds the speaker, 66 × 10 × 11.6 mm | Bar flat, arms up |
| `room-mic-retainer.stl` | U-shaped clip that holds the mic board, 14.8 × 14.8 × 1.6 mm | Flat |
| `room-electronics-shelf.stl` | L-shaped shelf for the amp and buck converter, 100 × 9 × 40 mm | Flange flat on the bed |
| `room-faceplate-assembly.step` | All parts in place, plus reference blocks for the display and Pi (do not print those) | — |
| `room-faceplate.f3d` | Editable Autodesk Fusion design | — |

## How each part is held

| Part | Held by |
| --- | --- |
| 7" display | Four snap clips on the bezel's display frame catch the panel's back edge, holding it against the inside of the bezel's front face. A 5 mm frame stops it shifting sideways. Once installed, a pad on the back plate supports it from behind. Put 0.5–1 mm foam tape on the pad to stop rattles. To remove the display, pry the clips outward with a thin screwdriver. |
| Pi 5 | Screwed to the posts on the back of the display with the display's M2.5 screws. It sits in the wall box through the back plate's 108 × 146 mm cutout. |
| Speaker (≤ 40 × 28 × 12 mm) | Sits in its frame behind the grille. The speaker retainer bar presses on its back, and the bar's two hooks click into recesses in posts on the bezel. Put foam between the bar and a shallower speaker to take up the gap. |
| Mic board (INMP441, ≤ 14.8 mm square) | Sits in a pocket behind the mic port, sound hole facing the port. The U-shaped mic retainer snaps in behind it past two small bumps; the open side of the U lets the header pins and wires out. |
| Amp + buck converter | Mount on the electronics shelf, which hangs into the top of the wall box. The shelf has a 5 mm grid of 2.7 mm holes for M2.5 nylon standoffs, small screws or zip ties. Fix it to the back plate with two M3 × 6 screws into M3 heat-set inserts on the back plate's wall side. |
| Bezel | Slides over the back plate and is fixed with two M3 screws through its bottom edge into M3 heat-set inserts in the back plate bosses. |

## Assembly order

1. Press M3 heat-set inserts into the two bottom bosses and the two shelf holes on the back plate (iron at about 230–250 °C).
2. Screw the electronics shelf to the back plate, then mount the amp and buck converter on it.
3. Fit the speaker and click the speaker retainer in. Fit the mic board and snap the mic retainer in.
4. Mount the Pi 5 on the display, connect the ribbon, power and audio wiring, then press the display into the bezel until all four clips click.
5. Screw the back plate to the wall box (holes 167 mm apart), feeding the Pi and cables through the cutout.
6. Slide the bezel over the back plate and fit the two M3 screws in the bottom edge.

## Fits

- Wall box opening 120 W × 158 H × 80 D mm; old plate 151 × 202 mm, fully covered. Sticks out 20 mm from the wall.
- Display outline 120.24 × 189.32 × 8.55 mm behind an 89 × 157 mm window.
- Wall-box screw holes are counterbored so the screw heads clear the display.

## Check on the first print

- The window assumes the display's active area is centred on the panel.
- The display's rear posts and connectors must fall inside the back plate cutout.
- Your speaker and mic board must fit their frames, and the clips should snap without cracking. If a clip is too stiff or too loose, tell Claude the measurement and it can be adjusted.

## Printing (Bambu Lab H2S)

- ASA with chamber heating (Bambu ASA profile) for all parts; PETG also works for the hidden back plate, shelf and retainers.
- Two bezels fit per 340 × 320 mm plate.
- Let parts cool in the closed chamber before removing them to avoid warping.
- Print the snap parts with at least 4 walls so the clips are solid.
