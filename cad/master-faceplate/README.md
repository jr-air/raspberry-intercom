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
| `master-core-board-bracket.stl` | 1 | 80 x 16 x 59.5 | Plate face down (posts up) |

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
- **Mic board** (from Seeed's STEP: 110 x 11 x 1.5 mm): its mics are bottom-port, so
  they listen through holes in the board's **plain side** (the side without parts).
  That side goes **flat against the mic platform** behind the four front slots, with
  the parts and the ribbon socket facing the wall. Two **M3 x 5** self-tapping screws
  go through the board's own mounting holes into the platform (the pilots stop 1.4 mm
  short of the front). A 2 mm sound channel through the platform lines up with each
  mic. For the best pickup, put a **0.5-1 mm closed-cell foam gasket** between board
  and platform, with a 3 mm hole at each mic, so sound can only reach the mics
  through the slots and not from inside the case.
- **Core board** (70.5 x 52.2 mm): it stands upright on the **core board bracket**,
  an L bracket that screws to the back of the display carrier's top bar
  (2 x M3 x 6 self-tapping) and hangs about 55 mm into the wall box, above the Pi.
  The board's parts face up toward the top of the box and its USB-C port points
  down into the box, ready for a cable to the Pi. Four **M3 x 6** self-tapping screws
  hold it on 4 mm posts.
- **Mic ribbon:** the 20 cm ribbon runs from the mic board's socket, over the top
  edge of the carrier through the **notch** on its right side, and down to the core
  board. Don't fold it sharply; a gentle loop is fine.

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
3. Fit the mic board (gasket, then 2 screws), screw the core board to its bracket
   and the bracket to the carrier, and connect the ribbon. Then fit the speakers
   and their retainers in the end caps.
4. Bolt both end caps to the center bezel (3 bolts each side).
5. Connect the wiring in the wall box, then screw the plate to the box.

## Checks done

The model was checked against Raspberry Pi's 10.1" Touch Display 2 STEP file
(RP-010666-DD-1), rotated to landscape, Seeed's STEP files for the reSpeaker Flex
mic board and core board in their mounted positions, and stand-in blocks for the
speakers and the Pi stack:

- 0 clashes between any printed part and the display, and none between the
  printed parts.
- The glass is held flush against the back of the front skin, and the carrier
  touches the display's mounting bosses.
- The Pi stack hangs about 45 mm into the 100 mm deep box; the core board and its
  bracket sit above it and stay inside the box opening.
- The mic board's mounting holes line up with the platform's pilots, and each
  mic's sound hole is centered in its channel and front slot.

## Before you print

- **Wall-screw spacing** is set to the measured 379.4 mm (tubes at X = ±189.7).
  Each tube can still move about 3 mm in or out if needed.
- **Speakers:** designed for the PUI AS07104PO (71 x 41 x 26 mm). Another speaker
  needs a frame no bigger than 41 x 71 mm and no deeper than 26 mm.
