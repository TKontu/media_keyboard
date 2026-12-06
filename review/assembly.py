"""Multimedia keyboard: integrated backplate (replaces the Air60 stock bottom case) + review GLB.

Envelope = the earlier minimum shape (multimediakeyboard.step): keyboard tray footprint + tapered back
strip with its left lobe + a dock hugging the trackpad.
Variable thickness: flat bottom plane; the top is ONE inclined plane (keycap tops = trackpad top = deck)
rising from the front at the trackpad's own wedge angle (~2.8 deg), flat behind the trackpad.
Every height is set by what has to fit under it, nothing more.
The scroll wheel (OD 25, W 7; bearing OD 16 x 5 on the left, encoder on the right) runs through the slab and shows above and below.
Electronics: GL850G power board in the back-left strip (POWER_IN in the back wall);
XIAO + LP403035 under the keyboard PCB where the slope leaves room. 5 V wired everywhere,
56 kOhm mini USB-C plugs into the keyboard and trackpad. 3 print parts <= 210 mm, glued.
Units mm; X right, Y back, Z up; bottom plane z = 0."""
import os, math, cadquery as cq, trimesh, numpy as np
from cadquery import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
ref = cq.importers.importStep(os.path.join(HERE, "../multimediakeyboard.step")).solids().vals()
size = lambda s: (round(s.BoundingBox().xlen), round(s.BoundingBox().ylen))
pick = lambda wh: [s for s in ref if size(s) == wh][0]

# ---------------- parameters (★ = estimate, measure) ----------------
BOT, FLOOR_T = 0.0, 1.6
FLOOR = BOT + FLOOR_T
POCKET_FLOOR = 0.8        # floor under the parts' pockets
BAT = (118.0, 39.0, 3.9)  # Air60 battery, measured (thickness "a little under 4")
FRAME_H = 11.0            # Air60 top frame thickness, all around (measured); its top = the trim
TRIM_FRONT = FRAME_H + FLOOR_T   # front: frame + floor only (almost flush with the frame)
TRIM_W, TRIM_D = 5.4, 4.0 # trim width / depth (trim top -> plate), measured
TRIM_CH = 0.5             # trim edge chamfer (measured)
PLATE_ABOVE_PCB = 3.5     # ★ plate top above PCB bottom
KEYCAP_ABOVE_TRIM = 5.0   # ★ keycap tops above the trim (to measure)
FRAME_GAP = 0.3
WALL, GAP = 3.0, 0.5
KB = (297.0, 107.0)
KB_PORT_Y = 95.0          # ★ keyboard USB-C port on the left end face
SPLITS = (150.0, 297.0)
WHL_R, WHL_W = 12.5, 7.0  # measured: OD 25, width 7
FOOT_H = 3.0              # (no feet now) wheel shows FOOT_H - 1 below the bottom

def box(x, y, z, w, d, h): return cq.Workplane().box(w, d, h, centered=False).translate((x, y, z)).val()
def rbox(x, y, z, w, d, h, r):
    return cq.Workplane().center(x + w/2, y + d/2).rect(w, d).extrude(h).edges("|Z").fillet(r).translate((0, 0, z)).val()
def cyl(r, h, x, y, z, d=(0, 0, 1)): return cq.Solid.makeCylinder(r, h, V(x, y, z), V(*d))
def g2_outline(verts):
    """verts: [(x, y, L, n)], counter-clockwise. Corner = superellipse |.|^n blend of leg length L
    (n = 2: circular arc of radius L; n > 2: curvature 0 at both ends -> G2 with the straight edges)."""
    N = len(verts); P = [np.array(v[:2], float) for v in verts]; edges = []; ends = []
    for i, (x, y, L, n) in enumerate(verts):
        a = P[i] - P[i-1]; a /= np.linalg.norm(a); b = P[(i+1) % N] - P[i]; b /= np.linalg.norm(b)
        th = np.linspace(0, np.pi/2, 13)
        pts = [P[i] - a*L*(1 - np.sin(t)**(2/n)) + b*L*(1 - np.cos(t)**(2/n)) for t in th]
        pts = [V(p[0], p[1], 0) for p in pts]
        if n == 2:
            m = P[i] - a*L*(1 - math.sin(math.pi/4)) + b*L*(1 - math.cos(math.pi/4))
            edges.append(cq.Edge.makeThreePointArc(pts[0], V(m[0], m[1], 0), pts[-1]))
        else:
            edges.append(cq.Edge.makeSpline(pts, tangents=[V(a[0], a[1], 0), V(b[0], b[1], 0)]))
        ends.append((pts[0], pts[-1]))
    allE = []
    for i in range(N):
        allE.append(edges[i]); allE.append(cq.Edge.makeLine(ends[i][1], ends[(i+1) % N][0]))
    return cq.Wire.assembleEdges(allE)
