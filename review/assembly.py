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
TRIM_FRONT, TRIM_BACK = 13.0, 19.0   # stock Air60: bottom -> trim, front / back (measured)
FRAME_H = 11.0            # Air60 top frame thickness, all around (measured); its top = the trim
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
def poly(pts, z0, h): return cq.Workplane().polyline(pts).close().extrude(h).translate((0, 0, z0)).val()

# ---------------- trackpad: as in the STEP (thick edge + port at the back), bottom flat ----------------
tp = pick((160, 115)); c = tp.BoundingBox().center
big = lambda s: sorted([f for f in s.Faces() if f.geomType() == "PLANE"], key=lambda f: -f.Area())[:2]
bottom = [f for f in big(tp) if f.normalAt().z < 0][0]
n = bottom.normalAt(); phi = math.degrees(math.atan2(n.y, -n.z))
tp = tp.rotate(V(0, c.y, c.z), V(1, c.y, c.z), phi)
topf = [f for f in big(tp) if f.normalAt().z > 0][0]; nt = topf.normalAt()
SLOPE = (TRIM_BACK - TRIM_FRONT) / KB[1]                    # trim plane, from the stock case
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

# ---------------- envelope ----------------
HB = 60.0
tray = rbox(0, 0, BOT, KB[0], KB[1], HB, 7.5)
lobe = rbox(-25, KB_PORT_Y - 9, BOT, 45, 30, HB, 12)
DX = tb.xmax + GAP + WALL
Y_END = tb.ymax + GAP + 5.5 + WALL                             # behind the trackpad: vertical USB-C plug board + wall
def YB(x): return 145.3 + (Y_END - 145.3) * (x + 15) / (DX + 15)   # one straight back edge
# strip + dock as one outline: straight back edge, right-hand corners rounded in the sketch
outline = [(-25, 110), (-15, 100), (KB[0] - 14, 100), (KB[0] - 14, 0), (DX, 0), (DX, Y_END), (-15, 145.3), (-25, 135.3)]
strip = (cq.Workplane().placeSketch(cq.Sketch().polygon(outline + [outline[0]]).vertices(">X").fillet(9))
         .extrude(HB).val())
case = tray.fuse(strip).fuse(lobe).clean()
for VR in (2.0, 1.5, 1.0):
    try:
        c_ = cq.Workplane().add(case).edges("|Z").fillet(VR).val()
        if c_.isValid(): case = c_; break
    except Exception: pass
else: VR = 0
print(f"vertical edge fillet r{VR}")
# bottom: one flat plane; its whole outline rounded (handheld), largest radius OCC builds as a valid solid
v0 = case.Volume(); bot_edges = [e for e in case.Edges() if abs(e.Center().z - BOT) < 1e-3]
for BOT_R in (6.0, 5.0, 4.0, 3.0, 2.0):
    try:
        c_ = case.fillet(BOT_R, bot_edges)
        if c_.isValid() and 0.97 * v0 < c_.Volume() < v0: case = c_; break
    except Exception: pass
else: BOT_R = 0
print(f"bottom edge rounding r{BOT_R}")
# top: inclined plane, flat behind Y_FLAT (profile in YZ, extruded along X)
prof = cq.Workplane("YZ").polyline([(-30, BOT - 1), (300, BOT - 1), (300, Z_BACK), (Y_FLAT, Z_BACK), (-30, ztop(-30))]) \
    .close().extrude(800).translate((-100, 0, 0)).val()
case = case.intersect(prof)
ENV = case
try:   # 0.5 mm chamfer on the outer trim edge (matches the Air60 frame)
    _e = [e for e in case.Edges() if not all(abs(v.Y - Y_FLAT) < 0.2 for v in e.Vertices()) and all(abs(v.Z - min(TRIM_FRONT + SLOPE*v.Y, TRIM_FRONT + SLOPE*Y_FLAT)) < 0.05 for v in e.Vertices())]
    case = case.chamfer(0.5, None, _e)
except Exception:
    _ok = 0
    for e0 in _e:   # one edge at a time: keep every edge OCC can chamfer
        try:
            m = [e for e in case.Edges() if e.Center().sub(e0.Center()).Length < 1e-3]
            case = case.chamfer(0.5, None, m); _ok += 1
        except Exception: pass
    print(f"outer chamfer: {_ok}/{len(_e)} edges")
try:
    lob = [e for e in case.Edges() if e.Center().x < -3 and e.Center().z > TRIM_FRONT - 1 and abs(e.Center().z - min(ztop(e.Center().y), ztop(Y_FLAT))) < 0.1]
    case = case.fillet(3.0, lob)
