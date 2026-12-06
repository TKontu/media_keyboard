"""Media keyboard: power + wheel/button wiring schematic, written as a native KiCad 9 .kicad_sch.

KiCad 9's Python API (pcbnew) and IPC API have no schematic interface, so this script writes the
schematic file directly in KiCad's own S-expression format. Stock symbols are copied from the installed
KiCad libraries; the XIAO, the GL850G power board and the 56 kOhm plug boards are custom symbols.
Connections are made with wire stubs + net labels / power symbols at the exact pin ends.
Check: kicad-cli sch erc electronics/media_keyboard.kicad_sch
Run:   python3 electronics/schematic.py
"""
import os, re, uuid

LIB = "/usr/share/kicad/symbols"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "media_keyboard.kicad_sch")
PROJECT = "media_keyboard"
ROOT = str(uuid.uuid4())
G = 2.54

# ---------------- tiny S-expression reader ----------------
def tokenize(s):
    return re.findall(r'"(?:[^"\\]|\\.)*"|\(|\)|[^\s()"]+', s)
def parse(tokens, i=0):
    out = []
    while i < len(tokens):
        t = tokens[i]
        if t == "(":
            sub, i = parse(tokens, i + 1); out.append(sub)
        elif t == ")":
            return out, i + 1
        else:
            out.append(t); i += 1
    return out, i
def lib_block(lib, name):
    s = open(os.path.join(LIB, lib)).read()
    i = s.index(f'(symbol "{name}"'); d = 0
    for j in range(i, len(s)):
        d += (s[j] == "(") - (s[j] == ")")
        if d == 0:
            return s[i:j + 1]
def pins_of(block):
    """{number: (x, y, angle)} of a symbol block (library coordinates, y up)."""
    tree = parse(tokenize(block))[0][0]; pins = {}
    def walk(n):
        if isinstance(n, list) and n and n[0] == "pin":
            at = next(c for c in n if isinstance(c, list) and c[0] == "at")
            num = next(c for c in n if isinstance(c, list) and c[0] == "number")[1].strip('"')
            pins[num] = (float(at[1]), float(at[2]), int(float(at[3])))
        elif isinstance(n, list):
            for c in n: walk(c)
    walk(tree); return pins

# ---------------- custom symbols ----------------
def custom(name, ref, value, w, h, left, right, top=(), bottom=(), desc=""):
    """Box symbol, 2.54 grid. left/right/top/bottom: [(number, name, type)], listed top->bottom / left->right."""
    pins = []
    def side(lst, x0, y0, dx, dy, ang):
        for k, p in enumerate(lst):
            if p is None: continue
            num, nm, typ = p
            pins.append(f'(pin {typ} line (at {x0 + k*dx:.2f} {y0 + k*dy:.2f} {ang}) (length 2.54) '
                        f'(name "{nm}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))')
    side(left, -w/2 - G, h/2 - G, 0, -G, 0)
    side(right, w/2 + G, h/2 - G, 0, -G, 180)
    side(top, -w/2 + G, h/2 + G, G, 0, 270)
    side(bottom, -w/2 + G, -h/2 - G, G, 0, 90)
    return f'''(symbol "MK:{name}" (pin_numbers (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
  (property "Reference" "{ref}" (at 0 {h/2 + 1.6:.2f} 0) (effects (font (size 1.27 1.27))))
  (property "Value" "{value}" (at 0 {-h/2 - 1.6:.2f} 0) (effects (font (size 1.27 1.27))))
  (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Description" "{desc}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (symbol "{name}_0_1" (rectangle (start {-w/2:.2f} {h/2:.2f}) (end {w/2:.2f} {-h/2:.2f}) (stroke (width 0.254) (type default)) (fill (type background))))
  (symbol "{name}_1_1" {" ".join(pins)}))'''