def poly(pts, z0, h): return cq.Workplane().polyline(pts).close().extrude(h).translate((0, 0, z0)).val()

# ---------------- trackpad: as in the STEP (thick edge + port at the back), bottom flat ----------------
tp = pick((160, 115)); c = tp.BoundingBox().center
big = lambda s: sorted([f for f in s.Faces() if f.geomType() == "PLANE"], key=lambda f: -f.Area())[:2]
bottom = [f for f in big(tp) if f.normalAt().z < 0][0]
n = bottom.normalAt(); phi = math.degrees(math.atan2(n.y, -n.z))
tp = tp.rotate(V(0, c.y, c.z), V(1, c.y, c.z), phi)
topf = [f for f in big(tp) if f.normalAt().z > 0][0]; nt = topf.normalAt()
_bat = pick((120, 40)).BoundingBox(); BAT_Y0 = _bat.center.y - BAT[1]/2
# minimum incline: nothing may hang below the Air60 frame plane except its USB-C, so the battery (in a pocket,
# as far back as the well allows) must clear the frame underside at its front edge
SLOPE = (POCKET_FLOOR + BAT[2] + 0.3 + FRAME_H - TRIM_FRONT) / BAT_Y0
ANG = math.degrees(math.atan(SLOPE))
tp = tp.rotate(V(0, c.y, c.z), V(1, c.y, c.z), ANG - math.degrees(math.atan(-nt.y / nt.z)))   # trackpad top || trim
def ztop(y): return TRIM_FRONT + SLOPE * y                   # trim = top plane
def zfb(y): return ztop(y) - FRAME_H                         # keyboard top-frame underside
def zpcb(y): return ztop(y) - TRIM_D - PLATE_ABOVE_PCB
tb = tp.BoundingBox()
tp = tp.translate((KB[0] + 0.5 - tb.xmin, WALL + GAP - tb.ymin, 0)); tb = tp.BoundingBox()
topf = [f for f in big(tp) if f.normalAt().z > 0][0]
tcen = topf.Center()
tp = tp.translate((0, 0, ztop(tcen.y) - tcen.z)); tb = tp.BoundingBox()
TP_BOT = tb.zmin
TP_BH = [f for f in big(tp) if f.normalAt().z < 0][0].BoundingBox().zmax   # high end of the (tilted) bottom
Y_FLAT = tb.ymax + GAP                                       # top plane flat behind the trackpad
Z_BACK = ztop(Y_FLAT)
print(f"slope {ANG:.2f} deg; thickness front {ztop(0):.1f} mm -> back {Z_BACK:.1f} mm")

# ---------------- envelope: ONE outline, G2 corners (straight back edge, flat bottom) ----------------
HB = 60.0
DX = tb.xmax + GAP + WALL
Y_END = tb.ymax + GAP + 5.5 + WALL                             # behind the trackpad: vertical USB-C plug board + wall
LX, LY0, YBL = -26.0, 69.0, 136.5                              # lobe: left edge, front edge, back-left height
def YB(x): return YBL + (Y_END - YBL) * (x - LX) / (DX - LX)  # the straight back edge
OUTLINE = [(0, 0, 7.5, 2),            # keyboard front-left: the Air60 frame's R7.5
           (DX, 0, 12.6, 3), (DX, Y_END, 12.6, 3),            # dock corners (G2)
           (LX, YBL, 16, 3), (LX, LY0, 18, 3),                # lobe corners (G2, larger: hand)
           (0, LY0, 6, 2)]                                    # lobe front -> keyboard side (concave)
case = cq.Solid.extrudeLinear(cq.Face.makeFromWires(g2_outline(OUTLINE)), V(0, 0, HB))
# top: inclined plane, flat behind Y_FLAT (profile in YZ, extruded along X)
prof = cq.Workplane("YZ").polyline([(-30, BOT - 1), (300, BOT - 1), (300, Z_BACK), (Y_FLAT, Z_BACK), (-30, ztop(-30))]) \
    .close().extrude(800).translate((-100, 0, 0)).val()
