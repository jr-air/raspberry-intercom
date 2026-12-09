# Room faceplate (Raspberry Pi Touch Display 2, 7")

Two printed parts replace an M&S MC602 room station plate and hold a 7" Touch Display 2 in portrait with the Pi 5 inside the wall box.

| File | What it is |
| --- | --- |
| `room-front-bezel.stl` | Front bezel, 155 × 248 × 20 mm. Print face-down. |
| `room-wall-back-plate.stl` | Back plate, 149.4 × 242.4 × 12 mm. Screws to the wall box. Print flat. |
| `room-faceplate-assembly.step` | Both parts plus reference blocks for the display and Pi (do not print those). |
| `room-faceplate.f3d` | Editable Autodesk Fusion design. |

## Fits

- Wall box opening 120 W × 158 H × 80 D mm; box screw holes 167 mm apart (vertical). Old plate 151 × 202 mm, fully covered.
- Display: Touch Display 2 7" outline 120.24 × 189.32 × 8.55 mm, held in a locating frame behind an 89 × 157 mm window.
- Back plate: 108 × 146 mm cutout for the Pi and cables; counterbored wall-box screw holes so screw heads clear the display.
- Speaker: slim enclosed speaker up to 40 × 28 × 13 mm behind a 5-slot grille below the screen.
- Mic: INMP441 board in a 15 mm frame behind a 1.6 mm port at the bottom left.
- Assembly: screw the back plate to the wall box, place the display in the bezel, slide the bezel over the back plate and fix it with two M3 screws through the bottom edge into M3 heat-set inserts in the back plate bosses.
- Sticks out 20 mm from the wall.

## Check before printing all seven

- The window assumes the display's active area is centred on the panel.
- The display's rear mounting posts and connectors should fall inside the back plate cutout.
- The actual speaker and mic board must fit their frames.

## Printing (Bambu Lab H2S)

- Material: ASA with chamber heating (Bambu ASA profile). PETG also works for the hidden back plate.
- Two bezels fit per 340 × 320 mm plate.
- Bezel face-down on a textured PEI plate for an even matte front.
- Let parts cool in the closed chamber before removing to avoid warping.
- Heat-set inserts: iron at about 230–250 °C.
