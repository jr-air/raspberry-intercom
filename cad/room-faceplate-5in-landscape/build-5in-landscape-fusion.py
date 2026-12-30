import adsk.core, adsk.fusion, math

# ---------------------------------------------------------------------------
# 5" room bezel, LANDSCAPE (Raspberry Pi Touch Display 2, 5", turned 90 degrees)
# with a PUI AS09008PO-11-R speaker (90 x 50 x 38.5 mm, 8 ohm 5 W) screwed to the
# bezel through its own slots, a USB mini mic dongle, and a HiFiBerry Amp4 Pro on
# the Pi, which runs off 22 V and also powers the Pi.
# The 5" version of the 7" landscape design (cad/room-faceplate-7in-landscape).
# Model: origin = wall-opening centre (midway between the wall screws), +Z out of
# the wall, back plate on the wall at Z 0. The wall opening is an open metal mount,
# 123 x 158 mm, about 90 mm deep to the far side's drywall.
# Screen turned sideways; see M() below for how its back-pan features are placed,
# Z = zs + 13.08 (glass front at Z 18). The Pi is on the screen's standoffs with its
# USB/Ethernet ports facing the screen's native bottom (Raspberry Pi's instructions),
# i.e. pointing right (+X) here, and sits in the top of the wall opening; the speaker
# and its back box sit in the bottom of the opening, under the screen, with the mic
# dongle beside them on the right.
# ---------------------------------------------------------------------------
BACK_BOX = False                              # standard: no back box, the speaker screws to four posts through its own slots (True adds a closed back box)
LCD_Y = 35.27                                 # screen centre (glass 12 mm from the top)
DZ = 13.08
GLASS = (-74.17, LCD_Y - 45.73, 69.23, LCD_Y + 45.73)       # x1 y1 x2 y2 (143.4 x 91.46)
WALL = 2.5
HW = 77.5                                     # bezel half width: left wall locates the glass
TOP = 93.0                                    # glass 12 mm from the top; covers the top wall screw
BOT = -93.0                                   # covers the bottom wall screw and its bosses
WIN = (-56.4, LCD_Y - 32.25, 56.4, LCD_Y + 32.25)           # same window as the 5" landscape
PAN_Z = -2.48 + DZ                            # the screen's flat back pan (carrier presses its rim)
CAR_T = 4.0
OPEN = (-61.5, -79.0, 61.5, 79.0)             # wall opening
CUT = (-56.0, -77.0, 56.0, 77.0)              # back plate cut-out (inside the opening)
# the cut-out widened on the USB cable side (-X, left seen from the front) out to the
# display carrier opening's edge, over the height of the carrier opening only
USB_NOTCH = (-61.0, 3.5, -56.0 + 0.01, 67.0)


# As built (checked on the first printed 5" faceplate), the screen's back-pan features,
# its Pi standoffs and the Pi sit the other way round from the STEP's native top: the
# Pi's USB/Ethernet end is on the LEFT seen from the front, the header at the top.
# M() places the back pan, tabs and Pi standoffs that way; the glass frame and window
# are unchanged (they fit as printed).
def M(xs, ys):
    """native screen STEP coordinates -> model X, Y (pan features, as built)"""
    return (ys, LCD_Y - xs)


PI_STANDOFFS = [M(x, y) for x in (-24.5, 24.5) for y in (-17.7, 40.3)]
PI_BOX = (-41.2, LCD_Y - 28.0, 43.8, LCD_Y + 28.0)          # Pi 5, USB/Ethernet end towards -X (left)
# the back pan's four raised mounting brackets (3 mm proud of the pan, M2.5 holes):
# two run along the screen's length at one end, two across it at the other
PAN_TABS = [(-28.3, -56.83, -22.7, -41.93), (22.7, -56.83, 28.3, -41.93),
            (-32.95, 51.52, -18.05, 57.12), (18.05, 51.52, 32.95, 57.12)]