case = case.intersect(prof)
def ztopv(v): return min(ztop(v.Y), Z_BACK)
def round_loop(sh, pick_edges, radii, label):   # largest radius OCC builds as a valid solid
    v0 = sh.Volume(); es = pick_edges(sh)
    for r in radii:
        try:
            c_ = sh.fillet(r, es)
            if c_.isValid() and 0.95 * v0 < c_.Volume() < v0: print(f"{label} rounding r{r} ({len(es)} edges)"); return c_, r
        except Exception: pass
    print(f"{label} rounding FAILED"); return sh, 0
case, TOP_R = round_loop(case, lambda sh: [e for e in sh.Edges() if all(abs(v.Z - ztopv(v)) < 0.05 for v in e.Vertices())
                                            and not all(abs(v.Y - Y_FLAT) < 0.2 for v in e.Vertices())], (4.0, 3.0, 2.5, 2.0), "top edge")
case, BOT_R = round_loop(case, lambda sh: [e for e in sh.Edges() if all(abs(v.Z - BOT) < 1e-3 for v in e.Vertices())], (4.0, 3.0, 2.0), "bottom edge")
ENV = case
def above(dz):   # region above the plane ztop(y) - dz
    return cq.Workplane("YZ").polyline([(-30, ztop(-30) - dz), (300, ztop(300) - dz), (300, 200), (-30, 200)]) \
        .close().extrude(800).translate((-100, 0, 0)).val()
bb = case.BoundingBox()
print(f"envelope {bb.xlen:.1f} x {bb.ylen:.1f} mm")

# ---------------- keyboard well, bosses ----------------
# keyboard: the Air60 top frame (11 mm, trim on top) drops into a pocket whose floor is the frame underside;
# inside the frame, the space under the PCB goes down to the case floor
case = case.cut(rbox(-FRAME_GAP, -FRAME_GAP, BOT, KB[0] + 2*FRAME_GAP, KB[1] + 2*FRAME_GAP, 80, 7.5 + FRAME_GAP).intersect(above(FRAME_H)))
case = case.cut(rbox(WALL, WALL, FLOOR, KB[0] - 2*WALL, KB[1] - 2*WALL, 80, 5))
def trim_edges(sh, inside=None):
    out = []
    for e in sh.Edges():
        vs = e.Vertices()
        if all(abs(v.Z - min(ztop(v.Y), ztop(Y_FLAT))) < 0.05 for v in vs) and (inside is None or all(inside(v) for v in vs)):
            out.append(e)
    return out
for label, fn in (("rim", lambda v: -1 < v.X < KB[0] + 1 and -1 < v.Y < KB[1] + 1),):
    _ok, _sel = 0, trim_edges(case, fn)
    for e0 in _sel:
        try:
            m = [e for e in case.Edges() if e.Center().sub(e0.Center()).Length < 1e-3]
            case = case.chamfer(TRIM_CH, None, m); _ok += 1
        except Exception: pass
    print(f"{label} chamfer: {_ok}/{len(_sel)} edges")
bat = _bat
posts = sorted({(round((b := s.BoundingBox()).center.x, 2), round(b.center.y, 2)) for s in ref if size(s) == (4, 4)})
for x, y in posts:
    case = case.fuse(cyl(2.0, zpcb(y) - FLOOR - 0.2, x, y, FLOOR).fuse(cq.Solid.makeCone(4.0, 2.0, 2.0, V(x, y, FLOOR), V(0, 0, 1))))
    case = case.cut(cyl(0.5, 6, x, y, zpcb(y) - 5.5))

# ---------------- trackpad pocket (bottom flat), hollow underneath, plug pocket ----------------
case = case.cut(rbox(tb.xmin - GAP, tb.ymin - GAP, TP_BH, tb.xlen + 2*GAP, tb.ylen + 2*GAP, 80, 6)).cut(tp)
if TP_BOT - FLOOR > 3:
    case = case.cut(rbox(tb.xmin + 6, tb.ymin + 6, FLOOR, tb.xlen - 12, tb.ylen - 12, TP_BOT - FLOOR - 1.6, 6))
TP_PLUG = (tb.center.x, tb.ymax)
case = case.cut(rbox(TP_PLUG[0] - 7, TP_PLUG[1] - 1, TP_BOT + 0.5, 14, GAP + 6.5, Z_BACK - 1.6 - TP_BOT - 0.5, 2))

