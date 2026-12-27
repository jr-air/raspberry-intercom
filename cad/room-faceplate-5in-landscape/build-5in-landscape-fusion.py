import adsk.core, adsk.fusion, math

# ---------------------------------------------------------------------------
# 5" room bezel, LANDSCAPE (Raspberry Pi Touch Display 2, 5", turned 90 degrees)
# Model: origin = wall-box centre, +Z out of the wall, back plate on the wall at Z 0.
# Bezel 155 x 186 (top Y 93, bottom Y -93): as short as the wall-box screws allow.
# Screen turned so its native top points left (-X): model (x, y) = (-ys, xs + LCD_Y),
# Z = zs + 13.08. The Pi is on the screen's standoffs with its USB/Ethernet ports
# facing the screen's native bottom (Raspberry Pi's instructions), i.e. pointing
# right (+X) here; it is then nearly centred on the screen and fits the wall box.
# ---------------------------------------------------------------------------
TOP, BOT, HW = 93.0, -93.0, 77.5
WALL = 2.5
DZ = 13.08
GLASS_TOP = TOP - 12.0                       # glass 12 mm from the top, as the 7"
LCD_Y = GLASS_TOP - 45.73                    # screen centre (native X +-45.73 becomes Y)


def M(xs, ys):
    """native screen STEP coordinates -> model X, Y"""
    return (-ys, xs + LCD_Y)


