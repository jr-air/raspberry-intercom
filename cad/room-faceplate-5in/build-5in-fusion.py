import adsk.core, adsk.fusion, math

# ---------------------------------------------------------------------------
# 5" room bezel (Raspberry Pi Touch Display 2, 5", portrait) - Amazon speaker
# Model: origin = wall-box centre, +Z out of the wall, back plate on the wall at Z 0.
# Bezel 155 x 203, top at Y 95, bottom at Y -108.
# Screen: STEP + (0, 3.33, 13.08)  -> glass front at Z 18, glass Y -65.9 .. 77.5.
# The Pi mounts on the screen's own standoffs (USB end up, as on the 7"); the screen
# sits 17.5 mm from the top so the Pi stays inside the wall-box opening (Y < 69).
# ---------------------------------------------------------------------------
TOP, BOT, HW = 95.0, -108.0, 77.5
WALL = 2.5
DY, DZ = 3.33, 13.08
GLASS = (-45.73, -69.23 + DY, 45.73, 74.17 + DY)          # x1 y1 x2 y2
WIN = (-32.25, DY - 56.4, 32.25, DY + 56.4)                # active area + ~1.2
POSTS = [(53.0, 66.5), (-53.0, 66.5), (53.0, -55.5), (-53.0, -55.5)]
DISP_BOSSES = [(25.5, -49.38 + DY), (-25.5, -49.38 + DY), (25.5, 54.32 + DY), (-25.5, 54.32 + DY)]
# Screen's Pi standoffs (Ø5, 8.5 mm long, STEP Z -2.48..-10.98): Pi 5 hole pattern 49 x 58
PI_STANDOFFS = [(x, y + DY) for x in (-24.5, 24.5) for y in (-17.7, 40.3)]
PI_X0, PI_Y0 = -28.0, -17.7 + DY - 3.5                       # Pi 5 (56 x 85), USB end up
PI_ZTOP = -10.98 + DZ                                         # Pi board sits on the standoff ends
PAN_Z = -2.48 + DZ          # flat rim of the screen's back pan (X +-35.98, Y -62.87..60.87 in the STEP)
CAR_T = 4.0                 # carrier frame thickness (as the 7")
SPK = (22.0, -86.0)                                         # Amazon speaker centre (off-centre: misses wall-box screw)
MIC = (-55.0, -86.0)
AMP_HOLES = [(48.53, -75.03), (61.23, -75.03)]
GRILLE = [(-10.2, 0), (-8.5, -2.95), (-8.5, 2.95), (-6.8, -5.9), (-6.8, 0), (-6.8, 5.9),
          (-5.1, -8.85), (-5.1, -2.95), (-5.1, 2.95), (-5.1, 8.85), (-3.4, -5.9), (-3.4, 0), (-3.4, 5.9),
          (-1.7, -8.85), (-1.7, -2.95), (-1.7, 2.95), (-1.7, 8.85), (0, -5.9), (0, 0), (0, 5.9),
          (1.7, -8.85), (1.7, -2.95), (1.7, 2.95), (1.7, 8.85), (3.4, -5.9), (3.4, 0), (3.4, 5.9),
          (5.1, -8.85), (5.1, -2.95), (5.1, 2.95), (5.1, 8.85), (6.8, -5.9), (6.8, 0), (6.8, 5.9),
          (8.5, -2.95), (8.5, 2.95), (10.2, 0)]

app = adsk.core.Application.get()
P = adsk.core.Point3D.create
V = adsk.core.ValueInput.createByReal
OP_NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
OP_JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
OP_CUT = adsk.fusion.FeatureOperations.CutFeatureOperation


def run(_context: str):
    d = adsk.fusion.Design.cast(app.activeProduct)
    if app.activeDocument.name.startswith('Untitled') and any(b.name == 'Front Bezel' for b in d.rootComponent.bRepBodies) \
            and not app.activeDocument.isSaved:
        tl0 = d.timeline                      # rebuild our own unsaved 5" document in place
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
    s = sketch(zplane(20), 'Display window (5in active area)')
    rect(s, *WIN)
    ext(profs(s), -2.5, OP_CUT, 'Display window', bez)
    s = sketch(zplane(20), 'Mic port')
    circle(s, MIC[0], MIC[1], 1.6)
    ext(profs(s), -2.5, OP_CUT, 'Mic port', bez)
    s = sketch(zplane(18), 'Display glass locating frame')
    rect(s, GLASS[0] - 2.3, GLASS[1] - 2.3, GLASS[2] + 2.3, GLASS[3] + 2.3)
    rect(s, GLASS[0] - 0.3, GLASS[1] - 0.3, GLASS[2] + 0.3, GLASS[3] + 0.3)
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
    for x in (-45.0, 45.0):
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
    s = sketch(zplane(14), 'Amazon speaker wire notch')
    rect(s, sx - 4.0, sy + 15.2, sx + 4.0, sy + 17.7)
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
    for x in (-45.0, 45.0):
        rect(s, x - 5, BP[1], x + 5, BP[1] + 10)
    for x in (-40.0, 40.0):
        rect(s, x - 5, BP[3] - 10, x + 5, BP[3])
    ext(profs(s), 8, OP_JOIN, 'Bezel retaining bosses', bp)
    pl = yplane(BP[1])
    s = sketch(pl, 'Bottom insert holes M3')
    for x in (-45.0, 45.0):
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
    s = sketch(zplane(-1), 'Back plate speaker opening')
    rect(s, sx - 15.7, sy - 17.2, sx + 15.7, sy + 17.2)
    ext(profs(s), 14, OP_CUT, 'Back plate speaker opening', bp)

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
    # A U-shaped frame like the 7" carrier: it presses the screen's flat back-pan rim
    # (2.2 mm down each side, 5 mm along the bottom) into the bezel and screws to
    # the four bezel posts. The Pi, its standoffs and the screen's bosses sit in the
    # opening, so nothing is between the screen and the Pi. No top bar: the Pi
    # reaches the top of the screen.
    cz = PAN_Z - CAR_T
    s = sketch(zplane(cz), 'Carrier frame outline')
    poly(s, [(-57.5, -62.0), (57.5, -62.0), (57.5, 70.5), (36.0, 70.5), (36.0, 69.5), (33.8, 69.5),
             (33.8, -54.6), (-33.8, -54.6), (-33.8, 69.5), (-36.0, 69.5), (-36.0, 70.5), (-57.5, 70.5)])
    car = ext(profs(s), CAR_T, OP_NEW, 'Carrier frame').bodies.item(0)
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
    ref('5in display body', -36.57, -63.37 + DY, PAN_Z, 36.48, 61.46 + DY, 17.3)
    for i, (x, y) in enumerate(PI_STANDOFFS):
        ref('5in Pi standoff %d' % (i + 1), x - 2.5, y - 2.5, PI_ZTOP, x + 2.5, y + 2.5, -2.48 + DZ)
    ref('Pi 5', PI_X0, PI_Y0, PI_ZTOP - 17.0, PI_X0 + 56.0, PI_Y0 + 85.0, PI_ZTOP)

    tl = d.timeline
    bad = [(tl.item(i).name, tl.item(i).errorOrWarningMessage) for i in range(tl.count)
           if tl.item(i).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
    print('timeline items', tl.count, 'unhealthy', bad)
    for b in r.bRepBodies:
        bb = b.boundingBox
        print(b.name, [round(v * 10, 2) for v in (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z, bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)],
              'vol', round(b.volume * 1000))