# ---------------- back-left lobe: key, scroll wheel on a bottom hatch ----------------
CAV_TOP = Z_BACK - 2.0
def under_skin(sh, t=1.8): return sh.cut(above(t)).intersect(box(-60, -10, FLOOR, 600, 300, CAV_TOP - FLOOR))
cav = poly([(-23, 84), (-14, 72), (-3, 72), (-3, 108), (1.5, 108), (1.5, 133), (-11, 133), (-23, 121)], FLOOR, 60)
case = case.cut(under_skin(cav))
# rest of the back strip hollow (2.8 mm walls follow the back edge)
case = case.cut(poly([(40, 107.5), (294, 107.5), (294, YB(294) - 2.8), (40, YB(40) - 2.8)], FLOOR, CAV_TOP - FLOOR))
PLUG_POCKET = box(-5.8, KB_PORT_Y - 6, zpcb(KB_PORT_Y) - 1, 11.8, 12, ztop(KB_PORT_Y - 6) - 2.0 - zpcb(KB_PORT_Y) + 1)
case = case.cut(PLUG_POCKET)                                                             # keyboard plug pocket
case = case.cut(box(-4, 100.5, 2.2, 8, 5, 4.5))                                          # wire pass, lobe <-> well
WHL = (-12.5, 116.0)
wz0 = BOT - (FOOT_H - 1) + WHL_R + 0.3                                   # axle: wheel shows FOOT_H-1 below
BR_OD, BR_W, BR_ID = 10.0, 4.0, 4.5        # user's bearing: D10 x B4, bore ~4.5 (★ fits the wheel shaft)
BX0 = WHL[0] - WHL_W/2 - 0.5 - BR_W
ENC_X, ENC_Z = WHL[0] + WHL_W/2 + 4, max(wz0 - 5, FLOOR + 0.5)
# bearing housing hangs from the skin; its bore opens down onto the hatch
case = case.fuse(box(LX + 2.5, WHL[1] - 10.5, FLOOR, BX0 + BR_W + 0.6 - LX - 2.5, 21, CAV_TOP - FLOOR))
case = case.cut(cyl(BR_OD/2 + 0.05, BR_W + 0.2, BX0 - 0.1, WHL[1], wz0, (1, 0, 0)))
case = case.cut(box(BX0 - 0.1, WHL[1] - BR_OD/2 - 0.05, FLOOR - 0.01, BR_W + 0.2, BR_OD + 0.1, wz0 - FLOOR))
case = case.cut(rbox(WHL[0] - WHL_W/2 - 1, WHL[1] - 13.5, FLOOR - 0.01, WHL_W + 2, 27, CAV_TOP - FLOOR, 1.5))   # wheel room
case = case.cut(box(BX0 + BR_W, WHL[1] - 13.5, FLOOR - 0.01, 1.2, 27, CAV_TOP - FLOOR))                         # running gap
# clean wheel windows: stadium slot sized to the wheel's chord + a 45 deg flare into the surface
def stadium(L, W, z): return cq.Workplane().workplane(offset=z).center(WHL[0], WHL[1]).slot2D(L, W, 90).wires().val()
def window(L, W, z_in, z_s, flare, up=True):
    zf = z_s - flare if up else z_s + flare
    lo, hi = (z_in, zf) if up else (zf, z_in)
    prism = cq.Solid.extrudeLinear(cq.Face.makeFromWires(stadium(L, W, lo)), V(0, 0, hi - lo + 0.01))
    fl = cq.Solid.makeLoft([stadium(L, W, zf), stadium(L + 2*flare + 1, W + 2*flare + 1, z_s + (0.5 if up else -0.5))], True)
    return prism.fuse(fl)