CUSTOM = {
    # XIAO edge pins: D0..D6 = 1..7, D7..D10 = 8..11, 3V3 = 12, GND = 13, 5V = 14; BAT+/BAT- = underside pads
    "XIAO_nRF52840_Plus": custom("XIAO_nRF52840_Plus", "U", "XIAO nRF52840 Plus", 20.32, 22.86,
        left=[("14", "5V", "passive"), None, ("BAT+", "BAT+", "passive"), ("BAT-", "BAT-", "passive"), None, None, None, None, ("13", "GND", "passive")],
        right=[("1", "D0", "bidirectional"), ("2", "D1", "bidirectional"), ("3", "D2", "bidirectional")],
        desc="Seeed XIAO nRF52840 Plus, ZMK; built-in LiPo charger"),
    "GL850G_power_board": custom("GL850G_power_board", "U", "GL850G USB-C board (power splitter)", 20.32, 10.16,
        left=[], right=[("5V", "5V", "power_out"), None, ("GND", "GND", "power_out")],
        desc="POWER_IN USB-C (5.1k CC on board) from a 5 V >= 2 A charger; USBIN unused; 5 V tapped at the board"),
    "USB_C_plug_4P_56k": custom("USB_C_plug_4P_56k", "J", "USB-C male 4P, 56k", 10.16, 5.08,
        left=[("1", "VBUS", "passive"), ("2", "GND", "passive")], right=[],
        desc="Vertical USB-C patch-board plug, 4P, 56k CC->VBUS on board (default USB power)"),
}
STOCK = {"Device:D_Schottky": ("Device.kicad_sym", "D_Schottky"), "Device:Battery_Cell": ("Device.kicad_sym", "Battery_Cell"),
         "Device:RotaryEncoder": ("Device.kicad_sym", "RotaryEncoder"), "Switch:SW_Push": ("Switch.kicad_sym", "SW_Push"),
         "Switch:SW_SPDT": ("Switch.kicad_sym", "SW_SPDT"), "power:+5V": ("power.kicad_sym", "+5V"),
         "power:GND": ("power.kicad_sym", "GND"), "power:PWR_FLAG": ("power.kicad_sym", "PWR_FLAG")}
LIBSYM, PINS = {}, {}
for lid, (lib, name) in STOCK.items():
    b = lib_block(lib, name); PINS[lid] = pins_of(b)
    LIBSYM[lid] = b.replace(f'(symbol "{name}"', f'(symbol "{lid}"', 1)
for name, b in CUSTOM.items():
    lid = f"MK:{name}"; LIBSYM[lid] = b; PINS[lid] = pins_of(b)

# ---------------- placement ----------------
items, used = [], set()
U = lambda: str(uuid.uuid4())
def snap(v): return round(v / 1.27) * 1.27
ROT = {}
def sym(lid, ref, value, x, y, fp="", rot=0, side=False, vtop=False):
    used.add(lid); x, y = snap(x), snap(y)
    ps = PINS[lid].values()
    vert_only = all(a in (90, 270) for _, _, a in ps)
    ext = max([abs(py) for _, py, _ in ps] + [2.54]) + (0 if vert_only else 2.54)
    if vert_only:   # fields to the right
        (rx, ry, vx, vy, jt) = (x + 3.81, y - 1.27, x + 3.81, y + 1.27, " (justify left)")
    else:
        (rx, ry, vx, vy, jt) = (x, y - ext - 1.27, x, y + ext + 1.27, "")
    if lid == "power:+5V": (vx, vy, jt) = (x, y - 3.81, "")
    if lid == "power:GND": (vx, vy, jt) = (x, y + 4.45, "")
    if vtop: (ry, vy) = (y - ext - 4.45, y - ext - 1.27)
    if side:        # value to the right of a box symbol
        bx = max(abs(px) for px, _, _ in ps) - 2.54 + 1.27   # box half width (2.54 pins) + gap
        (vx, vy, jt) = (x + bx, y, " (justify left)")
    pins = "".join(f'(pin "{n}" (uuid "{U()}"))' for n in PINS[lid])
    hide = " (hide yes)" if ref.startswith("#") else ""
    items.append(f'''(symbol (lib_id "{lid}") (at {x:.2f} {y:.2f} {rot}) (unit 1) (exclude_from_sim no) (in_bom {"no" if hide else "yes"}) (on_board {"no" if hide else "yes"}) (dnp no) (uuid "{U()}")
  (property "Reference" "{ref}" (at {rx:.2f} {ry:.2f} 0) (effects (font (size 1.27 1.27)){jt}{hide}))
  (property "Value" "{value}" (at {vx:.2f} {vy:.2f} 0) (effects (font (size 1.27 1.27)){jt}{hide if ref.startswith("#") and lid != "power:+5V" and lid != "power:GND" else ""}))
  (property "Footprint" "{fp}" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Datasheet" "" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
  {pins}
  (instances (project "{PROJECT}" (path "/{ROOT}" (reference "{ref}") (unit 1)))))''')
    ROT[(lid, x, y)] = rot
    return (lid, x, y)