GLASS = (-74.17, LCD_Y - 45.73, 69.23, LCD_Y + 45.73)      # x1 y1 x2 y2
WIN = (-56.4, LCD_Y - 32.25, 56.4, LCD_Y + 32.25)          # active area 110.4 x 62.1 + ~1.2
PAN_Z = -2.48 + DZ                                          # flat back-pan face (Z 10.6)
CAR_T = 4.0
PI_STANDOFFS = [M(x, y) for x in (-24.5, 24.5) for y in (-17.7, 40.3)]
PI_BOX = (-43.8, LCD_Y - 28.0, 41.2, LCD_Y + 28.0)          # Pi 5, USB end towards +X
PI_ZTOP = -10.98 + DZ
POSTS = [(60.0, 86.9), (-60.0, 86.9), (60.0, -16.5), (-60.0, -16.5)]
SPK = (0.0, -47.0)                                          # Amazon speaker, centred under the screen
AMP_HOLES = [(27.4, -39.98), (40.1, -39.98)]               # MAX98357A, terminal edge up, board X 25..42.5
MIC = (57.0, -47.0)                                         # round INMP441 mount, next to the amp
GRILLE = [(-10.2, 0), (-8.5, -2.95), (-8.5, 2.95), (-6.8, -5.9), (-6.8, 0), (-6.8, 5.9), (-5.1, -8.85), (-5.1, -2.95), (-5.1, 2.95), (-5.1, 8.85), (-3.4, -5.9), (-3.4, 0), (-3.4, 5.9), (-1.7, -8.85), (-1.7, -2.95), (-1.7, 2.95), (-1.7, 8.85), (0, -5.9), (0, 0), (0, 5.9), (1.7, -8.85), (1.7, -2.95), (1.7, 2.95), (1.7, 8.85), (3.4, -5.9), (3.4, 0), (3.4, 5.9), (5.1, -8.85), (5.1, -2.95), (5.1, 2.95), (5.1, 8.85), (6.8, -5.9), (6.8, 0), (6.8, 5.9), (8.5, -2.95), (8.5, 2.95), (10.2, 0)]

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
            and abs(bez0[0].boundingBox.minPoint.y * 10 + 93.0) < 1e-3 and abs(bez0[0].boundingBox.maxPoint.y * 10 - 93.0) < 1e-3:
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
    s = sketch(zplane(20), 'Mic port')
    circle(s, MIC[0], MIC[1], 1.6)
    ext(profs(s), -2.5, OP_CUT, 'Mic port', bez)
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
    # Amazon speaker: frame, wire notch, grille, ear posts
    sx, sy = SPK
    s = sketch(zplane(14), 'Amazon speaker frame')
    rect(s, sx - 15.7, sy - 17.2, sx + 15.7, sy + 17.2)
    rect(s, sx - 14.2, sy - 15.7, sx + 14.2, sy + 15.7)
    ext(ring_profile(s), 4, OP_JOIN, 'Amazon speaker frame', bez)
    s = sketch(zplane(14), 'Amazon speaker wire notch (towards the amp)')
    rect(s, sx + 13.7, sy - 4.0, sx + 16.2, sy + 4.0)
    ext(profs(s), 4, OP_CUT, 'Amazon speaker wire notch', bez)
    s = sketch(zplane(17.5), 'Amazon speaker grille')
    for dx, dy in GRILLE:
        circle(s, sx + dx, sy + dy, 2.4)
    ext(profs(s), 3.5, OP_CUT, 'Amazon speaker grille', bez)
    s = sketch(zplane(12), 'Speaker ear posts (37 mm)')
    for dx in (-18.5, 18.5):
        circle(s, sx + dx, sy, 6.0)
    ext(profs(s), 6, OP_JOIN, 'Speaker ear posts', bez)
    s = sketch(zplane(12), 'Speaker ear pilots M2.5')
    for dx in (-18.5, 18.5):
        circle(s, sx + dx, sy, 2.0)
    ext(profs(s), 5, OP_CUT, 'Speaker ear pilots', bez)
    # Round INMP441 mount
    mx, my = MIC
    s = sketch(zplane(18), 'Round mic cup')
    circle(s, mx, my, 19.8)
    circle(s, mx, my, 14.6)
    ext(ring_profile(s), -7, OP_JOIN, 'Round mic cup', bez)
    s = sketch(zplane(18), 'Round mic pedestal')
    rect(s, mx - 6.0, my - 2.1, mx + 6.0, my + 2.1)
    ext(profs(s), -2.9, OP_JOIN, 'Round mic pedestal', bez)
    s = sketch(zplane(15.1), 'Round mic sound channel')
    circle(s, mx, my, 2.0)
    ext(profs(s), 3.4, OP_CUT, 'Round mic sound channel', bez)
    s = sketch(zplane(14.1), 'Round mic retainer bore')
    circle(s, mx, my, 16.6)
    ext(profs(s), -3.2, OP_CUT, 'Round mic retainer bore', bez)
    s = sketch(zplane(12.05), 'Round mic detent bumps')
    rect(s, mx - 8.6, my - 2.0, mx - 7.95, my + 2.0)
    rect(s, mx + 7.95, my - 2.0, mx + 8.6, my + 2.0)
    ext(profs(s), -0.55, OP_JOIN, 'Round mic detent bumps', bez)
    # Amp (MAX98357A) posts
    s = sketch(zplane(18), 'Amp posts')
    for x, y in AMP_HOLES:
        circle(s, x, y, 5.0)
    ext(profs(s), -3.8, OP_JOIN, 'Amp posts', bez)
    s = sketch(zplane(14.2), 'Amp post pilot holes (M2 self-tapping)')
    for x, y in AMP_HOLES:
        circle(s, x, y, 1.6)
    ext(profs(s), 4.4, OP_CUT, 'Amp post pilot holes', bez)
    # front edge chamfer
    edges = adsk.core.ObjectCollection.create()   # front outer edges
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
    BP = (-HW + 2.8, BOT + 2.8, HW - 2.8, TOP - 2.8)        # -74.7 -105.2 74.7 92.2
    s = sketch(zplane(0), 'Back plate outline')
    rect(s, *BP)
    bp = ext(profs(s), 4, OP_NEW, 'Back plate').bodies.item(0)
    bp.name = 'Wall Back Plate'
    s = sketch(zplane(0), 'Pi and cable cutout')
    rect(s, -54.0, -77.0, 54.0, 69.0)
    ext(profs(s), 4, OP_CUT, 'Pi and cable cutout', bp)
    s = sketch(zplane(0), 'Wall box screw holes 167mm')
    for y in (83.5, -83.5):
        circle(s, 0, y, 4.5)
    ext(profs(s), 4, OP_CUT, 'Wall box screw holes', bp)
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
    s = sketch(zplane(4), 'Shelf insert bosses')
    for x in (-30.0, 30.0):
        circle(s, x, 74.0, 8.0)
    ext(profs(s), 4, OP_JOIN, 'Shelf insert bosses', bp)
    s = sketch(zplane(0), 'Shelf insert holes M3')
    for x in (-30.0, 30.0):
        circle(s, x, 74.0, 4.0)
    ext(profs(s), 6, OP_CUT, 'Shelf insert holes', bp)

    # ===================== ELECTRONICS SHELF ===============================
    s = sketch(zplane(0), 'Shelf flange')
    rect(s, -50, 69.5, 50, 78.5)
    sh = ext(profs(s), -2, OP_NEW, 'Shelf flange').bodies.item(0)
    sh.name = 'Electronics Shelf'
    s = sketch(zplane(-2), 'Shelf plate')
    rect(s, -50, 69.5, 50, 71.5)
    ext(profs(s), -38, OP_JOIN, 'Shelf plate', sh)
    s = sketch(zplane(0), 'Shelf flange screw holes')
    for x in (-30.0, 30.0):
        circle(s, x, 74.0, 3.4)
    ext(profs(s), -2.5, OP_CUT, 'Shelf flange screw holes', sh)
    pl = yplane(70.5)
    s = sketch(pl, 'Shelf zip-tie slots (24 mm board)')
    for x in (-22.0, 0.0, 22.0):
        for z in (-6.4, -35.6):
            s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, x - 2.75, 70.5, z - 1.1), sp(s, x + 2.75, 70.5, z + 1.1))
    ei = r.features.extrudeFeatures.createInput(profs(s), OP_CUT)
    ei.setSymmetricExtent(V(0.6), True)
    ei.participantBodies = [sh]
    r.features.extrudeFeatures.add(ei).name = 'Shelf zip-tie slots'

    # ===================== DISPLAY CARRIER =================================
    # A closed frame round the Pi, like the 7" carrier: it presses the screen's flat
    # back-pan rim (top and bottom long edges and the right end) into the bezel and
    # screws to four bezel posts above and below the screen. The Pi, its standoffs and
    # the screen's bosses sit in the opening; nothing is between screen and Pi.
    # Notches clear the back plate's shelf bosses and two small bumps on the pan.
    cz = PAN_Z - CAR_T
    s = sketch(zplane(cz), 'Carrier frame')
    poly(s, [(-66.0, -21.0), (66.0, -21.0), (66.0, 90.3), (55.0, 90.3), (55.0, 74.0), (34.5, 74.0),
             (34.5, 69.5), (25.5, 69.5), (25.5, 74.0), (-25.5, 74.0), (-25.5, 69.5), (-34.5, 69.5),
             (-34.5, 74.0), (-55.0, 74.0), (-55.0, 90.3), (-66.0, 90.3)])
    poly(s, [(-61.0, 3.5), (-58.0, 3.5), (-58.0, 1.2), (-50.5, 1.2), (-50.5, 3.5), (58.2, 3.5), (58.2, 67.0),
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

    # ===================== MIC RETAINER ====================================
    s = sketch(zplane(14.1), 'Round mic retainer')
    circle(s, mx, my, 16.3)
    poly(s, [(mx + a, my + b) for a, b in [(4.0, 5.4), (-4.0, 5.4), (-4.0, 2.2), (-4.6, 2.2), (-4.6, -2.2), (-4.0, -2.2),
                                            (-4.0, -5.4), (4.0, -5.4), (4.0, -2.2), (4.6, -2.2), (4.6, 2.2), (4.0, 2.2)]])
    ret = ext(ring_profile(s), -2.0, OP_NEW, 'Round mic retainer').bodies.item(0)
    ret.name = 'Mic Retainer'

    # ===================== REFERENCE (hidden) ==============================
    def ref(name, x1, y1, z1, x2, y2, z2):
        s = sketch(zplane(z1), 'REF ' + name)
        rect(s, x1, y1, x2, y2)
        b = ext(profs(s), z2 - z1, OP_NEW, 'REF ' + name).bodies.item(0)
        b.name = 'REFERENCE ' + name
        b.isLightBulbOn = False
        return b
    ref('5in glass', GLASS[0], GLASS[1], 17.3, GLASS[2], GLASS[3], 18.0)
    x1, y1 = M(36.48, -63.37)
    x2, y2 = M(-36.57, 61.46)
    ref('5in display body', min(x1, x2), min(y1, y2), PAN_Z, max(x1, x2), max(y1, y2), 17.3)
    for i, (x, y) in enumerate(PI_STANDOFFS):
        ref('5in Pi standoff %d' % (i + 1), x - 2.5, y - 2.5, PI_ZTOP, x + 2.5, y + 2.5, PAN_Z)
    ref('Pi 5', PI_BOX[0], PI_BOX[1], PI_ZTOP - 17.0, PI_BOX[2], PI_BOX[3], PI_ZTOP)

    tl = d.timeline
    bad = [(tl.item(i).name, tl.item(i).errorOrWarningMessage) for i in range(tl.count)
           if tl.item(i).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
    print(app.activeDocument.name, 'timeline items', tl.count, 'unhealthy', bad)
    for b in r.bRepBodies:
        bb = b.boundingBox
        print(b.name, [round(v * 10, 2) for v in (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z, bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)],
              'vol', round(b.volume * 1000))