except Exception as e: print("lobe top fillet skipped:", type(e).__name__)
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
bat = pick((120, 40)).BoundingBox()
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

# ---------------- back-left: lobe + strip cavity (wheel, button, power board) ----------------
CAV_TOP = Z_BACK - 2.0
cav = poly([(-22, KB_PORT_Y - 6), (-3, KB_PORT_Y - 6), (-3, 117), (3, 117), (3, 141.5), (-12, 141.5), (-22, 136)], FLOOR, 60)
case = case.cut(cav.intersect(box(-50, -10, FLOOR, 400, 300, CAV_TOP - FLOOR)))
# rest of the back strip hollow (2.5 mm walls follow the taper)
case = case.cut(poly([(40, 107.5), (272, 107.5), (272, YB(272) - 2.8), (40, YB(40) - 2.8)], FLOOR, CAV_TOP - FLOOR))
case = case.cut(box(-5.8, KB_PORT_Y - 6, zpcb(KB_PORT_Y) - 1, 11.8, 12, ztop(KB_PORT_Y - 6) - 2.0 - zpcb(KB_PORT_Y) + 1))          # keyboard plug pocket
case = case.cut(box(-4, 92, FLOOR, 8, 6, 4)).cut(box(-4, 99, FLOOR, 8, 5, 5))           # wire passes, lobe <-> well
case = case.cut(box(52, 103.5, FLOOR, 36, 4.2, 2.5))                                     # low wire slot, board -> well
WHL = (-12.5, 126.0)
wz0 = BOT - (FOOT_H - 1) + WHL_R + 0.3                                   # axle: wheel shows FOOT_H-1 below
case = case.cut(rbox(WHL[0] - WHL_W/2 - 1, WHL[1] - 13.5, BOT - 1, WHL_W + 2, 27, 80, 1.5))   # through slot
# left: bearing OD16 x 5 in a housing; right: encoder (D-shaft). Wheel + axle + bearing go in from below,
# a glued retainer plug closes the bearing opening.
BR_OD, BR_W = 16.0, 5.0
BX0 = WHL[0] - WHL_W/2 - 0.5 - BR_W
case = case.fuse(box(-22.5, WHL[1] - 10.5, FLOOR, BX0 + BR_W + 0.6 + 22.5, 21, CAV_TOP - FLOOR))
case = case.cut(cyl(BR_OD/2 + 0.05, BR_W + 0.2, BX0 - 0.1, WHL[1], wz0, (1, 0, 0)))
case = case.cut(box(BX0 - 0.1, WHL[1] - BR_OD/2 - 0.05, BOT - 1, BR_W + 0.2, BR_OD + 0.1, wz0 + 1))
case = case.cut(box(BX0 + BR_W, WHL[1] - 13.5, BOT - 1, 1.2, 27, 80))          # running gap bearing <-> wheel
case = case.fuse(box(WHL[0] + WHL_W/2 + 4, WHL[1] - 6, FLOOR, 6, 12, max(wz0 - 5 - FLOOR, 0.5)))
# top-left key: NuPhy low-profile switch (★ Gateron LP: 14 x 14 plate cutout) + spare NuPhy 1u cap.
# Same stack as the keyboard: plate top KEY_PLATE below the keycap top; plate printed into a cup under the skin.
SW_CUT, PLATE_T, KEY_PLATE = 14.0, 1.5, TRIM_D + KEYCAP_ABOVE_TRIM   # plate TRIM_D below the trim, as in the Air60
KEY = (-13.0, 100.0)
kx, ky = KEY
k_top = ztop(ky) + KEYCAP_ABOVE_TRIM; k_plate = k_top - KEY_PLATE
def ktilt(sh): return sh.rotate(V(0, ky, k_plate), V(1, ky, k_plate), ANG)
cup = ktilt(rbox(kx - 11, ky - 11, k_plate - PLATE_T, 22, 22, 30, 3).cut(rbox(kx - 9.5, ky - 9.5, k_plate, 19, 19, 30, 2))
            .cut(box(kx - SW_CUT/2, ky - SW_CUT/2, k_plate - PLATE_T - 1, SW_CUT, SW_CUT, PLATE_T + 2)))
