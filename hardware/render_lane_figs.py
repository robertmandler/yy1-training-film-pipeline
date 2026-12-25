"""One exact figure per feeder lane, built from real part and tape geometry.

Run: blender -b --python render_lane_figs.py -- <outdir> [lane ...]

WHY THIS EXISTS
---------------
Steps 22-34 of the do-along walk the operator down all twelve lanes, one step
each. In the 9 December cut those thirteen steps shared EIGHT images, and two
of the shares were actively wrong:

    step 23 (lane 2, a TAPE REEL)  and step 27 (lane 56, a STRIP)
        both showed g_load_lane.png
    step 30 (lane 59, GREEN LED)   and step 33 (lane 62, WHITE LED)
        both showed st_strip_led.png

A reel and a strip are different hardware loaded a different way. Showing one
picture for both teaches the operator that they are the same thing. That is
worse than showing nothing.

So: one figure per lane, and what makes them different is the thing that is
actually different - the part sitting in the pocket, and the tape carrying it.

EVERY LOAD-BEARING NUMBER, AND WHERE IT COMES FROM
--------------------------------------------------
Lane -> part -> quantity -> nozzle
    hardware/YY1_JOB/YY1_TOP.csv and YY1_BOTTOM.csv, the files the machine
    runs. The FeederNo column IS the lane map. Cross-checked against
    SETUP_MAP.md section 2 and BENCH_PACK.md sheet 1; all three agree.

Part body sizes - manufacturer nominal:
    0805 chip       2.00 x 1.25 x 0.45     EIA 0805
    SOD-323         1.70 x 1.25 x 0.95     1N4148WS-7-F, Diodes Inc
    SOT-23          2.90 x 1.30 x 1.10     SI2300 / KSI2300DS, body only
    QFN-24          4.00 x 4.00 x 0.90     MPU-6050, InvenSense

Tape - EIA-481:
    8 mm tape, 4 mm pitch      0805, SOD-323, SOT-23
    12 mm tape, 8 mm pitch     QFN-24 4x4

    THE 12 mm IS NOT COSMETIC. Lane 58 carries the MPU-6050 on wider tape at
    double the pitch, and a lane seated for 8 mm tape will not take it.

    Flagged 2026-12-09, RESOLVED 2026-12-10. At the time of the flag the
    written documents disagreed three ways: SETUP_MAP, BENCH_PACK sheet 1
    and both films said "strip" without a width, while COMPLETE_GUIDE and
    SETUP_PLAN said to skip the lane entirely and lay the die on a magnetic
    IC tray. All five now say the same thing - the 12 mm lane of the NeoDen
    12+16 tray, columns 1, rows 1, pitch 8.

    The IC tray was rejected on a specific failure mode, recorded here
    because this file is where the geometry lives: the up-looking camera
    derives rotation from the body outline, and a QFN-24 is 4.00 x 4.00 mm.
    Square. Four orientations it cannot tell apart. A quarter-turn error in
    a hand-laid tray reads back as zero error. The tape pocket is keyed, so
    it does not have that mode.

Tray geometry: hardware/strip_feeder.scad, same constants as
render_bench_figs.py, which this file deliberately does not import (that
module renders on import).

Presentation only: colours, the cut plane, lighting, the nozzle's outer taper.
"""
import bpy, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.getcwd(), 'renders', 'lanes')
ONLY = set(argv[1:])
os.makedirs(OUT, exist_ok=True)
W, H = 1600, 900

# ---------------------------------------------------------------- tray, mm
TRAY_L, TRAY_W, TRAY_H = 112.0, 60.0, 6.0
LANES, LANE_PITCH = 4, 13.0
LANE_LEN, END_WALL, SIDE_WALL = 100.0, 6.0, 4.0
STOP_H = 1.2
SEAT_D = 1.10