zt = ztop(WHL[1])
WIN_L = 2 * math.sqrt(WHL_R**2 - max(0.0, CAV_TOP - 1 - wz0)**2) + 2.0   # wheel chord where it leaves the cavity + 1 mm each end
TOP_WIN = window(WIN_L, WHL_W + 2, CAV_TOP - 1, zt, 1.5).rotate(V(0, WHL[1], zt), V(1, WHL[1], zt), ANG)
case = case.cut(TOP_WIN)
# bottom hatch (glued, lip on a 1.5 mm ledge): carries the bearing saddle, the encoder seat and the lower wheel window.
# Wheel + axle + bearing + encoder are assembled on it and go in from below.
hx, hy, hw, hd, hr = LX + 3, WHL[1] - 14.5, 3 - LX - 3, 29.0, 4.0
case = case.cut(rbox(hx, hy, BOT - 1, hw, hd, 1.8, hr)).cut(rbox(hx + 1.5, hy + 1.5, 0.79, hw - 3, hd - 3, FLOOR - 0.79 + 0.02, hr - 1.5))
hatch = rbox(hx + 0.1, hy + 0.1, BOT, hw - 0.2, hd - 0.2, 0.8, hr - 0.1).fuse(rbox(hx + 1.6, hy + 1.6, 0.8, hw - 3.2, hd - 3.2, FLOOR - 0.8, hr - 1.6))
hatch = hatch.fuse(box(BX0, WHL[1] - BR_OD/2, FLOOR, BR_W, BR_OD, wz0 - FLOOR).cut(cyl(BR_OD/2, BR_W + 1, BX0 - 0.5, WHL[1], wz0, (1, 0, 0))))
hatch = hatch.fuse(box(ENC_X, WHL[1] - 6, FLOOR, 6, 12, ENC_Z - FLOOR))
hatch = hatch.cut(window(19.0, WHL_W + 2, FLOOR + 1, BOT, 1.0, up=False))
# top-left key: NuPhy low-profile switch (★ Gateron LP: 14 x 14 plate cutout) + spare NuPhy 1u cap, tilted like the Air60 keys
SW_CUT, PLATE_T, KEY_PLATE = 14.0, 1.5, TRIM_D + KEYCAP_ABOVE_TRIM
KEY = (-13.5, 88.0)
kx, ky = KEY
k_top = ztop(ky) + KEYCAP_ABOVE_TRIM; k_plate = k_top - KEY_PLATE
def ktilt(sh): return sh.rotate(V(0, ky, k_plate), V(1, ky, k_plate), ANG)
cup = ktilt(rbox(kx - 11, ky - 11, k_plate - PLATE_T, 22, 22, 30, 3).cut(rbox(kx - 9.5, ky - 9.5, k_plate, 19, 19, 30, 2))
            .cut(box(kx - SW_CUT/2, ky - SW_CUT/2, k_plate - PLATE_T - 1, SW_CUT, SW_CUT, PLATE_T + 2)))
case = case.fuse(cup.intersect(ENV))
case = case.cut(ktilt(rbox(kx - 9.5, ky - 9.5, k_plate, 19, 19, 30, 2)))           # key well through the skin
case = case.cut(PLUG_POCKET)
# finger scoop under the key (the only shaped part of the bottom): spherical dish, 4 mm deep, skin kept
DISH_C, DISH_RS, DISH_D = (-16.0, 82.5), 28.0, 4.0
_dc = V(DISH_C[0], DISH_C[1], BOT + DISH_D - DISH_RS)
sph = lambda r: cq.Solid.makeSphere(r, _dc, angleDegrees1=-90, angleDegrees2=90)
case = case.fuse(sph(DISH_RS + FLOOR_T).intersect(ENV).intersect(box(-60, 0, BOT, 58.5, 200, 30))).cut(sph(DISH_RS))
# power board (40 x 30) in the strip, POWER_IN facing the back wall
PB = (252.0, YB(292) - 2.8 - 30.5)    # next to the trackpad, front third under the keyboard
case = case.cut(box(PB[0] - 0.5, KB[1] - WALL - 0.5, FLOOR, 41, WALL + 1, zfb(KB[1] - WALL) - FLOOR))   # through the well wall
EL_Z = POCKET_FLOOR + 0.1                # flat on its pocket floor (tape), no standoffs
pin_x, pin_z = PB[0] + 20, EL_Z + 1.6 + 1.6
case = case.cut(cyl(1.9, 12, pin_x - 2.9, PB[1] + 29, pin_z, (0, 1, 0)).fuse(cyl(1.9, 12, pin_x + 2.9, PB[1] + 29, pin_z, (0, 1, 0)))
                .fuse(box(pin_x - 2.9, PB[1] + 29, pin_z - 1.9, 5.8, 12, 3.8)))
# XIAO + LiPo under the PCB
XI = (16.0, 64.0); LI = (40.0, 67.0)

# floor pockets: parts sink to POCKET_FLOOR so they clear the frame plane with the least incline
POCKETS = {"kb_battery": (bat.center.x - BAT[0]/2, BAT_Y0, BAT[0], BAT[1]), "xiao": (XI[0], XI[1], 21, 17.8),
           "xiao_battery": (LI[0], LI[1], 35, 30), "power_board": (PB[0], PB[1], 40, 30)}
for k, (x_, y_, w_, d_) in POCKETS.items():
    case = case.cut(box(x_ - 0.6, y_ - 0.6, POCKET_FLOOR, w_ + 1.2, d_ + 1.2, FLOOR - POCKET_FLOOR + 0.01))

