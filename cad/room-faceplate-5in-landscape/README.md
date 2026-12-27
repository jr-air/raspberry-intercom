# Room faceplate, 5" landscape (Raspberry Pi Touch Display 2, 5", turned sideways)

A landscape version of the [5" room faceplate](../room-faceplate-5in/README.md): the
same 5" Touch Display 2, turned 90° so the picture is 1280 × 720. It fits the same
wall box (screws 167 mm apart, 108 × 146 mm opening) and uses the same Amazon
speaker (27 × 30 × 15 mm, ears 37 mm apart), round INMP441 mic mount and MAX98357A amp.

**Bezel 155 × 186 mm**, the shortest that still covers the wall-box screws (the
portrait 5" is 155 × 203, the 7" is 155 × 248). The glass sits 12 mm from the top,
as on the 7". The 82 mm strip below it has the speaker in the middle, with the amp
and mic side by side to its right. The speaker sits inside the wall-box opening and
above the bottom screw, so the back plate needs no speaker opening.

The Pi is screwed to the screen's own standoffs with its USB and Ethernet ports
facing the screen's bottom edge, as Raspberry Pi's instructions say. With the screen
turned, that edge points right, and the Pi ends up almost centred behind the screen,
inside the wall-box opening. The screen and Pi can go in either way round (turned
180°); that only changes the software rotation (see below).

Checked for collisions against Raspberry Pi's 5" display STEP model, the mic and amp
STEP models, the Amazon speaker, a Pi 5 and the wall-box screw heads. The only
contacts are the intended ones: glass in its frame, carrier on its posts and on the
screen's back-pan rim, mic board on its sound post, Pi on the screen's standoffs.
Clearances: Pi to back plate 5.7 mm, carrier to back plate 0.5 mm, amp to back plate 12.3 mm.

| File | What it is | Print |
| --- | --- | --- |
| `room5in-landscape-front-bezel.stl` | Front bezel, 155 × 186 × 20 mm: glass locating frame, carrier posts, speaker frame with grille and ear posts, round mic cup with sound post, amp posts | Face-down on textured PEI |
| `room5in-landscape-display-carrier.stl` | Frame, 132 × 111 × 4 mm, like the 7" carrier: it presses the screen into the bezel and screws to the four bezel posts. The Pi, its standoffs and the screen's bosses are inside its opening | Flat |
| `room5in-landscape-wall-back-plate.stl` | Back plate, 149.4 × 180.4 × 12 mm, screws to the wall box | Flat, wall side down |
| `room5in-landscape-mic-retainer.stl` | Round mic clip, Ø16.3 × 2 mm (same as the 7") | Flat |
| `room5in-landscape-electronics-shelf.stl` | Shelf for the buck converter with six zip-tie slots (same as the 7") | Flange flat on the bed |
| `room5in-landscape-faceplate-assembly.step` | All printed parts in place | — |
| `room5in-landscape-faceplate.f3d` | Editable Autodesk Fusion design (the screen, its Pi standoffs and the Pi are hidden reference bodies) | — |
| `build-5in-landscape-fusion.py` | The Fusion script that builds the design from scratch (all dimensions at the top) | — |

## How each part is held

| Part | Held by |
| --- | --- |
| 5" display and Pi | Screw the Pi to the screen's four standoffs first (screws come with the display), so screen and Pi go in as one unit. The glass sits in a locating frame on the back of the bezel (the bezel wall locates the left edge, the frame the other three). The display carrier presses the screen's flat back-pan rim against the bezel and is fixed with 4 × M3 × 8 self-tapping screws into the four bezel posts, heads in counterbores. Nothing sits between the screen and the Pi. |
| Front bezel | 4 × M3 screws into heat-set inserts in the back plate's bosses (top and bottom, 80 mm apart), as on the 7". |
| Amazon speaker | In its frame behind the grille, ears screwed to two posts (M2.5 self-tapping into 2.0 mm pilots), wires towards the middle. |
| Amp | Two Ø5 mm posts between the speaker and the mic, M2 × 5 self-tapping screws, terminal edge up. |
| Mic board | Same round cup, sound post and retainer as the 7" (header on the mic-chip side, wires soldered to the long pins). |
| Electronics shelf | 2 × M3 × 6 into heat-set inserts, as on the 7". |

## Software

- Install with `DISPLAY_SIZE` 5 (the installer asks "7 or 5").
- At the rotation question, answer **90**. If the picture is upside down (or you
  mounted the screen the other way round), run `intercom-room-setup --rotate` and
  choose **270**. The installer sets the matching touch rotation.
- The room dashboards were laid out for a 720 px wide portrait screen. On a
  1280 × 720 screen, sections views put the cards in two columns, so check that the
  view still looks right and doesn't need scrolling.