case = case.fuse(cup.intersect(box(-24.9, KB_PORT_Y - 8.9, 0, 40, 40, 80)).intersect(prof))
case = case.cut(ktilt(rbox(kx - 9.5, ky - 9.5, k_plate, 19, 19, 30, 2)))           # key well through the skin
case = case.cut(box(-5.8, KB_PORT_Y - 6, zpcb(KB_PORT_Y) - 1, 11.8, 12, ztop(KB_PORT_Y - 6) - 2.0 - zpcb(KB_PORT_Y) + 1))   # re-open plug pocket
# power board (40 x 30) in the strip, POWER_IN facing the back wall
PB = (50.0, 107.5)
EL_Z = FLOOR + 1.0
for dx, dy in [(2.5, 2.5), (37.5, 2.5), (2.5, 27.5), (37.5, 27.5)]:
    case = case.fuse(cyl(1.6, 1.0, PB[0] + dx, PB[1] + dy, FLOOR))
pin_x, pin_z = PB[0] + 20, EL_Z + 1.6 + 1.6
case = case.cut(cyl(1.9, 12, pin_x - 2.9, PB[1] + 29, pin_z, (0, 1, 0)).fuse(cyl(1.9, 12, pin_x + 2.9, PB[1] + 29, pin_z, (0, 1, 0)))
                .fuse(box(pin_x - 2.9, PB[1] + 29, pin_z - 1.9, 5.8, 12, 3.8)))
# XIAO + LiPo under the PCB
XI = (16.0, 64.0); LI = (40.0, 64.0)

# ---------------- power-switch access ----------------
# Air60 switches: back edge, left (★ x range); finger notch in the deck behind the frame, closed to the cavity
KB_SW = (0.0, 34.0)                      # Air60 toggles at ~6.5 and ~26.5 mm from the left end (photo)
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
for sx, ys in ((SPLITS[0], (14, 89)), (SPLITS[1], (60, 92))):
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
def on_floor(sh, y0, lift=0.0):   # flat part resting on the inclined keyboard floor (bulge)
    return sh.rotate(V(0, y0, FLOOR), V(1, y0, FLOOR), ANG).translate((0, 0, lift))
parts["kb_battery"] = on_floor(box(bat.xmin, bat.ymin - 0.8, FLOOR, bat.xlen, bat.ylen, 4), bat.ymin - 0.8, 0.2)
parts["trackpad"] = tp
wx, wy = WHL
wheel = cyl(WHL_R, WHL_W, wx - WHL_W/2, wy, wz0, (1, 0, 0))
for k in range(24):
    a = 2*np.pi*k/24
    wheel = wheel.fuse(cyl(0.6, WHL_W, wx - WHL_W/2, wy + (WHL_R - 0.3)*np.cos(a), wz0 + (WHL_R - 0.3)*np.sin(a), (1, 0, 0)))
parts["scroll_wheel"] = wheel.fuse(cyl(1.0, WHL_W + 2*BR_W, BX0, wy, wz0, (1, 0, 0)))
parts["bearing"] = cyl(BR_OD/2, BR_W, BX0, wy, wz0, (1, 0, 0)).cut(cyl(BR_OD/2 - 2.5, BR_W, BX0, wy, wz0, (1, 0, 0)))
parts["bearing_retainer"] = box(BX0, wy - BR_OD/2, BOT, BR_W, BR_OD, wz0 - BR_OD/2 - BOT)
parts["encoder"] = box(wx + WHL_W/2 + 4, wy - 6, max(wz0 - 5, FLOOR + 0.5), 6, 12, 10)      # ★ size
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
parts["wires"] = wire([(55, 108), (55, 95), (-2, 95)], wz) \
    .fuse(wire([(67, 108), (67, 82)], wz)) \
    .fuse(wire([(57, 94), (57, 98), (33, 98), (33, 82)], wz)) \
    .fuse(wire([(26, 64), (26, 101.5), (-3, 101.5), (-3, 118)], wz)) \
    .fuse(wire([(-3, 101.5), (kx, 101.5), (kx, 106)], wz)) \
    .fuse(wire([(85.3, 108), (85.3, WY), (TP_PLUG[0], WY), (TP_PLUG[0], TP_PLUG[1])], wz))
dw = None
for dy, dz in DOWELS:
    d_ = cyl(1.5, 10, SPLITS[1] - 5, dy, dz, (1, 0, 0)); dw = d_ if dw is None else dw.fuse(d_)
parts["dowels"] = dw
parts["splice_plates"] = plates[0]
for p in plates[1:]: parts["splice_plates"] = parts["splice_plates"].fuse(p)

# ---------------- checks ----------------
for k, sld in parts.items():
    if k in ("splice_plates", "wires", "feet", "bearing_retainer", "dowels"): continue
    v = case.intersect(sld).Volume()
    print(f"  clash {k:13s} {v:8.1f} mm3" + ("   <-- CHECK" if v > 1 else ""))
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
