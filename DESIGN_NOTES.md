# Multimedia Keyboard – design notes

_Started 2026-11-21_

## Goal
A new 3D-printed backplate/case that holds:
- **NuPhy Air60** keyboard (PCB marked `F1 PRO-BT940-W-V1.0 2023-11-02`)
- **Apple Magic Trackpad 2**, mounted to the right of the keyboard
- **Scroll wheel** (salvaged mouse wheel and encoder) and a **click button** in the keyboard's **top-left corner**
- Everything wired through a **salvaged USB hub board**, with one cable to the computer

## Power
| Device | Power source |
|---|---|
| NuPhy Air60 | Own internal battery, charges through the hub |
| Magic Trackpad 2 | Own internal battery, charges through the hub |
| Seeed XIAO nRF52840 Plus (runs the wheel and button) | LP403035 400 mAh battery on the XIAO's BAT pads; built-in charger via XIAO USB-C → hub |

Confirmed: all of them charge through the hub.

## Printing constraint
- Printer: **Ender 5 S1, 220 × 220 mm bed.** Keep each part under ~210 mm.
- The whole assembly is about 480 × 145 mm, so it must be split.

## Proposed layout (draft)
| Part | Contents | Approx. size |
|---|---|---|
| 1. Left keyboard half | Left half of keyboard, scroll wheel and button in top-left corner, XIAO + 400 mAh battery right next to the wheel | ~150 × 145 mm |
| 2. Right keyboard half | Right half of keyboard, USB hub | ~150 × 110 mm |
| 3. Trackpad dock | Magic Trackpad 2 pocket and its cable exit | ~170 × 125 mm |

- Joints: interlocking tabs and **M3 screws into heat-set inserts**
- A wire channel runs underneath, connecting the parts
- Wiring: keyboard USB-C, trackpad cable and XIAO USB-C go to the hub; the hub's upstream cable goes to the computer

## Existing reference model: `multimediakeyboard.step`
Exported 2026-11-21 (originally from SolidWorks/Fusion). It has 36 solids:

| Part | Size (mm) | Notes |
|---|---|---|
| Keyboard tray | 297.0 × 107.0 × 11.7 | Rounded corners, raised edge, 10 internal posts |
| Magic Trackpad 2 | 160.0 × 115.0 × 11.1 | From `magic_trackpad-2_01.STEP` |
| Back piece | 325.8 × 45.8 × 10.5 | Tapers from ~46 mm (left) to ~9 mm (at trackpad); sticks out ~25 mm left of the keyboard. Natural place for the wheel and button. No features yet |
| Block A | 120 × 40 × 4 | Battery placeholder? |
| Block B | 48 × 30 × 5 | Battery placeholder? |
| Raspberry Pi Pico | 52.3 × 21 × 12.7 | From `PICO_PinsDown.STEP`, back right of tray |
| TP4056 USB-C charger | 29.3 × 17.4 × 4.1 | Left edge, USB-C facing out |
| Posts | Ø4.2 × 4.7 | 10 locations; **each one is in the file twice** (20 solids) |

### Keyboard mounting posts (from STEP)
Measured from the tray's front-left corner (X right, Y toward the back). Each post is a solid Ø4.2 × 4.7 mm cylinder standing on the tray's inner floor (z = 0) and has **no screw hole yet**.

| # | X (mm) | Y (mm) |
|---|---|---|
| 1 | 10.00 | 80.70 |
| 2 | 30.00 | 15.00 |
| 3 | 82.10 | 91.20 |
| 4 | 115.70 | 53.20 |
| 5 | 119.70 | 10.00 |
| 6 | 191.70 | 53.20 |
| 7 | 194.70 | 10.00 |
| 8 | 215.60 | 91.20 |
| 9 | 272.70 | 15.00 |
| 10 | 288.70 | 80.70 |

The pattern isn't symmetric, which suggests it was measured from a real board.

**Known issues:**
- The duplicated posts must be removed before combining parts into one printable body.
- The tray and back piece are too long for the bed and must be split.

## Findings from component photo (`photo_components_2026-11-21.jpg`)
Scale was set from the keyboard (≈291 × 107 mm) and checked against the trackpad width (113 mm measured vs 114.9 mm real), so sizes are **±2–3 mm**. Caliper-check anything critical.