# ---------------- power-switch access ----------------
# Air60 switches: back edge, left (★ x range); finger notch in the deck behind the frame, closed to the cavity
KB_SW = (4.0, 34.0)                      # Air60 toggles at ~6.5 and ~26.5 mm from the left end (photo)
x0, x1 = KB_SW
n_top = zfb(KB[1]) + 4.0                 # ★ toggles low on the Air60 back face; pocket closed above (top skin intact)
case = case.cut(rbox(x0, KB[1] - 3, BOT - 1, x1 - x0, 10, n_top - BOT + 1, 3))
# Magic Trackpad switch: back edge near the outer (right) end (★); scallop through the dock back wall
TP_SW = (tb.xmax - 24.0, tb.xmax - 2.0)  # switch ~11 mm from the outer end (photo)
case = case.cut(rbox(TP_SW[0], tb.ymax - 5, BOT - 1, TP_SW[1] - TP_SW[0], 5 + GAP + 3, ztop(tb.ymax) - 1.6 - BOT + 1, 3))
print(f"switch pockets from below: Air60 up to z {n_top:.1f}, back wall left {YB(TP_SW[1]) - tb.ymax - GAP - 3:.1f} mm")

# trackpad wire: under the frame ledge at y = 100, then a groove in the dock floor to the port
WY = 100.0
case = case.cut(box(KB[0] - WALL - 1, WY - 1.5, FLOOR, tb.xmin + 8 - KB[0] + WALL + 1, 3, 1.8))            # floor channel well -> dock hollow
case = case.cut(box(TP_PLUG[0] - 1.5, tb.ymin + 5, FLOOR, 3, tb.ymax + 1 - tb.ymin - 5, TP_BOT + 1 - FLOOR))  # up to the plug
def zbot(x, y): return BOT
for nm, y_ in {"front": 0, "keyboard back": 107, "back edge": 140}.items():
    print(f"  thickness {nm:15s} {min(ztop(y_), Z_BACK) - BOT:5.1f} mm")

# ---------------- glued splice plates (recessed into the local underside) ----------------
plates = []
for sx, ys in ((SPLITS[0], (14, 42)), (SPLITS[1], (60, 80))):
    for py in ys:
        zl = min(zbot(sx - 10, py), zbot(sx + 10, py)); zh = max(zbot(sx - 10, py), zbot(sx + 10, py))
        case = case.cut(box(sx - 15, py - 6, zl - 0.01, 30, 12, zh - zl + 1.2))
        plates.append(box(sx - 14.8, py - 5.8, zh, 29.6, 11.6, 1.2))
# joint 2 (keyboard | dock): glued butt joint + 2 dowel pins (Ø3 x 10) through the solid back band
DOWELS = [(123.5, 16.8)]                 # one Ø3 dowel: the band behind the trackpad is only ~9 mm deep
for dy, dz in DOWELS:
    case = case.cut(cyl(1.6, 11, SPLITS[1] - 5.5, dy, dz, (1, 0, 0)))
case = case.clean()

# ---------------- components ----------------
parts = {}
def tilt(s):   # flat keyboard build (PCB bottom z = 0 at y = 0) -> on the inclined PCB plane
    return s.rotate(V(0, 0, 0), V(1, 0, 0), ANG).translate((0, 0, zpcb(0)))
T0 = TRIM_D + PLATE_ABOVE_PCB                                # trim height above PCB bottom (flat build)
U = 19.05
rows = [[1]*13 + [2], [1.5] + [1]*12 + [1.5], [1.75] + [1]*11 + [2.25], [2.25] + [1]*10 + [2.75], [1.25]*3 + [6.25] + [1.25]*4]
parts["keyboard"] = tilt(rbox(4, 4, 0, KB[0] - 8, KB[1] - 8, 1.6, 4).fuse(rbox(4, 4, PLATE_ABOVE_PCB - 1.5, KB[0] - 8, KB[1] - 8, 1.5, 4)))
fr = rbox(0, 0, T0 - FRAME_H, KB[0], KB[1], FRAME_H, 7.5).cut(rbox(TRIM_W, TRIM_W, T0 - TRIM_D - 0.01, KB[0] - 2*TRIM_W, KB[1] - 2*TRIM_W, 20, 2)) \
    .cut(rbox(WALL - 0.5, WALL - 0.5, T0 - FRAME_H - 1, KB[0] - 2*WALL + 1, KB[1] - 2*WALL + 1, FRAME_H - TRIM_D + 1, 4))