OUTV = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}   # pin angle -> outward direction (schematic, y down)
def end(s, num):
    lid, x, y = s; px, py, a = PINS[lid][num]
    if ROT.get(s, 0) == 180: px, py, a = -px, -py, (a + 180) % 360
    return x + px, y - py, OUTV[a]
def wire(a, b):
    items.append(f'(wire (pts (xy {a[0]:.2f} {a[1]:.2f}) (xy {b[0]:.2f} {b[1]:.2f})) (stroke (width 0) (type default)) (uuid "{U()}"))')
pwr_n = [0]
def net(s, num, name, stub=2 * G):
    """wire stub out of the pin + net label (or a power symbol for +5V / GND)."""
    x, y, (dx, dy) = end(s, num); ex, ey = x + dx*stub, y + dy*stub
    wire((x, y), (ex, ey))
    if name in ("+5V", "GND") and dx != 0:
        vy = G if name == "GND" else -G
        wire((ex, ey), (ex, ey + vy)); ey += vy
    if name in ("+5V", "GND"):
        pwr_n[0] += 1; ps_ = sym(f"power:{name}", f"#PWR{pwr_n[0]:02d}", name, ex, ey)
        if name == "GND" and dy < 0: pass
    else:
        ang = {(-1, 0): 180, (1, 0): 0, (0, 1): 270, (0, -1): 90}[(dx, dy)]
        just = "right" if ang == 180 else "left"
        items.append(f'(label "{name}" (at {ex:.2f} {ey:.2f} {ang}) (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid "{U()}"))')
def nc(s, num):
    x, y, _ = end(s, num); items.append(f'(no_connect (at {x:.2f} {y:.2f}) (uuid "{U()}"))')
def text(t, x, y, size=1.27):
    t = t.replace('"', '\\"').replace("\n", "\\n")
    items.append(f'(text "{t}" (exclude_from_sim no) (at {x:.2f} {y:.2f} 0) (effects (font (size {size} {size})) (justify left top)) (uuid "{U()}"))')