| Part | What the photo shows | Size (approx.) |
|---|---|---|
| Keyboard | Air60 in a white case, switches installed, no keycaps. **USB-C enters the left end face, near the back edge** (right-angle plug) | ~291 × 107 mm |
| USB hub board | Salvaged USB-C dongle hub: inductor marked 4R7 (likely USB-PD circuitry); **3× USB-A on one long side** (tall black stack), what looks like **HDMI on one end**, upstream cable at the other end, a small USB-C on the same long side (PD input?) | **~32 × 101 mm**, height set by the USB-A stack (~8–10 mm with PCB) |
| Pico | Raspberry Pi **Pico W** (RF shield visible), **micro-USB** | 51 × 21 mm (same footprint as the STEP model) |
| Pico battery | **Akyga AKY0386, LP403035, 3.7 V 400 mAh LiPo**, i.e. **4.0 × 30 × 35 mm** (from the part code) plus protection PCB and leads. Has a JST-style connector inline | 4 × 30 × 35 mm |
| Charger | TP4056 module, USB-C, blue | ~26 × 17 mm (matches the STEP model) |
| Scroll wheel | Purple knurled wheel with a **standard 3-pin mouse encoder** (2 mounting tabs, D-shaft in the middle) | Wheel **Ø ~25 mm**; encoder ~12–13 mm wide |
| Trackpad | Magic Trackpad 2, black cable with a **silver right-angle plug at the back edge, near the keyboard end**; a separate white USB-C cable is also in the photo | 160 × 114.9 mm |
| Click button | **Not in the photo** | – |