# ------------------------------------------------------------- the lane map
# (lane, part label, qty, nozzle, kind, part geometry key, tape width, pitch)
# kind: 'reel' = 7 inch tape reel on the left bank; 'strip' = cut strip in tray
LANEMAP = [
    (1,  '10k 0805',        9, 'CN100', 'reel',  'chip',  8.0, 4.0),
    (2,  '0.1uF 0805',      6, 'CN100', 'reel',  'chip',  8.0, 4.0),
    (53, '200R 0805',       2, 'CN100', 'strip', 'chip',  8.0, 4.0),
    (54, '1N4148WS',        4, 'CN100', 'strip', 'sod',   8.0, 4.0),
    (55, '0.01uF 0805',     2, 'CN100', 'strip', 'chip',  8.0, 4.0),
    (56, '100R 0805',       2, 'CN100', 'strip', 'chip',  8.0, 4.0),
    (57, 'SI2300 SOT-23',   4, 'CN140', 'strip', 'sot',   8.0, 4.0),
    (58, 'MPU-6050 QFN-24', 1, 'CN220', 'strip', 'qfn',  12.0, 8.0),
    (59, 'Green LED 0805',  1, 'CN100', 'strip', 'ledg',  8.0, 4.0),
    (60, '150R 0805',       2, 'CN100', 'strip', 'chip',  8.0, 4.0),
    (61, 'Red LED 0805',    3, 'CN100', 'strip', 'ledr',  8.0, 4.0),
    (62, 'White LED 0805',  2, 'CN100', 'strip', 'ledw',  8.0, 4.0),
]

# part body L, W, H; the pocket that carries it; and WHICH KIND OF TAPE.
#
# tape='paper'   1.10 mm card, pocket PUNCHED THROUGH, closed by a bottom
#                cover tape. Only thin flat parts ship this way.
# tape='emboss'  0.30 mm plastic web with the pocket formed DOWNWARD out of
#                the plane. Anything with leads or any real height needs it.
#
# This is not a cosmetic distinction. SETUP_MAP section 2 already warns that
# "Plastic embossed tape slides more than paper. Tension it tighter." - so the
# operator is told the two behave differently and then shown one picture for
# both. A 1.30 mm pocket cannot exist in 1.10 mm paper; modelling it that way
# punched the part straight through the tape in the first render.
PARTS = {
    'chip': dict(L=2.00, W=1.25, H=0.45, pocket=(2.20, 1.55, 1.10), tape='paper'),
    'ledg': dict(L=2.00, W=1.25, H=0.80, pocket=(2.20, 1.55, 1.10), tape='paper'),
    'ledr': dict(L=2.00, W=1.25, H=0.80, pocket=(2.20, 1.55, 1.10), tape='paper'),
    'ledw': dict(L=2.00, W=1.25, H=0.80, pocket=(2.20, 1.55, 1.10), tape='paper'),
    'sod':  dict(L=1.70, W=1.25, H=0.95, pocket=(2.10, 1.60, 1.20), tape='emboss'),
    'sot':  dict(L=2.90, W=1.30, H=1.10, pocket=(3.20, 1.70, 1.40), tape='emboss'),
    'qfn':  dict(L=4.00, W=4.00, H=0.90, pocket=(4.30, 4.30, 1.20), tape='emboss'),
}

# nozzle outer / inner, manual 4.5.1
NOZZLES = {'CN100': (1.80, 1.00), 'CN140': (2.00, 1.40), 'CN220': (3.60, 2.20)}
DATUM = 20.00


# ------------------------------------------------------------------ helpers
def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    for block in (bpy.data.meshes, bpy.data.materials):
        for b in list(block):
            if b.users == 0:
                block.remove(b)


def apply_mod(obj, name):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=name)


def mat(name, rgb, rough=0.55, metal=0.0, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1.0)
        b.inputs['Emission Strength'].default_value = emit
    return m


def box(name, size, loc, material):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material)
    return o


def cyl(name, d, length, loc, material, axis='Z'):
    bpy.ops.mesh.primitive_cylinder_add(radius=d / 2, depth=length,
                                        vertices=40, location=loc)
    o = bpy.context.object
    o.name = name
    if axis == 'X':
        o.rotation_euler = (0, math.radians(90), 0)
    o.data.materials.append(material)
    return o


def tube(name, od, idia, length, loc, material):
    bpy.ops.mesh.primitive_cylinder_add(radius=od / 2, depth=length,
                                        vertices=48, location=loc)
    outer = bpy.context.object
    outer.name = name
    bpy.ops.mesh.primitive_cylinder_add(radius=idia / 2, depth=length * 1.2,
                                        vertices=48, location=loc)
    inner = bpy.context.object
    b = outer.modifiers.new('bore', 'BOOLEAN')
    b.operation = 'DIFFERENCE'
    b.object = inner
    b.solver = 'EXACT'
    apply_mod(outer, 'bore')
    bpy.data.objects.remove(inner, do_unlink=True)
    outer.data.materials.append(material)
    return outer