try: fr = cq.Workplane().add(fr).faces(">Z").edges().chamfer(TRIM_CH).val()
except Exception as e: print("frame chamfer skipped:", type(e).__name__)
parts["kb_frame"] = tilt(fr).translate((0, 0, 0.02))
caps = None; x00, y00 = (KB[0] - 15*U)/2, (KB[1] - 5*U)/2
for r, row in enumerate(rows):
    x = x00
    for w in row:
        cc = rbox(x + 0.6, y00 + (4 - r)*U + 0.6, T0 + KEYCAP_ABOVE_TRIM - 3.2, w*U - 1.2, U - 1.2, 3.2, 1.5)
        caps = cc if caps is None else caps.fuse(cc); x += w*U
parts["keycaps"] = tilt(caps)
def on_floor(sh, y0, lift=0.0):   # part built at FLOOR -> lying flat in its floor pocket (0.1 tape)
    return sh.translate((0, 0, POCKET_FLOOR + 0.1 - FLOOR))
parts["kb_battery"] = on_floor(box(bat.center.x - BAT[0]/2, BAT_Y0, FLOOR, *BAT), BAT_Y0)
parts["trackpad"] = tp
wx, wy = WHL
wheel = cyl(WHL_R, WHL_W, wx - WHL_W/2, wy, wz0, (1, 0, 0))
for k in range(24):
    a = 2*np.pi*k/24
    wheel = wheel.fuse(cyl(0.6, WHL_W, wx - WHL_W/2, wy + (WHL_R - 0.3)*np.cos(a), wz0 + (WHL_R - 0.3)*np.sin(a), (1, 0, 0)))
parts["scroll_wheel"] = wheel.fuse(cyl(BR_ID/2, WHL_W + 2*BR_W + 4, BX0, wy, wz0, (1, 0, 0)))
parts["bearing"] = cyl(BR_OD/2, BR_W, BX0, wy, wz0, (1, 0, 0)).cut(cyl(BR_ID/2, BR_W, BX0, wy, wz0, (1, 0, 0)))
parts["wheel_hatch"] = hatch
parts["encoder"] = box(ENC_X, wy - 6, ENC_Z, 6, 12, 10)      # ★ size
sw = box(kx - 7, ky - 7, k_plate - PLATE_T - 2.2, 14, 14, 2.2).fuse(box(kx - 7.5, ky - 7.5, k_plate, 15, 15, 1.2)) \
    .fuse(box(kx - 2.5, ky - 2.5, k_plate + 1.2, 5, 5, k_top - 3.2 - k_plate - 1.2)) \
    .fuse(cyl(0.5, 3, kx - 4.4, ky + 4.7, k_plate - PLATE_T - 5.2)).fuse(cyl(0.5, 3, kx + 2.6, ky + 5.7, k_plate - PLATE_T - 5.2))
parts["key_switch"] = ktilt(sw)
parts["key_cap"] = ktilt(rbox(kx - 8.4, ky - 8.4, k_top - 3.2, 16.8, 16.8, 3.2, 1.5))
parts["power_board"] = box(PB[0], PB[1], EL_Z, 40, 30, 1.6).fuse(box(pin_x - 4.45, PB[1] + 30 - 7.1, EL_Z + 1.6, 8.9, 7.5, 3.2)) \
    .fuse(box(PB[0] + 2, PB[1] + 0.1, EL_Z + 1.6, 36, 7.5, 3.2))
parts["xiao"] = on_floor(box(XI[0], XI[1], FLOOR, 21, 17.8, 1.2).fuse(box(XI[0] + 3, XI[1] + 3, FLOOR + 1.2, 13, 11.8, 1.6)), XI[1], 0.2)
parts["xiao_battery"] = on_floor(box(LI[0], LI[1], FLOOR, 35, 30, 4), LI[1], 0.2)
parts["plugs"] = box(-5.5, KB_PORT_Y - 4.5, zpcb(KB_PORT_Y) + 0.3, 6.5, 9, 3.5) \
    .fuse(box(TP_PLUG[0] - 5, TP_PLUG[1] + 0.3, TP_BH + 0.5, 10, 1.2, 8.0))   # vertical USB-C plug board
def zw(x, y): return FLOOR + 0.8
def wire(pts, z=None):
    w = None
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        p0, p1 = V(x0, y0, zw(x0, y0)), V(x1, y1, zw(x1, y1))
        s_ = cq.Solid.makeCylinder(0.6, (p1 - p0).Length, p0, p1 - p0); w = s_ if w is None else w.fuse(s_)
    return w