# power: board -> keyboard, trackpad (56k plug boards) and the XIAO (via Schottky)
U1 = sym("MK:GL850G_power_board", "U1", "GL850G USB-C board (power splitter)", 50.8, 50.8)
net(U1, "5V", "+5V", stub=4*G); net(U1, "GND", "GND", stub=4*G)
J1 = sym("MK:USB_C_plug_4P_56k", "J1", "USB-C plug 56k -> Air60", 50.8, 81.28, side=True)
net(J1, "1", "+5V"); net(J1, "2", "GND")
J2 = sym("MK:USB_C_plug_4P_56k", "J2", "USB-C plug 56k -> Magic Trackpad 2", 50.8, 101.6, side=True)
net(J2, "1", "+5V"); net(J2, "2", "GND")
D1 = sym("Device:D_Schottky", "D1", "SS14", 104.14, 50.8, rot=180)
net(D1, "2", "+5V"); net(D1, "1", "XIAO_5V")
# XIAO + battery + storage switch
U2 = sym("MK:XIAO_nRF52840_Plus", "U2", "XIAO nRF52840 Plus", 167.64, 81.28)
net(U2, "14", "XIAO_5V"); net(U2, "13", "GND")
net(U2, "BAT+", "BAT_SW"); net(U2, "BAT-", "BAT-")
SW1 = sym("Switch:SW_SPDT", "SW1", "SS12D00 (battery on/off, optional)", 129.54, 114.3)
net(SW1, "2", "BAT+"); net(SW1, "1", "BAT_SW"); nc(SW1, "3")
BT1 = sym("Device:Battery_Cell", "BT1", "LP403035 3.7 V 400 mAh", 91.44, 124.46)
net(BT1, "1", "BAT+"); net(BT1, "2", "BAT-")
# scroll wheel encoder + top-left key
ENC = sym("Device:RotaryEncoder", "SW2", "Scroll wheel encoder (mouse, 3-pin)", 228.6, 71.12)
net(ENC, "A", "ENC_A"); net(ENC, "B", "ENC_B"); net(ENC, "C", "GND", stub=6*G)
KEY = sym("Switch:SW_Push", "SW3", "NuPhy low-profile switch (top-left key)", 228.6, 101.6, vtop=True)
net(KEY, "1", "KEY"); net(KEY, "2", "GND")
net(U2, "1", "ENC_A"); net(U2, "2", "ENC_B"); net(U2, "3", "KEY")
# XIAO_5V is driven through the diode only: flag it for ERC
x, y, (dx, dy) = end(D1, "1"); x, y = x + dx*2*G - 2*G, y + dy*2*G; used.add("power:PWR_FLAG")
items.append(f'''(symbol (lib_id "power:PWR_FLAG") (at {x + 2*G:.2f} {y:.2f} 0) (unit 1) (exclude_from_sim no) (in_bom no) (on_board no) (dnp no) (uuid "{U()}")
  (property "Reference" "#FLG01" (at {x + 2*G:.2f} {y - 3:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Value" "PWR_FLAG" (at {x + 2*G:.2f} {y - 4:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (pin "1" (uuid "{U()}"))
  (instances (project "{PROJECT}" (path "/{ROOT}" (reference "#FLG01") (unit 1)))))''')

text("POWER (5 V bus, BLE only, no USB data)\n"
     "U1 POWER_IN USB-C in the back edge <- 5 V >= 2 A charger. USBIN unused.\n"
     "J1/J2: vertical USB-C patch-board plugs, 56k CC->VBUS on board, wired to the 5 V bus.\n"
     "D1 SS14: blocks back-feed into the 5 V bus when the XIAO is on its own USB-C (flashing).", 20.32, 132.08)
text("XIAO (ZMK, BLE HID mouse)\n"
     "D0/D1 = encoder A/B, D2 = key; internal pull-ups, common to GND.\n"
     "Battery on the BAT+/BAT- underside pads; built-in charger (50/100 mA).\n"
     "Sleep: idle 30 s, deep sleep 2 min; the key wakes it.", 160.02, 132.08)
text("Media keyboard: power and wheel/button wiring", 20.32, 20.32, 2.0)

# ---------------- write ----------------
lib = "\n".join(LIBSYM[l] for l in sorted(used))
doc = f'''(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{ROOT}") (paper "A4")
(title_block (title "Media keyboard: power and wheel/button wiring") (date "2026-12-06") (rev "g"))
(lib_symbols
{lib}
)
{chr(10).join(items)}
(sheet_instances (path "/" (page "1")))
(embedded_fonts no)
)
'''
open(OUT, "w").write(doc)
# project + library table so the custom symbols resolve (MK library)
mk = "\n".join(b.replace('(symbol "MK:', '(symbol "', 1) for b in CUSTOM.values())
open(os.path.join(HERE, "MK.kicad_sym"), "w").write(f'(kicad_symbol_lib (version 20241209) (generator "media_keyboard") (generator_version "9.0")\n{mk}\n)\n')
open(os.path.join(HERE, "sym-lib-table"), "w").write('(sym_lib_table (version 7)\n  (lib (name "MK") (type "KiCad") (uri "${KIPRJMOD}/MK.kicad_sym") (options "") (descr "media keyboard custom symbols"))\n)\n')
pro = os.path.join(HERE, PROJECT + ".kicad_pro")
if not os.path.exists(pro):
    open(pro, "w").write('{"meta": {"filename": "%s.kicad_pro", "version": 1}}\n' % PROJECT)
print("wrote", OUT)