def bevel_all(objs, width=0.012):
    """Nothing real has a perfectly sharp edge. One bevel does more for
    realism than any amount of texture work."""
    for o in objs:
        if o.type != 'MESH':
            continue
        b = o.modifiers.new('bev', 'BEVEL')
        b.width = width
        b.segments = 2
        b.limit_method = 'ANGLE'
        b.angle_limit = math.radians(40)


# -------------------------------------------------------------- the parts
def make_part(kind, loc, M):
    """Build one component at true size, centred on loc (its base at loc.z).

    Each is a recognisable silhouette, because recognising it is the whole
    job of these figures: the operator has to tell a SOT-23 from an 0805 in
    a pocket, under a bench lamp, at arm's length.
    """
    g = PARTS[kind]
    x, y, z = loc
    out = []

    if kind == 'chip':
        body = box('body', (g['L'] * 0.72, g['W'], g['H']),
                   (x, y, z + g['H'] / 2), M['chip'])
        out.append(body)
        for sx in (-1, 1):                       # silver end terminations
            out.append(box('term', (g['L'] * 0.14, g['W'], g['H']),
                           (x + sx * g['L'] * 0.43, y, z + g['H'] / 2),
                           M['silver']))

    elif kind in ('ledg', 'ledr', 'ledw'):
        col = {'ledg': M['green'], 'ledr': M['red'], 'ledw': M['white']}[kind]
        out.append(box('led_body', (g['L'] * 0.70, g['W'], g['H'] * 0.55),
                       (x, y, z + g['H'] * 0.275), M['ledbase']))
        out.append(box('led_lens', (g['L'] * 0.52, g['W'] * 0.78, g['H'] * 0.5),
                       (x, y, z + g['H'] * 0.72), col))
        for sx in (-1, 1):
            out.append(box('term', (g['L'] * 0.15, g['W'], g['H'] * 0.55),
                           (x + sx * g['L'] * 0.42, y, z + g['H'] * 0.275),
                           M['silver']))
        # cathode notch, the end that must face the band on the board
        out.append(box('kmark', (g['L'] * 0.09, g['W'] * 0.5, 0.04),
                       (x - g['L'] * 0.30, y, z + g['H'] + 0.01), M['ink']))

    elif kind == 'sod':
        out.append(box('sod_body', (g['L'], g['W'], g['H'] * 0.78),
                       (x, y, z + 0.08 + g['H'] * 0.39), M['chip']))
        out.append(box('band', (g['L'] * 0.13, g['W'], g['H'] * 0.78),
                       (x - g['L'] * 0.36, y, z + 0.08 + g['H'] * 0.39),
                       M['silver']))
        for sx in (-1, 1):                       # gull-wing leads
            out.append(box('lead', (0.45, g['W'] * 0.80, 0.10),
                           (x + sx * (g['L'] / 2 + 0.12), y, z + 0.05),
                           M['silver']))

    elif kind == 'sot':
        out.append(box('sot_body', (g['L'], g['W'], g['H'] * 0.80),
                       (x, y, z + 0.18 + g['H'] * 0.40), M['chip']))
        for sx, sy in ((-1, -1), (1, -1), (0, 1)):   # 3 leads: 2 + 1
            out.append(box('lead', (0.50, 0.42, 0.10),
                           (x + sx * 0.95, y + sy * (g['W'] / 2 + 0.18),
                            z + 0.05), M['silver']))

    elif kind == 'qfn':
        out.append(box('qfn_body', (g['L'], g['W'], g['H']),
                       (x, y, z + g['H'] / 2), M['chip']))
        # pin-1 dot. Get this wrong and the drone does not know which way is up
        out.append(cyl('dot', 0.55, 0.05,
                       (x - g['L'] * 0.33, y + g['W'] * 0.33, z + g['H'] + 0.02),
                       M['ink']))
        for i in range(6):                       # perimeter pads, 2 sides shown
            px = x - g['L'] / 2 + 0.62 + i * 0.58
            out.append(box('pad', (0.26, 0.40, 0.06),
                           (px, y - g['W'] / 2 + 0.20, z + 0.03), M['silver']))
            out.append(box('pad', (0.26, 0.40, 0.06),
                           (px, y + g['W'] / 2 - 0.20, z + 0.03), M['silver']))
    return out