PI_ZTOP = -10.98 + DZ                                       # standoff ends = Pi board (Z 2.1)
PI_ZBOT = -24.0                                             # Pi 5 + Amp4 Pro stack
POSTS = [(60.0, 86.9), (-60.0, 86.9), (60.0, -16.5), (-60.0, -16.5)]
SPK = (0.0, -45.0)                                          # AS09008PO centre
# From PUI's STEP model: the rolled front lip is 90.0 x 50.5 and 2 mm tall, the flange
# behind it is 1 mm (its edge bends back 0.2 mm more), so the frame is 3.0 mm from front to flange back; the cone surround
# comes to 0.09 mm behind the lip; overall depth 37.9 mm; magnet Ø37.4; solder tabs on
# one end reach 43.6 mm from the centre; the basket behind the flange is 82.5 x 42.5.
SPK_W, SPK_H, SPK_D = 90.02, 50.52, 37.92
SPK_FRONT = 16.5                                            # lip front: 1.5 mm from the bezel skin (2 mm foam gasket)
BOX_T = 2.0                                                 # back box wall
BOX_STEP = SPK_FRONT - 3.3                                  # box rim seat: the flange back face plus its 0.2 mm edge bend (Z 13.2)
BOX_RIM = (41.75, 21.75)                                    # rim opening half sizes (basket 41.25 x 21.25)
BOX_IN = (-49.3, -25.55, 45.3, 25.55)                       # cavity, relative to SPK: 4 mm extra at the solder-tab end (-X)
BOX_Z1 = SPK_FRONT - SPK_D - 3.0 - BOX_T                    # back box outer floor (Z -26.4)
BOX_TOP = 17.9                                              # back box walls stop 0.1 short of the bezel skin
# ears: two on the left (solder-tab) side, two along the bottom; the right side is
# taken by the mic dongle channel
BOX_EARS = [(-56.0, -31.0), (-56.0, -59.0), (-28.0, -77.05), (28.0, -77.05)]
EAR_Z = (11.9, 13.9)
SPK_SLOTS = [(dx, dy) for dx in (-37.5, 37.5) for dy in (-20.0, 20.0)]   # the frame's 4.5 mm mounting slots
SPK_FLANGE_FRONT = SPK_FRONT - 2.5                          # front face of the 0.5 mm flange, inside the lip (Z 14.0)
# mic dongle: runs up and down to the right of the speaker, dongle body at the bottom
# (closed) end over the mic port, extension cable out of the top (open) end
CH = (49.5, -88.0, 69.0, -34.0)                             # dongle channel inside (x1 y1 x2 y2), open at y2
MIC = ((CH[0] + CH[2]) / 2, -82.0)                          # mic port, over the dongle body
CLIP_Y = -75.5                                              # just above the dongle body, clear of the back plate bosses
CLIP_POSTS = [(CH[0] - 2.75, CLIP_Y), (CH[2] + 2.75, CLIP_Y)]   # just outside the channel walls


def grille_pts():
    pts = []
    a, b, p = 38.5, 18.0, 3.6
    j = 0
    y = -b
    while y <= b + 1e-6:
        x0 = -a + (p / 2 if j % 2 else 0)
        x = x0
        while x <= a + 1e-6:
            if (x / a) ** 2 + (y / b) ** 2 <= 1.0:
                pts.append((round(x, 2), round(y, 2)))
            x += p
        y += p * 0.866
        j += 1
    return pts
app = adsk.core.Application.get()
P = adsk.core.Point3D.create
V = adsk.core.ValueInput.createByReal
OP_NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
OP_JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
OP_CUT = adsk.fusion.FeatureOperations.CutFeatureOperation