wz = FLOOR + 0.8
bx = PB[0]
parts["wires"] = wire([(bx + 3, PB[1] + 1), (bx + 3, 95), (-2, 95)]) \
    .fuse(wire([(bx + 10, PB[1] + 1), (bx + 10, 90), (38, 90), (38, 74)])) \
    .fuse(wire([(26, 64), (26, 102), (-2, 102), (-2, 112)])) \
    .fuse(wire([(-2, 102), (kx, 102), (kx, 99)])) \
    .fuse(wire([(bx + 36, PB[1] + 2.6), (TP_PLUG[0], WY), (TP_PLUG[0], TP_PLUG[1])]))
dw = None
for dy, dz in DOWELS:
    d_ = cyl(1.5, 10, SPLITS[1] - 5, dy, dz, (1, 0, 0)); dw = d_ if dw is None else dw.fuse(d_)
parts["dowels"] = dw
parts["splice_plates"] = plates[0]
for p in plates[1:]: parts["splice_plates"] = parts["splice_plates"].fuse(p)

# ---------------- checks ----------------
for k, sld in parts.items():
    if k in ("splice_plates", "wires", "dowels"): continue
    v = case.intersect(sld).Volume()
    print(f"  clash {k:13s} {v:8.1f} mm3" + ("   <-- CHECK" if v > 1 else ""))
for a_, b_ in (("wheel_hatch", "scroll_wheel"), ("wheel_hatch", "bearing"), ("wheel_hatch", "encoder"), ("key_switch", "plugs"),
               ("power_board", "kb_battery"), ("power_board", "trackpad")):
    v = parts[a_].intersect(parts[b_]).Volume()
    print(f"  {a_} vs {b_}: {v:.1f} mm3" + ("   <-- CHECK" if v > 0.5 else ""))
# nothing below the Air60 frame plane inside the frame (PCB underside: sockets, LEDs) except its USB-C
kb_under = rbox(WALL, WALL, BOT, KB[0] - 2*WALL, KB[1] - 2*WALL, 60, 4).intersect(above(FRAME_H))
for k in ("kb_battery", "xiao", "xiao_battery", "power_board", "wires"):
    v = kb_under.intersect(parts[k]).Volume()
    print(f"  {k} above the frame plane: {v:.1f} mm3" + ("   <-- CHECK" if v > 0.5 else ""))
kbu = parts["keyboard"]
for k in ("kb_battery", "xiao", "xiao_battery", "power_board"):
    v = kbu.intersect(parts[k]).Volume()
    print(f"  {k} vs keyboard PCB: {v:.1f} mm3" + ("   <-- CHECK" if v > 0.5 else ""))
wb = parts["scroll_wheel"].BoundingBox()
print(f"  wheel shows {wb.zmax - Z_BACK:.1f} mm above, {BOT - wb.zmin:.1f} mm below (feet {FOOT_H} mm)")

# ---------------- split ----------------
edges = [bb.xmin - 1, *SPLITS, bb.xmax + 1]
for i in range(3):
    piece = case.intersect(box(edges[i], bb.ymin - 1, BOT - 1, edges[i+1] - edges[i], bb.ylen + 2, 80))
    parts[f"case_{i+1}"] = piece; pb = piece.BoundingBox()
    print(f"case_{i+1}: {pb.xlen:.1f} x {pb.ylen:.1f} x {pb.zlen:.1f}" + ("" if max(pb.xlen, pb.ylen) <= 210 else "  <-- TOO BIG"))
    cq.exporters.export(cq.Workplane().add(piece), os.path.join(HERE, f"../cad/case_part{i+1}.stl"), tolerance=0.02, angularTolerance=0.15)

scene, tmp = trimesh.Scene(), os.path.join(HERE, "_tmp.stl")
R = trimesh.transformations.rotation_matrix(-np.pi/2, [1, 0, 0])
for k, s in parts.items():
    cq.exporters.export(cq.Workplane().add(s), tmp, tolerance=0.05, angularTolerance=0.3)
    m = trimesh.load(tmp); m.apply_transform(R); scene.add_geometry(m, node_name=k, geom_name=k)
os.remove(tmp)
out = os.path.join(HERE, "assembly.glb"); scene.export(out)
os.system(f"gzip -9kf {out}"); print(os.path.getsize(out) // 1024, "kB")
