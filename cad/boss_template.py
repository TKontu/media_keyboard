"""1:1 screw-boss check template + screw pilot-hole test coupon.

Template: thin frame with Ø4.5 holes at the 10 boss positions taken from
multimediakeyboard.step. Drop it over the bosses of the stock backplate: if all
10 bosses pass through, the modelled positions are right. Printed in two halves
(220 mm bed) joined by two dovetails.

Coupon: 5 bosses, OD 4 mm, pilot holes 1.2-1.6 mm. Drive a stock keyboard screw
into each and pick the hole that bites firmly without splitting the boss.

Run:  uv run --project ~/cad python boss_template.py
"""
from pathlib import Path
from build123d import *

OUT = Path(__file__).parent
FONT = "/usr/share/fonts/liberation/LiberationSans-Bold.ttf"

# Boss centres from the STEP tray, measured from its front-left corner (mm).
BOSSES = {
    1: (10.0, 80.7), 2: (30.0, 15.0), 3: (82.1, 91.2), 4: (115.7, 53.2),
    5: (119.7, 10.0), 6: (191.7, 53.2), 7: (194.7, 10.0), 8: (215.6, 91.2),
    9: (272.7, 15.0), 10: (288.7, 80.7),
}
LEFT, RIGHT = [1, 2, 3, 4, 5], [6, 7, 8, 9, 10]

T = 1.6          # template thickness
BAR = 4.0        # bar width
RING_OD = 8.5    # ring around each hole
HOLE = 4.5       # slips over the 4.0 mm bosses
SPLIT_X = 150.0  # no bosses between X 120 and 192
JOINT_Y = (53.2, 10.0)
CLEAR = 0.15     # dovetail clearance per side

# Bars inside each half, plus bars running to the split line.
LEFT_BARS = [(1, 2), (1, 3), (3, 4), (4, 5), (2, 5)]
RIGHT_BARS = [(6, 7), (6, 8), (8, 10), (9, 10), (7, 9)]


def bar(p, q, w=BAR):
    (x1, y1), (x2, y2) = p, q
    v = Vector(x2 - x1, y2 - y1)
    mid = ((x1 + x2) / 2, (y1 + y2) / 2)
    import math
    ang = math.degrees(math.atan2(v.Y, v.X))
    return Pos(*mid) * Rot(0, 0, ang) * Rectangle(v.length, w, mode=Mode.PRIVATE)


def dovetail(y, grow=0.0):
    # Tab on the left half pointing +X: neck 4 mm wide at SPLIT_X, head 7 mm at +6.
    neck, head, depth = 4.0 + 2 * grow, 7.0 + 2 * grow, 6.0 + grow
    return Polygon(
        (SPLIT_X - 0.01, y - neck / 2), (SPLIT_X + depth, y - head / 2),
        (SPLIT_X + depth, y + head / 2), (SPLIT_X - 0.01, y + neck / 2),
        align=None, mode=Mode.PRIVATE,
    )


def half(ids, bars, left: bool):
    with BuildSketch() as sk:
        for i in ids:
            with Locations(BOSSES[i]):
                Circle(RING_OD / 2)
        for a, b in bars:
            add(bar(BOSSES[a], BOSSES[b]))
        # spines to the joint
        for bid, y in zip((4, 5) if left else (6, 7), JOINT_Y):
            add(bar(BOSSES[bid], (SPLIT_X, y)))
        # joint pads
        for y in JOINT_Y:
            if left:
                with Locations((SPLIT_X - 5, y)):
                    Rectangle(10, 12)
                add(dovetail(y))
            else:
                with Locations((SPLIT_X + 7, y)):
                    Rectangle(14, 12)
        if not left:
            for y in JOINT_Y:
                add(dovetail(y, grow=CLEAR), mode=Mode.SUBTRACT)
        for i in ids:
            with Locations(BOSSES[i]):
                Circle(HOLE / 2, mode=Mode.SUBTRACT)
    part = extrude(sk.sketch, T)
    # Boss numbers engraved on small pads (pads overlap the rings)
    labels = [(str(i), (BOSSES[i][0], BOSSES[i][1] + RING_OD / 2 + 1.5)) for i in ids]
    try:
        with BuildSketch(Plane.XY.offset(T)) as txt:
            for s, (x, y) in labels:
                with Locations((x, y)):
                    Rectangle(7, 5)  # label pad
        part += extrude(txt.sketch, -T)
        with BuildSketch(Plane.XY.offset(T)) as txt2:
            for s, (x, y) in labels:
                with Locations((x, y)):
                    Text(s, font_size=3.5, font_path=FONT)
        part -= extrude(txt2.sketch, -0.6)
    except Exception as e:  # font missing: skip labels
        print("labels skipped:", e)
    return part


def coupon():
    holes = [1.2, 1.3, 1.4, 1.5, 1.6]
    with BuildPart() as c:
        Box(8 * len(holes) + 4, 12, 2, align=(Align.MIN, Align.MIN, Align.MIN))
        for k, d in enumerate(holes):
            with Locations((4 + 8 * k, 4, 2)):
                Cylinder(2.0, 6, align=(Align.CENTER, Align.CENTER, Align.MIN))
        for k, d in enumerate(holes):
            with Locations((4 + 8 * k, 4, 8)):
                Hole(d / 2, depth=7)
        try:
            with BuildSketch(Plane.XY.offset(2)):
                for k, d in enumerate(holes):
                    with Locations((4 + 8 * k, 9.5)):
                        Text(f"{d:.1f}", font_size=2.6, font_path=FONT)
            extrude(amount=-0.5, mode=Mode.SUBTRACT)
        except Exception as e:
            print("coupon labels skipped:", e)
    return c.part


if __name__ == "__main__":
    lt, rt, cp = half(LEFT, LEFT_BARS, True), half(RIGHT, RIGHT_BARS, False), coupon()
    for name, p in (("boss_template_left", lt), ("boss_template_right", rt),
                    ("screw_test_coupon", cp)):
        export_stl(p, str(OUT / f"{name}.stl"))
        bb = p.bounding_box()
        print(f"{name}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, "
              f"valid={p.is_valid}")
    try:
        from ocp_vscode import show
        import socket
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", 3939)) == 0:
                show(lt, rt, cp.moved(Location((0, -25, 0))))
    except Exception:
        pass
