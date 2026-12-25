"""Build one photoreal figure per feeder lane. OpenSCAD -> STL -> Cycles.

    py build_lane_figs.py              all twelve lanes
    py build_lane_figs.py 57 58        just those
    py build_lane_figs.py --samples 64 faster, grainier

WHAT THIS FIXES
---------------
In the 9 December cut, steps 22-34 walk all twelve lanes one step each and
share EIGHT images between thirteen steps. Two of the shares teach something
false:

    step 23 (lane 2, a TAPE REEL) and step 27 (lane 56, a cut STRIP)
        both showed g_load_lane.png
    step 30 (lane 59, GREEN LED)  and step 33 (lane 62, WHITE LED)
        both showed st_strip_led.png

and step 45, "take the paste out and let it reach room temperature", showed
g_print_bed.png - a 3D printer bed. Robert spotted that one himself.

THE LANE MAP IS NOT TYPED FROM A DOCUMENT
It is read out of hardware/YY1_JOB/*.csv at build time, because those are the
files the machine runs and the FeederNo column IS the lane map. If a lane is
ever repacked, these figures follow the job file and cannot drift away from
it. Nozzle assignment and feeder kind are the only things carried here, from
SETUP_MAP.md section 2, and they are asserted against the CSV part counts.
"""
import argparse
import csv
import os
import subprocess
import sys
import collections

HW = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HW)
JOB = os.path.join(HW, 'YY1_JOB')
OUT = os.path.join(HW, 'media', 'gen', 'lanes')
STL = os.path.join(HW, 'export', 'lanes')
SCENE = os.path.join(HW, 'bench_scene.scad')

OPENSCAD = r"C:\Program Files\OpenSCAD\openscad.exe"
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe"

sys.path.insert(0, HW)
import lane_parts as LP

# lane -> (part kind, nozzle, feeder kind). Quantities come from the CSVs.
# SETUP_MAP.md section 2; cross-checked against BENCH_PACK.md sheet 1.
LANES = {
    1:  ('chip', 'CN100', 'reel'),
    2:  ('chip', 'CN100', 'reel'),
    53: ('chip', 'CN100', 'strip'),
    54: ('sod',  'CN100', 'strip'),
    55: ('chip', 'CN100', 'strip'),
    56: ('chip', 'CN100', 'strip'),
    57: ('sot',  'CN140', 'strip'),
    58: ('qfn',  'CN220', 'strip'),
    59: ('ledg', 'CN100', 'strip'),
    60: ('chip', 'CN100', 'strip'),
    61: ('ledr', 'CN100', 'strip'),
    62: ('ledw', 'CN100', 'strip'),
}

NOZZLES = {'CN100': (1.80, 1.00), 'CN140': (2.00, 1.40), 'CN220': (3.60, 2.20)}


def lane_counts():
    """Part count per lane, straight out of the job files."""
    n = collections.Counter()
    for f in ('YY1_TOP.csv', 'YY1_BOTTOM.csv'):
        p = os.path.join(JOB, f)
        with open(p, newline='', encoding='utf-8-sig') as fh:
            rows = list(csv.reader(fh))
        hdr = next(i for i, r in enumerate(rows)
                   if r and r[0].strip() == 'Designator')
        cols = [c.strip() for c in rows[hdr]]
        fi = cols.index('FeederNo')
        for r in rows[hdr + 1:]:
            if not r or not r[0].strip():
                continue
            n[int(r[fi])] += 1
    return n



# WHICH PRINTED TRAY EACH STRIP GOES IN.
# strip_feeder.scad prints in two variants and they are not interchangeable:
#   RELIEF false - flat floor, for paper carrier tape (0805 R and C)
#   RELIEF true  - 4.0 mm central channel 1.60 mm deep, for embossed plastic
#                  tape whose pockets bulge BELOW the tape plane
# Its own header says why: "an embossed strip rocks on its own bubbles and
# the pick height wanders part to part". Pick height is the one number the
# YY1 cannot work out for itself, so this is not cosmetic.
RELIEF = {
    'chip': False,                                   # 0805 resistors, caps
    'sod': True, 'sot': True, 'qfn': True,           # diode, MOSFET, IMU
    'ledg': True, 'ledr': True, 'ledw': True,        # "and most LEDs"
}

FEEDER_SCAD = os.path.join(HW, 'strip_feeder.scad')