# --------------------------------------------------------------- the scene
def materials():
    return dict(
        tray=mat('tray_pla', (0.30, 0.33, 0.38), rough=0.62),
        reel=mat('reel_pla', (0.14, 0.15, 0.17), rough=0.70),
        paper=mat('tape_paper', (0.80, 0.70, 0.46), rough=0.90),
        cover=mat('cover_film', (0.62, 0.64, 0.60), rough=0.35),
        chip=mat('chip_body', (0.11, 0.10, 0.10), rough=0.42),
        ledbase=mat('led_base', (0.86, 0.85, 0.82), rough=0.55),
        green=mat('led_green', (0.10, 0.72, 0.28), rough=0.25, emit=0.6),
        red=mat('led_red', (0.82, 0.12, 0.12), rough=0.25, emit=0.6),
        white=mat('led_white', (0.93, 0.93, 0.90), rough=0.25, emit=0.5),
        silver=mat('silver', (0.76, 0.77, 0.79), rough=0.30, metal=0.85),
        ink=mat('ink', (0.03, 0.03, 0.03), rough=0.85),
        steel=mat('nozzle_steel', (0.33, 0.34, 0.37), rough=0.28, metal=0.9),
        floor=mat('floor', (0.52, 0.54, 0.57), rough=0.95),
    )


def setup_world(M):
    w = bpy.data.worlds.new('w') if not bpy.data.worlds else bpy.data.worlds[0]
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.80, 0.83, 0.86, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.1
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 0.001
    sc.unit_settings.length_unit = 'MILLIMETERS'

    # Low ambient. The first pass used a bright world and a big soft key,
    # which lit every face to nearly the same value - a 2.9 mm part on grey
    # tape in grey walls came out as one flat shape with no readable edges.
    # Contrast is what makes a small part legible, so: dim world, hard key.
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.22

    bpy.ops.object.light_add(type='AREA', location=(14, -16, 26))
    k = bpy.context.object
    k.data.energy = 260
    k.data.size = 9
    k.rotation_euler = (math.radians(26), math.radians(16), 0)

    bpy.ops.object.light_add(type='AREA', location=(-18, 10, 14))
    f = bpy.context.object
    f.data.energy = 55
    f.data.size = 26

    bpy.ops.object.light_add(type='AREA', location=(-6, -20, 6))
    r = bpy.context.object           # low rim, to separate part from pocket
    r.data.energy = 30
    r.data.size = 14

    bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, -6.0))
    bpy.context.object.data.materials.append(M['floor'])


def _punch(tape, cutter, tag):
    md = tape.modifiers.new(tag, 'BOOLEAN')
    md.operation = 'DIFFERENCE'
    md.object = cutter
    md.solver = 'EXACT'
    apply_mod(tape, tag)
    bpy.data.objects.remove(cutter, do_unlink=True)


