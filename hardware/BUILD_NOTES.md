# ESP-FLY board — build reference

Assembled 2026-11-19 from the designer's published files (Max Imagination / legomax2005)
plus the Elektor build guide. Source files in this folder:

- `maximagination-imu-plus-motor-driver-esp-fly-drone-PickandPlace-Versionee21d38d-JLCPCB.csv` — CPL / centroid
- `maximagination-imu-plus-motor-driver-2-BOM-V2025-03-29T150502246Z-JLCPCB.csv` — BOM

This is NOT a Delia board. Keep it out of the DDI-* trees.

## Part count: 39 placements per board

| Side | Count | What |
|---|---|---|
| Bottom | 21 | Q1-Q4 MOSFETs, D1-D4 diodes, C1-C4, R1-R4, HL1/HL2, TL1/TL2, J1 |
| Top | 18 | U1 (MPU-6050), C5-C8, R5-R15, G-LED, R-LED |

Component extents from the CPL: X -5.83 to +5.87 mm, Y -9.63 to +9.51 mm.
That is the span of the PARTS, not the board. The board outline comes from
`gerbers/imu-plus-motor-driver-2-edge_cuts.gbr`, which measures exactly
**17.75 x 21.00 mm** (and 1.2 mm thick). An earlier note here read "roughly
14 x 21 mm", inferred from the component extents above; it understated the
width by 3.75 mm, and `stencil_jig.scad` and `board_carrier.scad` have both
always used the gerber figure.

## BOM with real part numbers

| Value | Designators | Qty | Part number | Package |
|---|---|---|---|---|
| 0.1 uF | C1-C4, C5, C8 | 6 | CL21B104KBCNNNC | 0805 |
| 0.01 uF | C6, C7 | 2 | CC0805KRX7R9BB103 | 0805 |
| Diode | D1-D4 | 4 | 1N4148WS-7-F | SOD-323 |
| Green LED | G-LED | 1 | ORH-G35A | — |
| Red LED | R-LED, TL1, TL2 | 3 | TZ-P2-0805RTCS2-0.8T | 0805 |
| White LED | HL1, HL2 | 2 | TZ-P2-0805WYCS2-0.8T | 0805 |
| JST PH 2-pin | J1 | 1 | S2B-PH-K-S(LF)(SN) | **through-hole, side entry** |
| N-MOSFET | Q1-Q4 | 4 | KSI2300DS-T1-GE3 | SOT-23 |
| 10k | R1-R9 | 9 | FRC0805F1002TS | 0805 |
| 200R | R10, R11 | 2 | 0805W8F2000T5E | 0805 |
| 100R | R12, R13 | 2 | CRCW0805100RFKEA | 0805 |
| 150R | R14, R15 | 2 | RMS10FT1500 | 0805 |
| IMU | U1 | 1 | MPU-6050 | QFN-24 |

HL = headlight (white), TL = taillight (red). Matches Elektor's "red x3, white x2, green x1".

## Orientation: three cases, not two

Classifying all 39 placements from the CPL gives 23 + 11 + 5, not a simple
symmetric/not-symmetric split. An earlier version of this section said
"everything else is symmetric", which quietly filed the four SOT-23 MOSFETs
and J1 under "cannot be installed wrong". They can.

**23 are symmetric** — every resistor and ceramic capacitor. These cannot be
fitted wrong.

**11 go in backwards and still look perfect.** These are the expensive ones:

- **U1 MPU-6050** — align the dot on the chip with the dot on the PCB. Elektor: "it's crucial".
- **D1-D4** (4) — cathode band.
- **G-LED, R-LED, HL1, HL2, TL1, TL2** (6) — 0805 LEDs, easy to reverse.
  HL1/HL2 are white and TL1/TL2 are red in the same 0805 body, so they are
  also easy to swap *for each other*.

**5 are keyed — they fit badly rather than invisibly.**

- **Q1-Q4** (4) — SOT-23 has two legs one side and one the other, so a part
  turned round does not meet its pads and will not sit flat.
- **J1** (1) — two pins in a line, so it fits either way round. It is not
  subtle to look at, but reversed it connects the battery backwards.

The CPL `Rotation` column is the authority if in doubt.

## Assembly order (designer's own process)

1. Stencil + paste the **Top** side, place the 18 top parts, reflow on a hotplate.
2. Paste the **Bottom** side, hand-solder the 21 bottom parts.
3. J1 is through-hole — hand-solder regardless.
4. XIAO ESP32-S3 mounts on **pin headers**, not soldered flat. Orientation matters.
5. Motors: superglue in place. FR=CCW (blk/wht), RR=CW (blu/red), RL=CCW (blk/wht), FL=CW (blu/red).
6. Landing gear: four 25 mm solid-core jumper wires bent into V shapes.
7. Props: GEMFAN tri-blade for 0.8 mm shafts. Watch spin direction.

## NeoDen YY1 verdict: not worth it for 3 boards

The CPL exists, so the machine *can* be programmed. It still should not be, here:

- **117 total placements** (39 x 3). At 3000 CPH that is **2.3 minutes** of actual placing.
  All the cost is setup, and setup is hours.
- **Two-sided** — 21 bottom and 18 top means two programs, two feeder setups, a flip.
- **The board is 17.75 x 21 mm.** Too small to clamp without panelizing or building a jig.
- **No spares on some parts.** Machine setup burns parts on mis-picks and first articles.
  Fine with reels, unacceptable with exactly three MPU-6050s.
- Only 1 part (J1) is outside the machine's ability, so capability was never the issue.

Revisit if a batch of 10+ gets built, and buy reels first.

## Flashing

- ESP-IDF **5.0.7** per Elektor (the esp-drone README says v4.4 — conflict, use 5.0.7 first).
- `idf.py -p COMX flash monitor`
- Success looks like **"Ready to Fly"** in the log. Sensor/CPU/driver warnings are expected
  and harmless; confirm the motion sensor is detected and the Wi-Fi AP is up.
- `idf.py menuconfig` -> ESPDrone Config for pins, sensors, LEDs, motor assignment.
- Calibration: power on flat, motors briefly spin, green LED confirms.

## Link layer

- Wi-Fi AP password: **12345678**. SSID, IP and UDP port still unconfirmed from source.
- esp-drone is Crazyflie-derived, so **cfclient / cflib** work over UDP. That is the
  reference implementation to copy for the gesture bridge.
- Commander packet: header `0x30`, then float roll, float pitch, float yaw (deg), uint16 thrust.
  Thrust 1000..60000; below 1000 reads as off.
- Failsafe: 500 ms silence levels and KEEPS THRUST; 2000 ms zeroes everything.
  So the controller must never go silent — loss of hands must send thrust 0 actively.