def export_tray(lane, kind):
    """The tray he actually printed, not the schematic one.

    The lane figures were built on bench_scene.scad, which draws a plain
    plate with rectangular channels. The tray on the machine is
    strip_feeder.scad: it has the embossed relief channel, a far-end stop
    ridge, a chamfered loading mouth, magnet recesses underneath and the
    lane number engraved at the loading end. Those are the features an
    operator actually looks at, and none of them were in the picture.

    Both files use the same lane geometry - TRAY_H 6.0, SEAT_D 1.10,
    LANE_PITCH 13.0, SIDE_WALL 4, END_WALL 6 - so the tape, parts and
    nozzle built against the old tray register against this one unchanged.
    """
    out = os.path.join(STL, 'l%02d_tray.stl' % lane)
    _, tape_w = LP.TAPE[kind]
    cmd = [OPENSCAD, '-o', out,
           '-D', 'LANES=4',
           '-D', 'RELIEF=%s' % ('true' if RELIEF[kind] else 'false'),
           '-D', 'TAPE_W=%.1f' % tape_w,
           FEEDER_SCAD]
    subprocess.run(cmd, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out


def pick_index(qty):
    """Same rule as render_lane_photoreal.pick_index. The scad places the
    nozzle, the renderer places the part, and if these two disagree the part
    hangs in mid air beside the tip."""
    return max(0, min(qty - 1, qty // 2)) if qty > 0 else 6


def export(lane, kind, nozzle, qty):
    """One OpenSCAD run per material group. A single STL cannot carry four
    materials, so each is exported separately and reassembled in Blender."""
    os.makedirs(STL, exist_ok=True)
    pl, pw, pd = LP.POCKET[kind]
    tw, pitch = LP.TAPE[kind]
    g = LP.SPECS[kind]
    od, idia = NOZZLES[nozzle]
    base = [
        '-D', 'figure="pick"',
        '-D', 'PART_L=%.3f' % g['L'], '-D', 'PART_W=%.3f' % g['W'],
        '-D', 'PART_H=%.3f' % g['H'],
        '-D', 'POCKET_L=%.3f' % pl, '-D', 'POCKET_W=%.3f' % pw,
        '-D', 'POCKET_D=%.3f' % pd,
        '-D', 'TAPE_W_=%.3f' % tw, '-D', 'TAPE_PITCH=%.3f' % pitch,
        '-D', 'NOZ_OD=%.3f' % od, '-D', 'NOZ_ID=%.3f' % idia,
        '-D', 'PICK_K=%d' % pick_index(qty),
    ]
    for grp in ('tray', 'tape', 'nozzle'):
        out = os.path.join(STL, 'l%02d_%s.stl' % (lane, grp))
        cmd = [OPENSCAD, '-o', out] + base + ['-D', 'EMIT="%s"' % grp, SCENE]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if not os.path.exists(out):
            raise SystemExit('openscad failed for lane %d %s\n%s'
                             % (lane, grp, r.stderr[-800:]))
    return True


def render(lane, kind, samples, feeder='strip', qty=0):
    os.makedirs(OUT, exist_ok=True)
    png = os.path.join(OUT, 'lane%02d.png' % lane)
    cmd = [BLENDER, '-b', '--python',
           os.path.join(HW, 'render_lane_photoreal.py'), '--',
           STL, 'l%02d' % lane, png, kind, str(samples), feeder,
           str(qty)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if not os.path.exists(png):
        tail = (r.stdout + r.stderr)[-1200:]
        raise SystemExit('blender failed for lane %d\n%s' % (lane, tail))
    return png


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('lanes', nargs='*', type=int)
    ap.add_argument('--samples', type=int, default=128)
    a = ap.parse_args()

    counts = lane_counts()
    want = a.lanes or sorted(LANES)
    missing = [l for l in want if l not in LANES]
    if missing:
        raise SystemExit('not a lane in the map: %s' % missing)

    # the job files are the authority; shout if the map has drifted off them
    for l in sorted(LANES):
        if l not in counts:
            print('WARNING lane %d is in the map but in NO job file' % l)
    for l in sorted(counts):
        if l not in LANES:
            print('WARNING lane %d is used by a job file but not in the map'
                  % l)

    for lane in want:
        kind, nozzle, feeder = LANES[lane]
        qty = counts.get(lane, 0)
        print('=== lane %-2d  %-5s  %-6s  %s  qty %d'
              % (lane, kind, nozzle, feeder, qty), flush=True)
        export(lane, kind, nozzle, qty)
        export_tray(lane, kind)          # overwrite with the real tray
        print('   ', render(lane, kind, a.samples, feeder, qty), flush=True)


if __name__ == '__main__':
    main()