def build_strip(kind, tape_w, pitch, qty, M, n_pockets=4):
    """A cut strip seated in its lane, pockets loaded, nozzle over the first.

    The strip carries exactly `qty` parts, because that is what the operator
    loads and what `rows = part count` on the feeder screen has to match. The
    pockets past the last part are empty and visible, which is what a short
    strip actually looks like on the tray.

    Datum: the seat surface is z = 0. Paper tape sits on it; embossed tape
    sits on it with its pockets hanging into a channel cut below.
    """
    objs = []
    g = PARTS[kind]
    pl, pw, pd = g['pocket']
    paper = g['tape'] == 'paper'
    strip_len = pitch * (n_pockets + 1)
    seat_len = strip_len + 16.0

    seat = box('seat', (seat_len, tape_w + 7.0, 3.0), (0, 0, -1.5), M['tray'])
    if not paper:                       # channel for the embossed pockets
        ch = box('ch', (seat_len + 2, pw + 1.0, pd + 1.0),
                 (0, 0, -(pd + 1.0) / 2 + 0.002), M['tray'])
        _punch(seat, ch, 'chan')
    objs.append(seat)
    for sy in (-1, 1):                  # lane walls, so the seat reads as a lane
        objs.append(box('wall', (seat_len, 1.6, 2.2),
                        (0, sy * (tape_w / 2 + 1.5), 1.1), M['tray']))

    web_t = 1.10 if paper else 0.30
    tape = box('tape', (strip_len, tape_w, web_t), (0, 0, web_t / 2),
               M['paper'] if paper else M['cover'])

    # sprocket holes, 4 mm apart on both 8 and 12 mm tape, on the ref edge
    sprock_y = tape_w / 2 - 1.75
    for i in range(int(strip_len / 4.0)):
        sx = -strip_len / 2 + 2.0 + i * 4.0
        _punch(tape, cyl('sp', 1.50, 4.0, (sx, sprock_y, web_t / 2), M['paper']),
               's%d' % i)

    # 12 mm tape puts the pocket off-centre; 8 mm tape centres it
    pocket_y = -1.1 if tape_w > 8.5 else 0.0
    part_z = 0.02 if paper else -pd + 0.05

    for k in range(n_pockets):
        px = -strip_len / 2 + pitch + k * pitch
        if paper:
            _punch(tape, box('pk', (pl, pw, web_t + 1.0),
                             (px, pocket_y, web_t / 2), M['paper']), 'p%d' % k)
        else:
            # the pocket is FORMED, not punched: a well hanging below the web
            objs.append(box('well', (pl, pw, pd),
                            (px, pocket_y, -pd / 2), M['cover']))
            _punch(tape, box('pk', (pl - 0.3, pw - 0.3, web_t + 1.0),
                             (px, pocket_y, web_t / 2), M['cover']), 'p%d' % k)
        if k < qty:
            objs += make_part(kind, (px, pocket_y, part_z), M)
    objs.append(tape)
    pick_x = -strip_len / 2 + pitch
    return objs, (pick_x, pocket_y, part_z + g['H'])


def build_reel(kind, qty, M):
    """A 7 inch tape reel on its spindle, tape running off into the lane.

    Lanes 1 and 2 are reels, not strips. The silhouette is the point: a
    reel is loaded by threading, a strip by seating. They are not the
    same operation and must not share a picture.
    """
    objs = []
    R = 44.0                       # 7 in reel, scaled to frame with the tape
    HUB = 13.0
    flange = []
    for sy in (-1, 1):
        f = cyl('flange', R * 2, 0.9, (0, sy * 4.6, R + 2.0), M['reel'])
        f.rotation_euler = (math.radians(90), 0, 0)
        flange.append(f)
    objs += flange
    hub = cyl('hub', HUB * 2, 8.4, (0, 0, R + 2.0), M['reel'])
    hub.rotation_euler = (math.radians(90), 0, 0)
    objs.append(hub)
    wound = cyl('wound', R * 1.72, 8.0, (0, 0, R + 2.0), M['paper'])
    wound.rotation_euler = (math.radians(90), 0, 0)
    objs.append(wound)
    objs.append(cyl('spindle', 5.0, 16.0, (0, 0, R + 2.0), M['steel'],
                    axis='X'))

    # the leader: tape coming off the reel and running flat into the lane
    g = PARTS[kind]
    pl, pw, pd = g['pocket']
    lead = box('leader', (56.0, 8.0, 1.10), (R * 0.86 + 28.0, 0, 0.55),
               M['paper'])
    for k in range(10):
        px = R * 0.86 + 6.0 + k * 4.0
        pk = box('pk', (pl, pw, pd + 0.6), (px, 0, 1.10 - pd / 2 + 0.3),
                 M['paper'])
        md = lead.modifiers.new('p%d' % k, 'BOOLEAN')
        md.operation = 'DIFFERENCE'
        md.object = pk
        md.solver = 'EXACT'
        apply_mod(lead, 'p%d' % k)
        bpy.data.objects.remove(pk, do_unlink=True)
        objs += make_part(kind, (px, 0, 1.10 - pd), M)
    for i in range(14):
        sx = R * 0.86 + 2.0 + i * 4.0
        h = cyl('sp', 1.50, 2.0, (sx, 2.75, 0.55), M['paper'])
        md = lead.modifiers.new('s%d' % i, 'BOOLEAN')
        md.operation = 'DIFFERENCE'
        md.object = h
        md.solver = 'EXACT'
        apply_mod(lead, 's%d' % i)
        bpy.data.objects.remove(h, do_unlink=True)
    objs.append(lead)
    objs.append(box('lane_seat', (62.0, 11.6, 3.0),
                    (R * 0.86 + 28.0, 0, -1.5), M['tray']))
    return objs