def run(_context: str):
    d = adsk.fusion.Design.cast(app.activeProduct)
    bez0 = [b for b in d.rootComponent.bRepBodies if b.name == 'Front Bezel'] if d else []
    if d and app.activeDocument.name.startswith('Untitled') and not app.activeDocument.isSaved and bez0 \
            and abs(bez0[0].boundingBox.minPoint.y * 10 - BOT) < 1e-3 and abs(bez0[0].boundingBox.maxPoint.y * 10 - TOP) < 1e-3:
        tl0 = d.timeline                      # rebuild our own unsaved landscape document in place
        for i in range(tl0.count - 1, -1, -1):
            tl0.item(i).entity.deleteMe()
    else:
        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        d = adsk.fusion.Design.cast(app.activeProduct)
    d.designType = adsk.fusion.DesignTypes.ParametricDesignType
    r = d.rootComponent
    planes = {}

    def zplane(z):
        k = ('z', round(z, 3))
        if k not in planes:
            if abs(z) < 1e-9:
                planes[k] = r.xYConstructionPlane
            else:
                pi = r.constructionPlanes.createInput()
                pi.setByOffset(r.xYConstructionPlane, V(z / 10))
                p = r.constructionPlanes.add(pi)
                p.name = 'z=%g' % z
                planes[k] = p
        return planes[k]

    def yplane(y):
        k = ('y', round(y, 3))
        if k not in planes:
            pi = r.constructionPlanes.createInput()
            pi.setByOffset(r.xZConstructionPlane, V(y / 10))
            p = r.constructionPlanes.add(pi)
            if abs(p.geometry.origin.y * 10 - y) > 0.01:
                p.deleteMe()
                pi = r.constructionPlanes.createInput()
                pi.setByOffset(r.xZConstructionPlane, V(-y / 10))
                p = r.constructionPlanes.add(pi)
            p.name = 'y=%g' % y
            planes[k] = p
        return planes[k]

    def sketch(plane, name):
        s = r.sketches.add(plane)
        s.name = name
        return s

    def sp(s, x, y, z=None):
        # model point -> sketch point; for Y planes pass (x, z) as x, y with z=None and use world
        q = s.modelToSketchSpace(P(x / 10, y / 10, 0 if z is None else z / 10))
        return P(q.x, q.y, 0)

    def rect(s, x1, y1, x2, y2, z=None):
        s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, x1, y1, z), sp(s, x2, y2, z))

    def circle(s, x, y, dia, z=None):
        s.sketchCurves.sketchCircles.addByCenterRadius(sp(s, x, y, z), dia / 20)

    def poly(s, pts):
        L = s.sketchCurves.sketchLines
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            L.addByTwoPoints(sp(s, *a), sp(s, *b))

    def profs(s, pred=lambda p: True):
        c = adsk.core.ObjectCollection.create()
        for p in s.profiles:
            if pred(p):
                c.add(p)
        assert c.count > 0, 'no profile in ' + s.name
        return c

    def ext(prof, dist, op, name, body=None):
        ei = r.features.extrudeFeatures.createInput(prof, op)
        ei.setDistanceExtent(False, V(dist / 10))
        if body is not None:
            ei.participantBodies = [body]
        f = r.features.extrudeFeatures.add(ei)
        f.name = name
        return f

    def ydir(plane, want):
        # sign so that a positive distance goes towards +Y (want=1) or -Y (want=-1)
        return want if plane.geometry.normal.y > 0 else -want

    def ring_profile(s):
        return profs(s, lambda p: p.profileLoops.count > 1)

    # ===================== FRONT BEZEL =====================================
    s = sketch(zplane(0), 'Bezel outline')
    rect(s, -HW, BOT, HW, TOP)
    bez = ext(profs(s), 20, OP_NEW, 'Bezel body').bodies.item(0)
    bez.name = 'Front Bezel'
    s = sketch(zplane(0), 'Bezel cavity')
    rect(s, -HW + WALL, BOT + WALL, HW - WALL, TOP - WALL)
    ext(profs(s), 18, OP_CUT, 'Bezel cavity', bez)
    s = sketch(zplane(20), 'Display window (5in active area, landscape)')
    rect(s, *WIN)
    ext(profs(s), -2.5, OP_CUT, 'Display window', bez)
    # the bezel's left wall locates the glass's left edge (0.8 mm clear); a 2 mm
    # frame wall does the other three sides
    s = sketch(zplane(18), 'Display glass locating frame')
    rect(s, -HW + WALL, GLASS[1] - 2.3, GLASS[2] + 2.3, GLASS[3] + 2.3)
    rect(s, -HW + WALL + 0.01, GLASS[1] - 0.3, GLASS[2] + 0.3, GLASS[3] + 0.3)
    ext(ring_profile(s), -5, OP_JOIN, 'Display glass locating frame', bez)
    s = sketch(zplane(18), 'Carrier posts')
    for x, y in POSTS:
        rect(s, x - 3.5, y - 3.5, x + 3.5, y + 3.5)
    ext(profs(s), -(18 - PAN_Z), OP_JOIN, 'Carrier posts', bez)
    s = sketch(zplane(PAN_Z), 'Carrier post pilot holes (M3 self-tapping)')
    for x, y in POSTS:
        circle(s, x, y, 2.5)
    ext(profs(s), 7, OP_CUT, 'Carrier post pilot holes', bez)
    pl = yplane(BOT)
    s = sketch(pl, 'Bezel bottom retaining screw holes M3')
    for x in (-40.0, 40.0):
        circle(s, x, BOT, 3.4, z=8.0)
    ext(profs(s), 8 * ydir(pl, 1), OP_CUT, 'Bezel bottom screw holes', bez)
    pl = yplane(TOP)
    s = sketch(pl, 'Bezel top retaining screw holes M3')
    for x in (-40.0, 40.0):
        circle(s, x, TOP, 3.4, z=8.0)
    ext(profs(s), 8 * ydir(pl, -1), OP_CUT, 'Bezel top screw holes', bez)
    # speaker grille over the cone, and posts for the back box's four ears
    sx, sy = SPK
    s = sketch(zplane(17.5), 'Speaker grille (AS09008PO)')
    for dx, dy in grille_pts():
        circle(s, sx + dx, sy + dy, 2.4)
    ext(profs(s), 3.5, OP_CUT, 'Speaker grille', bez)
    if BACK_BOX:
        s = sketch(zplane(18), 'Back box posts')
        for x, y in BOX_EARS:
            circle(s, x, y, 7.0)
        ext(profs(s), -(18 - EAR_Z[1]), OP_JOIN, 'Back box posts', bez)
        s = sketch(zplane(EAR_Z[1]), 'Back box post pilots (M3 self-tapping)')
        for x, y in BOX_EARS:
            circle(s, x, y, 2.5)
        ext(profs(s), 3.6, OP_CUT, 'Back box post pilots', bez)
    else:
        # no back box: four short posts in the frame's corners, between the cone and the
        # lip, take M3 screws through the speaker's own slots; they set the same 1.5 mm
        # gasket gap
        s = sketch(zplane(18), 'Speaker slot posts')
        for dx, dy in SPK_SLOTS:
            circle(s, sx + dx, sy + dy, 6.5)       # covers the 5.9 x 4.5 slot, clear of the lip gasket
        ext(profs(s), -(18 - SPK_FLANGE_FRONT), OP_JOIN, 'Speaker slot posts', bez)
        s = sketch(zplane(SPK_FLANGE_FRONT), 'Speaker slot post pilots (M3 self-tapping)')
        for dx, dy in SPK_SLOTS:
            circle(s, sx + dx, sy + dy, 2.5)
        ext(profs(s), 18 - SPK_FLANGE_FRONT + 1.0, OP_CUT, 'Speaker slot post pilots', bez)
    # USB mic dongle: port, a channel it lies in (face to the port, plug end and
    # extension cable towards the middle), and two posts for its clip
    mx, my = MIC
    s = sketch(zplane(17.5), 'Mic port')
    circle(s, mx, my, 1.5)
    for k in range(6):
        a = k * math.pi / 3
        circle(s, mx + 2.6 * math.cos(a), my + 2.6 * math.sin(a), 1.5)
    ext(profs(s), 3.5, OP_CUT, 'Mic port', bez)
    s = sketch(zplane(18), 'Mic dongle channel walls')
    rect(s, CH[0] - 1.5, CH[1] - 1.5, CH[0], CH[3])
    rect(s, CH[2], CH[1] - 1.5, CH[2] + 1.5, CH[3])
    rect(s, CH[0] - 0.01, CH[1] - 1.5, CH[2] + 0.01, CH[1])
    ext(profs(s), -7.0, OP_JOIN, 'Mic dongle channel walls', bez)
    s = sketch(zplane(18), 'Mic clip posts')
    for x, y in CLIP_POSTS:
        circle(s, x, y, 5.0)
    ext(profs(s), -7.0, OP_JOIN, 'Mic clip posts', bez)
    s = sketch(zplane(11), 'Mic clip post pilots (M2 self-tapping)')
    for x, y in CLIP_POSTS:
        circle(s, x, y, 1.6)
    ext(profs(s), 5.5, OP_CUT, 'Mic clip post pilots', bez)
    # front edge chamfer
    edges = adsk.core.ObjectCollection.create()
    for e in bez.edges:
        bb = e.boundingBox
        if abs(bb.minPoint.z - 2.0) < 1e-4 and abs(bb.maxPoint.z - 2.0) < 1e-4:
            xs = (bb.minPoint.x * 10, bb.maxPoint.x * 10)
            ys = (bb.minPoint.y * 10, bb.maxPoint.y * 10)
            on_outer = (abs(abs(xs[0]) - HW) < 1e-3 and abs(abs(xs[1]) - HW) < 1e-3) or \
                       (abs(ys[0] - ys[1]) < 1e-3 and abs(ys[0] - TOP) < 1e-3) or \
                       (abs(ys[0] - ys[1]) < 1e-3 and abs(ys[0] - BOT) < 1e-3)
            if on_outer:
                edges.add(e)
    assert edges.count == 4, edges.count
    ci = r.features.chamferFeatures.createInput2()
    ci.chamferEdgeSets.addEqualDistanceChamferEdgeSet(edges, V(0.12), True)
    r.features.chamferFeatures.add(ci).name = 'Front edge chamfer'

    # ===================== WALL BACK PLATE =================================
    BP = (-HW + 2.8, BOT + 2.8, HW - 2.8, TOP - 2.8)
    s = sketch(zplane(0), 'Back plate outline')
    rect(s, *BP)
    bp = ext(profs(s), 4, OP_NEW, 'Back plate').bodies.item(0)
    bp.name = 'Wall Back Plate'
    s = sketch(zplane(0), 'Pi, speaker and cable cut-out')
    rect(s, *CUT)
    ext(profs(s), 4, OP_CUT, 'Pi, speaker and cable cut-out', bp)
    s = sketch(zplane(0), 'USB cable notch (to the carrier opening edge)')
    rect(s, *USB_NOTCH)
    ext(profs(s), 4, OP_CUT, 'USB cable notch', bp)
    s = sketch(zplane(0), 'Wall screw holes 167mm')
    for y in (83.5, -83.5):
        circle(s, 0, y, 4.5)
    ext(profs(s), 4, OP_CUT, 'Wall screw holes', bp)
    s = sketch(zplane(4), 'Screw head counterbores')
    for y in (83.5, -83.5):
        circle(s, 0, y, 9.0)
    ext(profs(s), -2, OP_CUT, 'Screw head counterbores', bp)
    s = sketch(zplane(4), 'Bezel retaining bosses')
    for x in (-40.0, 40.0):
        rect(s, x - 5, BP[1], x + 5, BP[1] + 10)
        rect(s, x - 5, BP[3] - 10, x + 5, BP[3])
    ext(profs(s), 8, OP_JOIN, 'Bezel retaining bosses', bp)
    pl = yplane(BP[1])
    s = sketch(pl, 'Bottom insert holes M3')
    for x in (-40.0, 40.0):
        circle(s, x, BP[1], 4.0, z=8.0)
    ext(profs(s), 16 * ydir(pl, 1), OP_CUT, 'Bottom insert holes', bp)
    pl = yplane(BP[3])
    s = sketch(pl, 'Top insert holes M3')
    for x in (-40.0, 40.0):
        circle(s, x, BP[3], 4.0, z=8.0)
    ext(profs(s), 16 * ydir(pl, -1), OP_CUT, 'Top insert holes', bp)

    # ===================== DISPLAY CARRIER =================================
    # A frame like the other carriers: it presses the screen's flat back-pan rim into
    # the bezel and screws to four bezel posts above and below the screen. The Pi,
    # its standoffs, the pan's raised centre and bosses sit in the opening. Its bottom
    # bar stays above the speaker's back box.
    cz = PAN_Z - CAR_T
    s = sketch(zplane(cz), 'Carrier frame')
    poly(s, [(-66.0, -21.0), (-54.0, -21.0), (-54.0, -16.9), (54.0, -16.9), (54.0, -21.0), (66.0, -21.0),
             (66.0, 90.3), (55.0, 90.3), (55.0, 74.0), (-55.0, 74.0), (-55.0, 90.3), (-66.0, 90.3)])
    # symmetric opening: it clears the pan's mounting brackets at both ends (the
    # cross-wise pair reaches past the opening's top and bottom edges, hence the
    # notches), so the screen fits either way round
    poly(s, [(-61.0, 3.5), (-58.0, 3.5), (-58.0, 1.2), (-50.5, 1.2), (-50.5, 3.5),
             (50.5, 3.5), (50.5, 1.2), (58.0, 1.2), (58.0, 3.5), (61.0, 3.5),
             (61.0, 67.0), (58.0, 67.0), (58.0, 69.3), (50.5, 69.3), (50.5, 67.0),
             (-50.5, 67.0), (-50.5, 69.3), (-58.0, 69.3), (-58.0, 67.0), (-61.0, 67.0)])
    car = ext(ring_profile(s), CAR_T, OP_NEW, 'Carrier frame').bodies.item(0)
    car.name = 'Display Carrier'
    s = sketch(zplane(cz), 'Carrier screw holes (M3, to bezel posts)')
    for x, y in POSTS:
        circle(s, x, y, 3.4)
    ext(profs(s), CAR_T, OP_CUT, 'Carrier screw holes', car)
    s = sketch(zplane(cz), 'Carrier counterbores')
    for x, y in POSTS:
        circle(s, x, y, 6.6)
    ext(profs(s), 2.5, OP_CUT, 'Carrier counterbores', car)

    # ===================== SPEAKER BACK BOX ================================
    if BACK_BOX:
        # Closed box behind the speaker so its back wave stays out of the wall cavity.
        # The speaker's frame (front lip + flange) sits in the box's top pocket; the box,
        # screwed to four bezel posts, presses the flange's back face and squeezes a 2 mm
        # foam gasket on the front lip against the inside of the bezel face (to 1.5 mm),
        # sealing the front to the grille and leaving the cone surround about 1.4 mm clear.
        ix1, iy1, ix2, iy2 = sx + BOX_IN[0], sy + BOX_IN[1], sx + BOX_IN[2], sy + BOX_IN[3]
        ox1, oy1, ox2, oy2 = ix1 - BOX_T, iy1 - BOX_T, ix2 + BOX_T, iy2 + BOX_T
        lip = (SPK_W / 2 + 0.3, SPK_H / 2 + 0.3)
        s = sketch(zplane(BOX_Z1), 'Back box outline')
        rect(s, ox1, oy1, ox2, oy2)
        bx = ext(profs(s), BOX_TOP - BOX_Z1, OP_NEW, 'Back box').bodies.item(0)
        bx.name = 'Speaker Back Box'
        s = sketch(zplane(BOX_TOP), 'Back box frame pocket (lip + flange)')
        rect(s, sx - lip[0], sy - lip[1], sx + lip[0], sy + lip[1])
        ext(profs(s), -(BOX_TOP - BOX_STEP), OP_CUT, 'Back box frame pocket', bx)
        s = sketch(zplane(BOX_STEP), 'Back box rim opening')
        rect(s, sx - BOX_RIM[0], sy - BOX_RIM[1], sx + BOX_RIM[0], sy + BOX_RIM[1])
        ext(profs(s), -(BOX_STEP - (BOX_Z1 + BOX_T)), OP_CUT, 'Back box rim opening', bx)
        s = sketch(zplane(BOX_STEP - BOX_T), 'Back box cavity')
        rect(s, ix1, iy1, ix2, iy2)
        ext(profs(s), -(BOX_STEP - BOX_T - (BOX_Z1 + BOX_T)), OP_CUT, 'Back box cavity', bx)
        s = sketch(zplane(EAR_Z[0]), 'Back box ears')
        for x, y in BOX_EARS:
            if abs(x - sx) > 50:           # side ears
                x0 = (ox2 - 0.3) if x > 0 else (ox1 + 0.3)
                x1 = x + (4 if x > 0 else -4)
                rect(s, min(x0, x1), y - 4, max(x0, x1), y + 4)
            else:                          # bottom ears
                rect(s, x - 4, y - 4, x + 4, oy1 + 0.3)
        ext(profs(s), EAR_Z[1] - EAR_Z[0], OP_JOIN, 'Back box ears', bx)
        s = sketch(zplane(EAR_Z[0]), 'Back box ear holes M3')
        for x, y in BOX_EARS:
            circle(s, x, y, 3.4)
        ext(profs(s), EAR_Z[1] - EAR_Z[0], OP_CUT, 'Back box ear holes', bx)
        s = sketch(zplane(BOX_Z1), 'Back box wire hole (by the solder tabs)')
        circle(s, sx - 45.0, sy, 4.0)
        ext(profs(s), BOX_T, OP_CUT, 'Back box wire hole', bx)

    # ===================== MIC DONGLE CLIP =================================
    s = sketch(zplane(9.0), 'Mic dongle clip')
    rect(s, CLIP_POSTS[0][0] - 3.5, CLIP_Y - 3.5, min(CLIP_POSTS[1][0] + 3.5, HW - WALL - 0.3), CLIP_Y + 2.75)   # top edge clear of the back box corner
    clip = ext(profs(s), 2.0, OP_NEW, 'Mic dongle clip').bodies.item(0)
    clip.name = 'Mic Dongle Clip'
    s = sketch(zplane(9.0), 'Mic dongle clip holes M2')
    for x, y in CLIP_POSTS:
        circle(s, x, y, 2.4)
    ext(profs(s), 2.0, OP_CUT, 'Mic dongle clip holes', clip)

    # ===================== REFERENCE (hidden) ==============================
    def ref(name, x1, y1, z1, x2, y2, z2):
        s = sketch(zplane(z1), 'REF ' + name)
        rect(s, x1, y1, x2, y2)
        b = ext(profs(s), z2 - z1, OP_NEW, 'REF ' + name).bodies.item(0)
        b.name = 'REFERENCE ' + name
        b.isLightBulbOn = False
        return b
    ref('5in glass', GLASS[0], GLASS[1], 18.0 - 0.7, GLASS[2], GLASS[3], 18.0)
    x1, y1 = M(35.98, -62.87)
    x2, y2 = M(-35.98, 60.87)
    ref('5in back pan', min(x1, x2), min(y1, y2), PAN_Z, max(x1, x2), max(y1, y2), 17.3)
    for i, (ax, ay, bx_, by_) in enumerate(PAN_TABS):
        x1, y1 = M(ax, ay)
        x2, y2 = M(bx_, by_)
        ref('5in pan bracket %d' % (i + 1), min(x1, x2), min(y1, y2), -5.48 + DZ, max(x1, x2), max(y1, y2), PAN_Z)
    for i, (x, y) in enumerate(PI_STANDOFFS):
        ref('5in Pi standoff %d' % (i + 1), x - 2.5, y - 2.5, PI_ZTOP, x + 2.5, y + 2.5, PAN_Z)
    ref('Pi 5 + Amp4 Pro', PI_BOX[0], PI_BOX[1], PI_ZBOT, PI_BOX[2], PI_BOX[3], PI_ZTOP)
    ref('AS09008PO speaker frame', sx - SPK_W / 2, sy - SPK_H / 2, BOX_STEP, sx + SPK_W / 2, sy + SPK_H / 2, SPK_FRONT)
    ref('AS09008PO speaker basket + magnet', sx - 41.25, sy - 21.25, SPK_FRONT - SPK_D, sx + 41.25, sy + 21.25, BOX_STEP)
    ref('AS09008PO solder tabs', sx - 43.7, sy - 11.0, SPK_FRONT - 3.01 - 18.2, sx - 39.5, sy + 11.0, SPK_FRONT - 3.01 - 15.7)
    ref('USB mic dongle', mx - 9.15, CH[1], 11.0, mx + 9.15, CH[1] + 12.0, 18.0)
    ref('USB extension end', mx - 7.5, CH[1] + 12.0, 10.0, mx + 7.5, CH[1] + 40.0, 18.0)

    tl = d.timeline
    bad = [(tl.item(i).name, tl.item(i).errorOrWarningMessage) for i in range(tl.count)
           if tl.item(i).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
    print(app.activeDocument.name, 'timeline items', tl.count, 'unhealthy', bad)
    for b in r.bRepBodies:
        bb = b.boundingBox
        print(b.name, [round(v * 10, 2) for v in (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z, bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)],
              'vol', round(b.volume * 1000))
