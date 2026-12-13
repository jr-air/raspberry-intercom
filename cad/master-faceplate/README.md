# Master faceplate

For the old M&S master's wall box (about 360 W x 185 H x 100 D mm, with the
mounting screws at mid-height, **379.4 mm** apart center to center, measured). It holds the 10.1"
Raspberry Pi Touch Display 2 in landscape, four 71 x 41 mm speakers (two per side) and a
reSpeaker Flex XVF3800 Linear-4 mic.

The finished plate is **400 x 225 mm** and stands 20 mm off the wall. It is
wider than the old plate (about 380 mm) because the wall screws sit only
8 mm outside the box opening. A 380 mm plate would leave the screw heads
on its edge.

Coordinates in the model: the origin is the center of the wall box, +Z points
out of the wall, and the wall surface is Z = 0.

## Parts (print in ASA, 3 walls, 25% infill)

| File | Qty | Size (mm) | Print orientation |
| --- | ---: | --- | --- |
| `master-center-bezel.stl` | 1 | 260 x 225 x 20 | Front face down |
| `master-end-cap-right.stl` | 1 | 70 x 225 x 24.4 | Front face down |
| `master-end-cap-left.stl` | 1 | 70 x 225 x 24.4 | Front face down |
| `master-display-carrier.stl` | 1 | 188 x 184 x 4 | Flat |
| `master-speaker-retainer.stl` | 2 | 16 x 174 x 3 | Flat |
| `master-mic-retainer.stl` | 1 | 142 x 10 x 10 | On its side (10 mm face down) |

The plate is split into three pieces because the H2S prints at most 340 mm.
The seams sit just outside the display glass on each side.

## How it holds together

- **Display:** the glass sits in a locating frame behind a 219 x 138 mm window
  (the screen area is 216.6 x 135.4 mm and is centered on the glass). The
  **display carrier** bears on the display's four M2.5 mounting bosses (M2.5 x 6,
  from the back). It is then screwed to **5 posts** in the center bezel with
  M3 x 8 self-tapping screws. The posts sit outside the glass, above and below it.
- **Why the display screw holes are slots:** the display's four mounting holes
  are 160 x 121.8 mm apart but sit **2.4 mm off-center** from the glass along the
  long edge. Turning the display 180 degrees moves them 4.75 mm. The carrier's
  M2.5 holes are 4.75 mm slots, so the display can go in either way up.
- **End caps:** each one bolts to the center bezel through the 4 mm joining ribs
  with **3 x M3 x 12 bolts + nuts**.
- **Wall:** the two wall-box screws go through the tubes in the end caps
  (4.3 mm hole, 9 mm counterbore from the front). The whole assembly hangs on these.
- **Speakers:** each end cap holds **two PUI AS07104PO speakers (71 x 41 x 26 mm)**,
  one above the other, each in its own 41.6 x 71.6 mm locating frame behind its
  own grille. One retainer bar per side runs across the backs of both speakers
  and screws to **three posts** (above, between and below the speakers) with
  M3 x 8 self-tapping screws. The bar sits 27 mm behind the front skin: put a
  1 mm foam pad on each speaker's magnet so the bar holds them firmly. The
  speakers reach about 8 mm into the wall box.
- **Speaker wiring:** wire each side's pair **in series** (top + to the amp +,
  top - to bottom +, bottom - to the amp -), giving 8 ohm per channel.
- **Mic:** the linear mic board (110 mm long, up to 20 mm wide, mics facing the
  front) sits in the pocket behind the four slots above the display. The mic
  retainer bridge presses it in place (2 x M3 x 8 self-tapping). Add a thin foam
  pad if the board rattles. The core board goes in the wall box on the 20 cm
  ribbon cable.

## Ventilation

The center bezel has **29 vent slots in its top wall and 29 in its bottom wall**
(each a 3 x 10 mm oval, 8 mm apart). The slots run front to back, so when the
bezel prints front-face-down their rounded ends are the only overhangs: a
1.5 mm radius arch that prints cleanly without supports or flat bridges. The bezel is open at the back into the wall box,
so cool air comes in through the bottom slots, rises past the back of the
display and the Pi, and leaves through the top slots. Keep the top slots clear
of anything mounted above the plate.

## Assembly order

1. Fit the Pi 5 (and the Amp4 Pro on top) to the display's standoffs, and connect
   the DSI ribbon and display power.
2. Put the display face-down into the center bezel and fit the display carrier.
   Fit the 4 x M2.5 into the display bosses first, then the 5 x M3 into the posts.
3. Fit the mic board and its retainer, then the speakers and their retainers in
   the end caps.
4. Bolt both end caps to the center bezel (3 bolts each side).
5. Connect the wiring in the wall box, then screw the plate to the box.

## Checks done

The model was checked against Raspberry Pi's 10.1" Touch Display 2 STEP file
(RP-010666-DD-1), rotated to landscape, plus stand-in blocks for the speakers,
mic board and Pi stack:

- 0 clashes between any printed part and the display, and none between the
  printed parts.
- The glass is held flush against the back of the front skin, and the carrier
  touches the display's mounting bosses.
- The Pi stack hangs about 45 mm into the 100 mm deep box.

## Before you print

- **Confirm the mic board width.** Seeed does not publish it. If it is wider
  than 20 mm, tell Claude and the pocket will be resized.
- **Wall-screw spacing** is set to the measured 379.4 mm (tubes at X = ±189.7).
  Each tube can still move about 3 mm in or out if needed.
- **Speakers:** designed for the PUI AS07104PO (71 x 41 x 26 mm). Another speaker
  needs a frame no bigger than 41 x 71 mm and no deeper than 26 mm.