def add_nozzle(nozzle, at, M, lift=2.6):
    od, idia = NOZZLES[nozzle]
    x, y, z = at
    out = [tube('tip', od, idia, 5.0, (x, y, z + lift + 2.5), M['steel'])]
    out.append(cyl('shank', max(od * 1.9, 3.4), 14.0,
                   (x, y, z + lift + 5.0 + 7.0), M['steel']))
    return out


def world_corners(objs):
    pts = []
    for o in objs:
        if o.type != 'MESH':
            continue
        for c in o.bound_box:
            pts.append(o.matrix_world @ Vector(c))
    return pts


def shoot_window(name, at, width, direction, samples=56):
    """Frame a fixed-width window centred on a point.

    Auto-fit is right for an object whose whole extent is the subject (a
    reel). It is wrong for a strip: fitting all of a 20 mm strip puts a
    2.9 mm part across 2% of the frame, which is how the first pass produced
    pictures you could not identify a component from. Here the window is set
    from the part, not the strip.
    """
    d = Vector(direction).normalized()
    at = Vector(at)
    bpy.ops.object.camera_add(location=at - d * 140.0)
    cam = bpy.context.object
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = width
    _render(name, cam, samples)


def _render(name, cam, samples):
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.filepath = os.path.join(OUT, name + '.png')
    for engine in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE', 'CYCLES'):
        try:
            sc.render.engine = engine
            break
        except TypeError:
            continue
    if sc.render.engine == 'CYCLES':
        sc.cycles.samples = samples
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    print('wrote', sc.render.filepath, flush=True)


def shoot_fit(name, objs, direction, margin=1.14, samples=48):
    """Point an ortho camera down `direction` and size it to FIT the subject.

    Hand-chosen camera numbers are why the first pass framed a reel as a grey
    blob and cropped the nozzle off the top. Here the camera is derived from
    the geometry: build the frame, project every bounding-box corner into it,
    and set ortho_scale from the extents that come back. It cannot crop.

    `focus`, when given, re-centres on a point of interest (the pick pocket)
    while still sizing from the whole subject, so the part is not lost in the
    middle of a long strip.
    """
    d = Vector(direction).normalized()
    pts = world_corners(objs)
    if not pts:
        raise SystemExit('nothing to frame for ' + name)
    centre = sum(pts, Vector((0, 0, 0))) / len(pts)
    radius = max((p - centre).length for p in pts)

    cam_loc = centre - d * (radius * 4.0 + 50.0)
    bpy.ops.object.camera_add(location=cam_loc)
    cam = bpy.context.object
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO'

    mw = cam.matrix_world.inverted()
    xs = [(mw @ p).x for p in pts]
    ys = [(mw @ p).y for p in pts]
    ext_x, ext_y = max(xs) - min(xs), max(ys) - min(ys)
    cam.data.ortho_scale = max(ext_x, ext_y * W / H) * margin
    _render(name, cam, samples)


def lane_figure(lane, label, qty, nozzle, kind_feeder, part, tape_w, pitch):
    clear()
    M = materials()
    setup_world(M)
    name = 'lane%02d' % lane
    if kind_feeder == 'reel':
        objs = build_reel(part, qty, M)
        bevel_all(objs)
        # high three-quarter: the reel's roundness is the whole identity of
        # this feeder kind, so the shot has to show it is a reel at a glance
        shoot_fit(name, objs, (0.62, 0.70, -0.36))
    else:
        objs, pick = build_strip(part, tape_w, pitch, qty, M)
        objs += add_nozzle(nozzle, pick, M)
        bevel_all(objs)
        g = PARTS[part]
        # the window is set from the PART: four part-lengths across, so a
        # SOT-23 and an 0805 both arrive at a size you can identify
        width = max(g['L'] * 5.0, pitch * 2.4, tape_w * 1.5)
        shoot_window(name, (pick[0], pick[1], pick[2] * 0.5), width,
                     (0.34, 0.70, -0.63))


def main():
    for row in LANEMAP:
        lane = row[0]
        if ONLY and str(lane) not in ONLY:
            continue
        print('=== lane', lane, row[1], flush=True)
        lane_figure(*row)


main()