### Stock backplate (`photo_stock_backplate_2026-11-21.jpg`)
Translucent stock NuPhy Air60 bottom case, photographed from the inside. Measured ~297 × 106 mm.
- **10 screw bosses. All 10 match the STEP posts within ~3 mm** (photo accuracy), so the STEP tray is a model of this part and its post positions can be trusted.
- **Battery pocket in the middle:** ~40 × 152 mm, recessed, centred at X ≈ 147 mm, toward the back. Two of the screw bosses (#3, #8) are inside it. **STEP Block A (120 × 40 × 4) = the keyboard battery** sitting in this pocket.
- So **STEP Block B (48 × 30 × 5) = Pico battery placeholder.** The real battery is LP403035 = 4 × 30 × 35, so Block B can shrink.
- **Two pink pads at the back edge** (both ends): fold-out feet/kickstands. **Green strips at the front edge**: rubber feet.
- **Snap tabs along the back wall** (rows of small notches): the top case clips on there, in addition to the screws.
- To be checked: post height and inner hole diameter (self-tapping screw size), floor thickness, wall height, how the snap tabs engage.

### Design consequences
- **Top-left corner conflict:** the keyboard's USB-C cable leaves from the same corner where the wheel and button go. The wheel's module must sit **behind/above the plug**, or the cable must turn down into a channel under the tray. Need the port's exact position (see checklist).
- **The hub sets the height:** the USB-A stack is the tallest part. Best place is the back strip or under the trackpad dock. 101 mm long fits a single print piece.
- **Too much cable:** the current cables are long. Plan on **short right-angle cables (5–15 cm)** or a channel with slack space under the tray.
- **Wheel orientation:** for normal scrolling the wheel's axle runs **left–right**, and the wheel sticks out of a slot in the top surface by ~5–8 mm.
- ~~**Pico power:**~~ _Superseded 2026-11-21: XIAO nRF52840 Plus purchased. Kept for reference:_ Pico is powered from the **TP4056 board**: battery → TP4056 → OUT+/OUT− → Pico **VSYS / GND**. The TP4056's USB-C input is plugged into the hub for charging.
  - The Pico's own micro-USB is then **not connected**, so it talks to the computer over **Bluetooth (Pico W BLE HID mouse)**. Confirmed 2026-11-21.
  - **Lower the TP4056 charge current.** The stock module charges at **1 A** (R_PROG = 1.2 kΩ), too high for a 400 mAh cell. Replace R_PROG with **3 kΩ (~400 mA)** or **5 kΩ (~250 mA, gentler)**.
  - Use the TP4056 variant **with protection** (DW01 + FS8205, separate B+/B− and OUT+/OUT− pads). The battery also has its own protection PCB.
  - **Battery life:** a Pico W with BLE active draws ~30–50 mA, so 400 mAh lasts only **~8–12 h** without the hub connected. Add a **power slide switch** between TP4056 OUT+ and VSYS (needs a cutout in the case), and/or use light sleep in firmware when the wheel is idle.
  - Hub ports used: keyboard, trackpad, TP4056 charging = **3 USB-A → USB-C cables**.
  - Load during charging: the Pico W draws ~30–50 mA in BLE. That's fine with 250–400 mA charge current; charge termination just ends slightly late.

## Charging distribution (proposed 2026-11-21)
All three devices are used over **BLE only**, so only 5 V power is needed, no USB data.

**Candidate board (user has it): small USB-C hub, `photo_usbc_hub_GL850G_2026-11-21.jpg`**
- Genesys **GL850G** (USB 2.0 hub chip), silkscreen `USB_V10`
- Connectors, all USB-C:
  - one side: **USBIN** (upstream data) and **POWER_IN** (separate power input)
  - other side: **OUT1–OUT3**
- LEDs: VCC, PG (power good). **Measured: 40 mm** along the port rows × **32 mm** across, measured to the USB-C port faces. The **bare PCB is 30 mm** in that 32 mm direction, so the ports overhang ~1 mm each side. Height still to measure (~5 mm est.).
- **Use it as a power splitter: feed only POWER_IN from a USB-C charger, leave USBIN unconnected.**
  - No host means no data, so all devices stay in BLE mode. ZMK on the XIAO keeps using BLE.
  - Devices plug in with standard short **right-angle USB-C cables**; no cable cutting.
- Replaces the large salvaged hub (~32 × 101 mm with HDMI + 3× USB-A); that one is no longer needed.

**Plug arrangement (tested 2026-11-21):** port pitch ≈ 13.5 mm. Two side-angled plugs bent the same way collide, because the bent barrel runs over the neighbouring port.
- **OUT3: keyboard**, right-angle plug, cable bends one way along the board edge
- **OUT1: trackpad**, right-angle plug, flipped so its cable bends the opposite way
- **OUT2: left empty.** XIAO powered by **2 wires (5V, GND)** from the board's 5 V instead
- Right-angle plug: **connector housing 8 mm thick** (caliper), ~24 mm long + ~8 mm strain relief (length is a photo estimate)
- **Board envelope in the case:** ~**90 mm** along the port edge (40 board + ~25 per side for barrels) × ~**42 mm** across (32 board + 8 barrel + clearance) × ~**9 mm** tall
  - The **POWER_IN side faces the case's outer (back) wall**, so the charger plugs in from outside; OUTs face inward.
  - Suggested spot: back strip at the top-left (~46 mm deep there). The keyboard cable runs left to the keyboard port; the trackpad cable runs right along the back channel.

**Bench test before designing around it** (USB power meter on the input if available):
1. With a multimeter:
   - **POWER_IN** CC1/CC2 → GND should read ~**5.1 kΩ** (otherwise a USB-C charger won't turn on 5 V)
   - **OUT1–3** CC → VBUS should read **56 kΩ / 22 kΩ / 10 kΩ** (Rp). Without Rp, USB-C devices may refuse to charge; fix by adding 56 kΩ CC → VBUS per port.
2. Charger → POWER_IN only. VCC/PG LEDs should come on, and OUT1–3 should have 5 V.
3. Plug in NuPhy, trackpad and XIAO one at a time and check each one charges.
4. Check total current with all three charging (expect ≤ ~1.5 A; use a ≥ 2 A charger).
5. Confirm the NuPhy and trackpad stay connected over BT while charging.

Notes:
- No per-port fuses on this board. Acceptable; optionally add a ~2 A polyfuse on the input.
- Without a host, devices may limit themselves to ~500 mA charging (no charger-type signalling on D+/D−). That only means slower charging.
- **Case space:** inputs on one side, outputs on the other. Plugs plus right-angle bends add ~20–25 mm per side.
  - **POWER_IN must face the outside of the case.**
  - Suggested place: the back strip / top-left area near the XIAO and keyboard port. The trackpad cable then runs in the channel to the right.

**Cables:** all three devices are USB-C. Two ways to make them:
- **Ready-made:** USB-C ↔ USB-C **FPC ribbon cables** with angled ends (search `USB C FPC ribbon cable 90 degree`). Lengths: NuPhy 5–10 cm, XIAO 5 cm, trackpad 30–35 cm.
- **DIY, power only:** cut a short **USB-A → USB-C** cable and keep the C end. That end has the 56 kΩ Rp built in, so the device will charge. Solder red → 5 V and black → GND.
  - **Don't cut C-to-C cables** without adding 56 kΩ VBUS → CC.
  - Wire: 24 AWG silicone for the trackpad run, 26 AWG for the short ones.
- **Later option:** a custom passive PCB:
  - USB-C input with 5.1 kΩ Rd, polyfuses, 3 outputs as pads or JST connectors
  - optional tiny right-angle plug "paddle" PCBs with 6-pin power-only USB-C plugs + 56 kΩ
  - KiCad → JLCPCB/PCBWay with LCSC parts, assembled

**Cut cable stubs** (`photo_cables_2026-11-21.jpg`): the user has cut right-angle C-C and A-C cables, plus 2 uncut right-angle C-C cables. To identify which stub needs a resistor:
- **Count the wires in the stub.**
  - **4 wires** (red VBUS, black GND, white D−, green D+), from an A-C cable: the **56 kΩ Rp is inside the C plug**. Use as-is: red → 5 V, black → GND.
  - **5th wire** (often yellow/blue = **CC**), from a C-C cable: **no resistor**. Add **56 kΩ between red (VBUS) and the CC wire**, then insulate it with heat-shrink. White/green can be cut back.
- **Multimeter check** (on an A-C stub): ohms between the red wire and the plug's **CC contact** (A5: contact 5 of 12 on one side of the plug tongue, next to VBUS at contact 4) should read **~56 kΩ**. Use a needle probe; it's fiddly.
- **Functional check:** feed the stub 5 V (bench supply, or a USB breakout from a charger) and plug in the NuPhy. It should start charging.
- 56 kΩ = "default USB power" (≤ 500–900 mA per device); keep it with a shared 2 A supply. Any 1/8 W resistor works.

**Alternative if the bench test fails:** a USB-C 5 V power-only breakout (5.1 kΩ CC) feeding a 5 V bus. Each branch gets a polyfuse; the devices get cut cables with the device-end plug kept; the XIAO is fed on its 5V/GND pins.

## Shopping list (2026-11-21)
**Have:** NuPhy Air60, Magic Trackpad (USB-C), GL850G USB-C board, LP403035 400 mAh battery, scroll wheel + encoder, right-angle C-C cables + cut stubs. **Arrived 2026-12-05:** XIAO nRF52840 Plus, 56 kΩ USB-C male plugs, Schottky diodes.

| Item | For | Notes |
|---|---|---|
| USB-C male 4P plugs **5.1 kΩ (OTG)** | Cable ends into the charging board | **Only if** the OUT-port test shows 0 V with a cut A-C stub (the outputs only switch on 5 V when a device is detected) |
| USB-C male plugs **56 kΩ** ("male TYPE-C" option) | Cable ends into keyboard/trackpad | **Arrived 2026-12-05.** Verify the 56 kΩ |
| Schottky diode SS14 / 1N5817 (×5) | 5 V line to the XIAO | **Arrived 2026-12-05.** Back-feed protection when flashing |
| Silicone wire 26 AWG red + black | 5 V / GND runs | ~2 m each |
| Silicone wire 28–30 AWG, 3 colours | Encoder A/B, button | ~1 m |
| Heat-shrink assortment (2–12 mm) | Joints, plug bodies | |
| **Mouse microswitch** (e.g. Omron D2F-01F or Kailh GM 8.0) | Click button | Or salvage from an old mouse |
| Mini slide switch (SS12D00 or MSK12C02) | Battery on/off | Storage |
| JST-PH 2.0 pigtail (matching the battery plug, **check polarity**) | Battery ↔ XIAO | So the battery can be unplugged |
| **M3 heat-set inserts** (~M3 × 4 × 5 mm) ×10–12 + **M3 × 8 button-head screws** | Joining the 3 printed parts | |
| Rubber bumpers (self-adhesive, 8–10 mm) ×8 | Feet | Or print TPU feet |
| PETG filament | Case | ~300–400 g |
| USB-C power meter (inline) | Current measurements | ~€10, also checks charging |
| Kapton tape, hot glue, flux | Securing wires and pads | |

**Everything else on the list is already on hand** (user, 2026-11-21).

**Maybe:** a short steel pin (2–3 mm) for the wheel's free axle end, depending on how the wheel is built. Reuse the 10 stock keyboard screws. A USB-C charger 5 V ≥ 2 A (probably already owned).

## Test prints (cad/)
- `cad/boss_template.py` generates:
  - **`boss_template_left.stl` / `boss_template_right.stl`**: 1.6 mm frame with Ø4.5 holes at the 10 STEP boss positions, numbered. The halves (150 / 143 mm) join with 2 dovetails at X = 150. **Check:** drop it over the stock backplate's bosses; all 10 should pass through without forcing.
  - **`screw_test_coupon.stl`**: 5 bosses, OD 4 mm, pilot holes 1.2 / 1.3 / 1.4 / 1.5 / 1.6 mm. **Check:** drive a stock screw into each and pick the one that bites firmly without cracking the boss.
- Print: PETG, 0.2 mm layers, flat on the bed, no supports. Same material as the final case, so the hole test transfers.

## Measurements needed
Calipers are best. Photos are also fine: take them straight down, with the part on grid paper or next to a ruler, and save them in this folder.

### 1. NuPhy Air60
- [ ] Is the new backplate **replacing the stock bottom case** (PCB, plate and battery move in) or does the **whole keyboard sit in a pocket**?
- [ ] PCB/plate assembly outer size (L × W × H): ______
- [x] Mounting screw positions: **already modelled** as 10 posts in the STEP (see table below)
- [x] Positions confirmed against the stock backplate photo (within ~3 mm). A 1:1 test template is still worth printing for exact fit
- [x] Screw boss: **OD 4.0 mm, pilot hole ~1.0 mm** (self-tapping screw) (2026-11-21)
- **Datum: the plane through the boss tops (= PCB bottom).** The stock backplate's underside is inclined (typing angle), so the table can't be the reference. Lay a straightedge (steel ruler) across two bosses and measure from it with the caliper depth rod.
- [ ] Check that all boss tops are in one plane (straightedge rests on 3–4 bosses without rocking): ______
- [ ] Inner floor depth below the boss-top plane, **at the front and at the back** (the floor may follow the incline): front ______ back ______ (STEP model: 4.7 mm, flat)
- [ ] Outer thickness at the **front edge** and the **back edge** (outer bottom → boss-top plane; gives the typing angle): front ______ back ______
- [ ] Wall top / snap edge relative to the boss-top plane (above +, below −), roughly: ______
- [ ] How the top case meets the backplate: snap tabs only on the back wall, or all around? Can the new part rely on the 10 screws alone? ______
- [ ] Stock screw: thread outer diameter and length: ______
- [ ] Keyboard assembly: tallest part on the PCB underside (battery, connectors) measured from the PCB bottom: ______
- [ ] Keep the snap tabs along the back wall, or screws only? ______
- [ ] Screw size of the stock screws (M2? length?) and PCB hole diameter: ______
- [ ] USB-C port position (distance from left edge) and height above the PCB bottom: ______
- [ ] Battery size (L × W × H) and where it sits: ______
- [ ] Total keyboard height incl. keycaps: ______

### 2. USB hub board
- [ ] Board size (L × W × H incl. connectors): ______
- [ ] Number of downstream ports needed: 3 (keyboard, trackpad, Pico)
- [ ] Which side each port / connector is on (photo)
- [ ] Plug into connectors or solder wires straight to the pads? ______
- [ ] Upstream cable: type and where it exits the case: ______

### 3. Scroll wheel (salvaged mouse wheel and encoder)
- [ ] Wheel diameter and width: ______
- [ ] Axle length and diameter: ______
- [ ] Encoder body size (L × W × H) and how the axle sits in it: ______
- [ ] Encoder pins: count, pitch, and whether they're for through-hole mounting: ______
- [ ] Side-view photo with a ruler

### 4. Click button
- [ ] Type (salvaged mouse microswitch? e.g. Omron D2F ≈ 12.8 × 5.8 × 6.5): ______
- [ ] Body size and actuator height: ______
- [ ] Separate cap or uses the case as a lever? ______

### 5. Pico battery
- [ ] Type (LiPo pouch / 18650) and size: ______
- [ ] Which placeholder in the STEP does it correspond to (A 120×40×4 or B 48×30×5)? ______

### 6. Magic Trackpad 2
- [x] **USB-C version** (confirmed 2026-11-21). All three devices now charge over USB-C.
- [x] Port: **back edge, about the middle** (~76 mm from the keyboard-side end, by photo; Apple centres it, so treat as **80 mm = centre**). In the photo a right-angle USB-C plug sticks out **~10 mm** from the back edge, with the cable running along the back edge toward the keyboard.
  - Case: notch in the trackpad dock's back wall at the centre, then a plug pocket (~12 mm wide) and a cable channel along the back to the keyboard section.

## Wheel & button controller (decided 2026-11-21)
**Seeed XIAO nRF52840 Plus (no headers, purchased), BLE HID mouse.** Replaces the Pico W + TP4056.
- Board: 21 × 17.8 mm, USB-C, nRF52840, 2 MB QSPI flash, RGB LED, **built-in LiPo charger** (50 mA default / 100 mA selectable, a safe rate for 400 mAh). The Plus has extra pads on the underside; leave them unused.
- Battery: **LP403035 400 mAh**, soldered to the **BAT+ / BAT− pads on the underside** with thin short wires (the extra Plus pads are close by). Optional slide switch on BAT+ for storage.
- Charging: XIAO USB-C → hub.
  - While on the hub the XIAO also works as a USB HID mouse (ZMK sends over USB and doesn't sleep). Unplugged, it uses BLE and the timeouts apply.
- Wiring (edge pins D0–D10): encoder A/B → 2 pins, encoder common → GND; button → 1 pin + GND. Internal pull-ups.
- Firmware: **ZMK** (encoder → scroll, button → mouse click), or plain Zephyr.
  - Zephyr has a dedicated board target **`xiao_nrf52840_plus`**. ZMK lists only `xiao_ble` (the plain XIAO nRF52840); Plus support in ZMK is unconfirmed.
  - The edge pins match the plain board, so **fallback: build as `xiao_ble`**.
- Bench check when it arrives: real active/idle/sleep current with a USB power meter.

### Battery requirement (set 2026-11-21)
**≥ 8 h of active scrolling + several days idle on one charge.** Usable capacity of the 400 mAh cell ≈ 360 mAh.

| Option | Active (8 h) | Idle (3 days = 72 h) | Total | Meets target? |
|---|---|---|---|---|
| Pico W, tuned (48 MHz, BLE power-save), idle = dormant | ~25–40 mA → 200–320 mAh | ~1 mA → 72 mAh | 270–390 mAh | **Borderline**; the first input after idle takes 1–2 s to reconnect and is lost |
| Pico W, idle = stays connected (instant response) | 200–320 mAh | ~10–20 mA → 720–1440 mAh | >900 mAh | **No** |
| Pico W + **~1200 mAh LiPo** (e.g. LP603450, 6 × 34 × 50 mm), dormant idle | 200–320 mAh | 72 mAh | 270–390 of ~1080 usable | **Yes**; larger pocket needed |
| **nRF52840 board** (e.g. Seeed XIAO nRF52840) + existing 400 mAh | ~1 mA → ~8 mAh | stays connected ~0.1–0.3 mA → 7–22 mAh | ~15–30 mAh | **Yes, by far**: weeks per charge, instant response |

The XIAO nRF52840 is 21 × 17.5 mm and **has a LiPo charger + USB-C on board**, so it would replace both the Pico W and the TP4056. Firmware: ZMK (supports encoder → scroll and mouse buttons over BLE) or a small Zephyr/Arduino sketch.

**Decision (2026-11-21): XIAO nRF52840 Plus, purchased** (no headers). The Pico W path was dropped; it was borderline on 400 mAh.

### Power management (decided 2026-11-21)
| State | When | Behaviour | Est. current |
|---|---|---|---|
| Active | Wheel/button in use | BLE connected | ~1 mA avg |
| **Idle** | **30 s** without input | BLE stays connected, longer intervals, instant response | ~0.1–0.3 mA |
| **Deep sleep** | **2 min** without input | nRF52840 System OFF, BLE disconnected | ~0.01–0.03 mA |

8 h active ≈ 8 mAh; **target (8 h scrolling + days idle) met with a wide margin**: weeks per charge.

ZMK config (`.conf`):
```
CONFIG_ZMK_SLEEP=y
CONFIG_ZMK_IDLE_TIMEOUT=30000          # 30 s → idle
CONFIG_ZMK_IDLE_SLEEP_TIMEOUT=120000   # 2 min → deep sleep
```
- **Wake from deep sleep:** ZMK enables wake on its key-scan pins, so the **button wakes it**.
  - **Encoder pins aren't wake sources by default.** Add them as wake-up sources in the devicetree, or accept "click to wake".
  - **To verify on the bench:** a resting encoder contact can sit closed, so a fixed-level wake might fire immediately.
- **After wake:** System OFF wake is a reboot, so it reconnects in ~1–2 s and the input that woke it is lost.
  - Idle costs so little that if this lag gets annoying, raising the sleep timeout to 15–30 min still gives weeks of battery.

## Tooling
- CAD: **build123d** (Python), environment in `~/cad`. Run a script with `uv run --project ~/cad python <file>.py`
- Viewer: OCP CAD Viewer extension in VS Code
- FreeCAD for opening or checking STEP files
- Slicer: OrcaSlicer

## Other files in this folder
| File | What it is |
|---|---|
| `multimediakeyboard.step / .iges / .obj` | Current assembly (reference) |
| `magic_trackpad-2_01.STEP / .3dm` + jpgs | Trackpad model |
| `PICO_PinsDown.STEP`, `PICO_PinsUp.STEP` | Raspberry Pi Pico models |
| `TP4056_Charging_Module_Type_C.*` | Charger module model |
| `Porta_18650.*`, `18650 NMC CELLS.SLDPRT` | 18650 holder / cell models (not in the assembly) |
| `nuphy60.png / .xcf`, `Capture.PNG` | Keyboard layout images |

## Backplate design, review model (2026-12-06)
`review/assembly.py` (CadQuery) builds it. Viewer: **http://<host>:8765/mkb/** (moodboard review server, symlink `/work/moodboard/hardware/review/mkb`). URL options: `?v=iso|top|front|back|under|wheel|tpad|bay`, `&on=xray,explode`, `&hide=keyboard,trackpad,electronics,feet`. Print STLs: `cad/case_part{1,2,3}.stl`.

**Design rules (user, 2026-12-05/06):**
- **Minimum envelope from the original design**, not a rectangle:
  - keyboard tray footprint
  - tapered back strip with the left lobe (lobe carried forward to cover the keyboard plug)
  - dock hugging the trackpad, with a small rear pill for its plug
- One **bottom plane** and one **top plane** (keycap tops = deck = trackpad top). Minimum thickness.
- **Power board hidden inside**, wired to everything; no protruding box.
- **Scroll wheel shows above and below** (runs through the slab).
- Split for the 210 × 210 bed and **glued**.

**Result (rev 2026-12-06 c, stock trim):**
- **Stock Air60 data (user, measured):**
  - bottom → trim: 13 mm front, 19 mm back
  - top frame: 11 mm thick all around; its top is the trim
  - trim: 5.4 mm wide, 4 mm deep (trim → plate), 0.5 × 0.5 chamfer
  - stock backplate (photo): thin tray, recessed battery pocket, 10 bosses, snap tabs on the back wall
- **The backplate replaces only the stock bottom case.**
  - The Air60 top frame drops into a pocket whose floor is the frame underside: 2 mm at the front, 8 mm at the back.
  - Inside the frame the space under the PCB goes down to the case floor.
  - The frame is held by the 10 boss screws. No snap tabs yet.
- **Trim plane** (frame top = deck = lobe = trackpad top): 13 → 19 mm, slope 3.2°, flat behind the trackpad (19.7 mm). Keycaps stand above the trim (user choice).
  - The trackpad is tilted 0.4° extra so its top matches the trim. Its pocket follows the bottom.
- **Top-left key** = NuPhy low-profile switch + spare NuPhy 1u cap (replaces the microswitch flap).
  - The plate is 4 mm below the trim, in a printed cup under the skin: 14 × 14 cutout ★ (Gateron LP), 19 × 19 cap well.
- Wheel Ø25 × 7 with bearing Ø16 × 5 + encoder. It shows 3.9 mm above and 2.0 mm below (feet ≥ 3 mm).
- The power board stays in the back-left strip (POWER_IN in the back wall). The XIAO and LiPo stay under the PCB.
- 3 parts 175 / 147 / 164 mm, glued with recessed splice plates. Overlap check: 0 mm³ everywhere.
- **Not done:** the 0.5 mm chamfer on the case's own trim edges. OpenCascade refuses it on every edge (also one at a time). The frame stand-in has it. Next attempt: build the envelope with the chamfer in it (tapered top band) instead of chamfering afterwards.

**Rev 2026-12-06 d (handheld, thinner, switch access):**
- **Handheld use:** no feet. Bottom edges rounded R6 on the thick parts. The 1.5 mm rounding under the keyboard and the softened lobe top edge failed in OpenCascade (still open). Lobe corners R12.
- **Underside follows the parts** (top stays on the trim plane):

  | Region | Thickness | What sets it |
  |---|---|---|
  | Keyboard | 12.6–13.6 mm | Air60 frame 11 mm + 1.6 mm floor, plus a 1 mm bulge under batteries/XIAO |
  | Dock | 7.0–13.1 mm | trackpad + 2.4 mm floor with a wire groove |
  | Wing (back strip right of the electronics) | 5 mm | — |
  | Back-left (wheel + bearing, key, power board) | 19.7 mm | the thickest part, as intended |

- **Top-left key:** tilted 3.2° like the NuPhy keys.
- **Trackpad port:** the pill is gone. The back strip continues behind the trackpad as a ~9.5 mm band that ends just past the port. It's sized for the **vertical USB-C plug boards** (male 4P, on order); about 5 mm behind the trackpad.
- **Power switches** (positions from the user's photo):
  - Air60 toggles on the back face at ~6.5 and ~26.5 mm from the left end. Reached through a closed finger notch in the deck at x 0–34, behind the frame. The notch floor sits 2.1 mm above the power board.
  - Trackpad switch ~11 mm from its outer end. Reached through a notch from **below** in the dock back wall, so the top stays closed.
- **Glue joints:**
  - X = 150: recessed splice plates on the underside.
  - X = 297 (keyboard | dock): the undersides differ in height there, so plates would cut through the floor. It's a glued butt joint + one Ø3 × 10 dowel through the back band instead.
- **Checks:**
  - 0 mm³ component overlaps
  - 0 exposed wire points (ray test)
  - 0 through-holes in the footprint (ray scan)

**Open / measure (★ in the script):**
- `KEYCAP_ABOVE_TRIM` = 5 mm (user will measure)
- `PLATE_ABOVE_PCB` = 3.5 mm (sets the boss height)
- the NuPhy switch type/cutout (14 × 14 assumed)
- bearing bore / axle diameter (axle drawn Ø2)
- keyboard USB-C port Y = 95 mm
- encoder size
- clearance under the Air60 PCB (tallest underside parts)
- whether the top case/plate holds without the stock snap tabs
- the XIAO's USB-C is inside (flash before closing, or reach it from below)

**Rev 2026-12-06 e (user rules: clean straight back edge, one flat bottom):**
- One straight back edge from the lobe's back-left corner (−15, 145.3) to the dock's back-right corner (461, 127.6). No band, no notches. Strip + dock are one sketch outline with R9 right-hand corners.
- One flat bottom plane everywhere. The per-region underside thinning (rev d) is removed. Thickness 13.0 front → 19.0 keyboard back → 19.7 back edge.
- Only local shaping: the wheel/button corner (back-left).
- Switch access only from below, through closed pockets:
  - Air60: x 0–34, y 104–114, up to z 12 ★.
  - Trackpad: 5.7 mm back wall left intact.
- Power board moved to x 50–90 to clear the toggle pocket. Trackpad wire runs in a floor channel into the trackpad hollow.
- Both glue joints use recessed underside splice plates again; the dowel stays.
- OCC: the whole-loop bottom rounding builds only at R2 (R3–6 give invalid solids). Vertical edges R1. Fillets are accepted only when isValid().

**Rev 2026-12-06 f (wheel corner):**
- **Outline:** one sketch for the whole device, made with `g2_outline()` (superellipse n = 3 corners, so curvature is continuous where they meet the straight edges).
  - Keyboard front-left: R7.5 arc, matching the Air60 frame.
  - Dock corners: L12.6.
  - Lobe back-left L16, lobe front-left L18.
  - Concave junction where the lobe meets the keyboard side: R6.
  - Top and bottom outer edges rounded R4; this works now that the outline is one clean solid.
- **Moved toward the front:** key (−13.5, 100 → 88), wheel (−12.5, 126 → 116). The back-left height drops 145.3 → 136.5, so the back edge is nearly parallel to the front.
- **Wheel windows:**
  - Top: stadium 23 × 9, sized to the wheel's chord where it passes the skin, with a 1.5 mm 45° flare tilted with the deck.
  - Bottom: stadium 19 × 9 with a 1 mm flare.
- **Bearing:** D10 × B4 (user's, bore ~4.5 ★, fits the wheel shaft), replacing the OD16 × 5.
- **Bottom hatch** (`wheel_hatch`, replaces the bearing_retainer block): 23 × 29, glued lip on a 1.5 mm ledge, flush. It carries the bearing saddle, the encoder seat and the lower window. Wheel + axle + bearing + encoder assemble on the hatch and go in from below.
- **Finger scoop** under the key: spherical dish R28, 4 mm deep, 1.6 mm skin kept. It opens to the lobe's left/front side.
- **Power board** moved next to the trackpad: x 252–292. The front third sits under the keyboard; the keyboard-well wall is cut out for it. POWER_IN is still in the back wall at x 272.
- **Checks:**
  - clashes ≤ 0.3 mm³
  - pairwise checks: hatch/wheel/bearing/encoder, key switch/plug, board/battery/trackpad
  - 0 through-holes, 0 exposed wires

**Rev 2026-12-06 g (minimum incline):**
- **Frame plane:** nothing hangs below the Air60 frame plane except its USB-C (user). The PCB underside, with sockets and LEDs, sits inside the 11 mm frame. So every part under the keyboard must clear the *frame plane*, not the PCB. A check for this is in assembly.py.
- **Front:** frame + 1.6 floor = 12.6 mm, almost flush with the frame.
- **Floor pockets:** parts lie flat in 0.8 mm-floor pockets, tape only. This covers the battery, XIAO, LiPo and power board; the board's standoffs are removed.
- **Slope:** set by the Air60 battery (118 × 39 × 3.9, measured), whose back edge is at the keyboard well. It must clear the frame plane at its front edge (y 64.5), giving 3.0° (was 3.2°).
- **Thickness:** 12.6 front → 18.2 keyboard back → 18.8 back edge (was 13 / 19 / 19.7).
- **Moved:** XIAO LiPo to y 67; splice plates to y 14/42 (x 150) and 60/80 (x 297), clear of the pockets.
- **Top wheel window:** its length is now computed from the wheel chord at the skin.
- **Thinner still needs the battery moved further back, past the keyboard well.** That means removing the well wall, which supports the frame, or moving the battery partly into the strip.

## Schematic (2026-12-06)
`electronics/schematic.py` writes `electronics/media_keyboard.kicad_sch`. It's KiCad 9's native format, written directly, because KiCad's Python and IPC APIs have no schematic interface.
- Symbols: stock KiCad symbols, plus custom XIAO / GL850G board / 56k plug-board symbols in `electronics/MK.kicad_sym`.
- Checks: `kicad-cli sch erc` reports 0 violations. Exported as PDF and SVG.
- Nets:
  - +5V: U1 → J1 (Air60) / J2 (trackpad) VBUS and D1 anode
  - XIAO_5V: D1 SS14 cathode → XIAO 5V
  - BAT+ → SW1 → BAT_SW → XIAO BAT+; BAT− → XIAO BAT−
  - ENC_A/ENC_B → D0/D1, encoder common → GND; KEY → D2, other side → GND
