"""Real component silhouettes for the lane figures, built in Blender.

WHY THE PARTS ARE NOT IN THE SCAD
---------------------------------
bench_scene.scad models every component as one cube, PART_L x PART_W x PART_H.
That is fine for the pick-height figure, where the subject is the geometry of
the pick and the part is just "a thing in a pocket". It is useless for a
per-lane figure, because the entire job of those is to let the operator tell a
SOT-23 from an 0805 from a QFN at a glance. Twelve differently-sized grey
cubes is the same failure as twelve copies of one photograph, only subtler.

So the division is:
    bench_scene.scad   the lane, the tape, the pocket, the nozzle  (exact CAD)
    this module        what is sitting in the pocket               (exact body)

Both end up in the same Cycles scene at true scale, so nothing is a drawing.

DIMENSIONS, manufacturer nominal
    0805 chip     2.00 x 1.25 x 0.45      EIA 0805
    0805 LED      2.00 x 1.25 x 0.80      lens proud of the base
    SOD-323       1.70 x 1.25 x 0.95      1N4148WS-7-F, Diodes Inc
    SOT-23        2.90 x 1.30 x 1.10      SI2300 / KSI2300DS, body only
    QFN-24        4.00 x 4.00 x 0.90      MPU-6050, InvenSense

Albedos are LINEAR. AgX lifts and desaturates; a value that looks right in a
colour picker comes out washed. Same rule as render_photoreal.py.
"""
import math

# bpy is imported lazily, not at module scope. The build driver
# (build_lane_figs.py) runs under plain CPython and needs SPECS, POCKET and
# TAPE to drive the OpenSCAD exports; only the geometry functions below need
# Blender. Importing bpy up here made the driver unrunnable outside Blender.
bpy = None


def _bpy():
    global bpy
    if bpy is None:
        import bpy as _b
        bpy = _b
    return bpy


MM = 0.001

SPECS = {
    'chip': dict(L=2.00, W=1.25, H=0.45),
    'ledg': dict(L=2.00, W=1.25, H=0.80),
    'ledr': dict(L=2.00, W=1.25, H=0.80),
    'ledw': dict(L=2.00, W=1.25, H=0.80),
    'sod':  dict(L=1.70, W=1.25, H=0.95),
    'sot':  dict(L=2.90, W=1.30, H=1.10),
    'qfn':  dict(L=4.00, W=4.00, H=0.90),
}

# pocket depth each body needs, mm. Drives the OpenSCAD export too.
POCKET = {
    'chip': (2.20, 1.55, 0.80),
    'ledg': (2.20, 1.55, 1.00),
    'ledr': (2.20, 1.55, 1.00),
    'ledw': (2.20, 1.55, 1.00),
    'sod':  (2.10, 1.60, 1.20),
    'sot':  (3.20, 1.70, 1.40),
    'qfn':  (4.30, 4.30, 1.20),
}

TAPE = {                       # (tape width, pitch) mm, EIA-481
    'chip': (8.0, 4.0), 'ledg': (8.0, 4.0), 'ledr': (8.0, 4.0),
    'ledw': (8.0, 4.0), 'sod': (8.0, 4.0), 'sot': (8.0, 4.0),
    'qfn': (12.0, 8.0),
}

_MATS = {}


def _m(name, base, rough, metal=0.0, emit=0.0):
    if name in _MATS:
        return _MATS[name]
    m = _bpy().data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*base, 1.0)
        b.inputs['Emission Strength'].default_value = emit
    _MATS[name] = m
    return m


def mats():
    return dict(
        body=_m('part body', (0.0090, 0.0090, 0.0105), 0.52),
        epoxy=_m('epoxy black', (0.0060, 0.0060, 0.0070), 0.40),
        term=_m('termination', (0.520, 0.530, 0.545), 0.26, 1.0),
        ledbase=_m('led base', (0.520, 0.505, 0.470), 0.58),
        green=_m('led green', (0.020, 0.300, 0.055), 0.18, emit=0.8),
        red=_m('led red', (0.350, 0.020, 0.018), 0.18, emit=0.8),
        white=_m('led white', (0.620, 0.620, 0.600), 0.18, emit=0.7),
        ink=_m('marking', (0.350, 0.355, 0.360), 0.75),
    )


def _box(size, loc, material):
    b = _bpy()
    b.ops.mesh.primitive_cube_add(size=1.0,
                                  location=tuple(v * MM for v in loc))
    o = b.context.object
    o.scale = tuple(s * MM / 2 for s in size)
    b.ops.object.transform_apply(scale=True)
    o.data.materials.append(material)
    return o


def _cyl(d, h, loc, material):
    b = _bpy()
    b.ops.mesh.primitive_cylinder_add(radius=d * MM / 2, depth=h * MM,
                                      vertices=32,
                                      location=tuple(v * MM for v in loc))
    o = b.context.object
    o.data.materials.append(material)
    return o


def build(kind, x, y, z, M, rot=0.0):
    """One component, true size, sitting with its underside on z (mm).

    Returns the objects so the caller can bevel and shade them with
    everything else.
    """
    g = SPECS[kind]
    out = []

    if kind == 'chip':
        out.append(_box((g['L'] * 0.70, g['W'], g['H']),
                        (x, y, z + g['H'] / 2), M['body']))
        for sx in (-1, 1):
            out.append(_box((g['L'] * 0.15, g['W'], g['H'] * 1.02),
                            (x + sx * g['L'] * 0.425, y, z + g['H'] / 2),
                            M['term']))

    elif kind in ('ledg', 'ledr', 'ledw'):
        col = {'ledg': M['green'], 'ledr': M['red'], 'ledw': M['white']}[kind]
        out.append(_box((g['L'] * 0.70, g['W'], g['H'] * 0.45),
                        (x, y, z + g['H'] * 0.225), M['ledbase']))
        out.append(_box((g['L'] * 0.56, g['W'] * 0.80, g['H'] * 0.58),
                        (x, y, z + g['H'] * 0.71), col))
        for sx in (-1, 1):
            out.append(_box((g['L'] * 0.15, g['W'], g['H'] * 0.45),
                            (x + sx * g['L'] * 0.425, y, z + g['H'] * 0.225),
                            M['term']))
        # cathode chamfer: the end that faces the band on the board
        out.append(_box((g['L'] * 0.10, g['W'] * 0.55, 0.05),
                        (x - g['L'] * 0.30, y, z + g['H'] * 0.46), M['ink']))

    elif kind == 'sod':
        out.append(_box((g['L'], g['W'], g['H'] * 0.74),
                        (x, y, z + 0.08 + g['H'] * 0.37), M['epoxy']))
        out.append(_box((g['L'] * 0.14, g['W'] * 1.005, g['H'] * 0.74),
                        (x - g['L'] * 0.355, y, z + 0.08 + g['H'] * 0.37),
                        M['term']))                      # cathode band
        for sx in (-1, 1):
            # overlaps the body bottom at z + 0.08, same reason as the SOT-23
            out.append(_box((0.42, g['W'] * 0.72, 0.16),
                            (x + sx * (g['L'] / 2 + 0.08), y, z + 0.08),
                            M['term']))

    elif kind == 'sot':
        out.append(_box((g['L'], g['W'], g['H'] * 0.78),
                        (x, y, z + 0.20 + g['H'] * 0.39), M['epoxy']))
        # 3 gull-wing leads: two one side, one the other. The asymmetry is
        # how you tell a SOT-23 the right way round in a pocket.
        for sx, sy in ((-0.95, -1), (0.95, -1), (0.0, 1)):
            # foot on the tape, then a riser that OVERLAPS the body bottom
            # (which sits at z + 0.20). Leaving a gap here made the leads
            # render as three silver specks floating beside the part.
            out.append(_box((0.50, 0.46, 0.14),
                            (x + sx, y + sy * (g['W'] / 2 + 0.20), z + 0.07),
                            M['term']))
            out.append(_box((0.46, 0.30, 0.30),
                            (x + sx, y + sy * (g['W'] / 2 + 0.02),
                             z + 0.19), M['term']))

    elif kind == 'qfn':
        out.append(_box((g['L'], g['W'], g['H']),
                        (x, y, z + g['H'] / 2), M['epoxy']))
        # pin-1 dot. Sheet 7: get this wrong and the drone does not know
        # which way is up.
        out.append(_cyl(0.60, 0.06,
                        (x - g['L'] * 0.32, y + g['W'] * 0.32,
                         z + g['H'] + 0.02), M['ink']))
        for i in range(6):
            px = x - g['L'] / 2 + 0.58 + i * 0.57
            for sy in (-1, 1):
                out.append(_box((0.25, 0.42, 0.07),
                                (px, y + sy * (g['W'] / 2 - 0.21), z + 0.035),
                                M['term']))
            py = y - g['W'] / 2 + 0.58 + i * 0.57
            for sx in (-1, 1):
                out.append(_box((0.42, 0.25, 0.07),
                                (x + sx * (g['L'] / 2 - 0.21), py, z + 0.035),
                                M['term']))

    if rot:
        for o in out:
            o.rotation_euler = (0, 0, math.radians(rot))
    return out


# ---------------------------------------------------------------- the reel
def _annulus(outer, inner, width, cx, cy, cz, mat):
    """A flat ring standing in the XZ plane, spinning about Y.

    A reel flange is a ring, not a disc, and that matters: the first attempt
    drew solid discs, which hid the wound tape completely and rendered as a
    blank grey circle the size of the whole tray. Through the window you see
    the wound tape and the hub, which is what makes a reel look like a reel.
    """
    b = _bpy()
    rot = (math.radians(90), 0, 0)      # cylinder axis Z -> Y
    b.ops.mesh.primitive_cylinder_add(
        radius=outer * MM, depth=width * MM, vertices=96,
        location=(cx * MM, cy * MM, cz * MM), rotation=rot)
    o = b.context.object
    b.ops.mesh.primitive_cylinder_add(
        radius=inner * MM, depth=width * MM * 4, vertices=96,
        location=(cx * MM, cy * MM, cz * MM), rotation=rot)
    cutter = b.context.object
    md = o.modifiers.new('ring', 'BOOLEAN')
    md.operation = 'DIFFERENCE'
    md.object = cutter
    b.context.view_layer.objects.active = o
    b.ops.object.modifier_apply(modifier='ring')
    b.data.objects.remove(cutter, do_unlink=True)
    # A BOOLEAN LEAVES THE FACES POINTING AT SLOT 0.
    # Appending the material after the modifier put it in slot 1 while every
    # face still indexed slot 0, which is empty - so the reel rendered in
    # Blender's default 0.8 grey no matter what albedo was asked for. It
    # looked like a lighting problem and was not.
    o.data.materials.clear()
    o.data.materials.append(mat)
    for poly in o.data.polygons:
        poly.material_index = 0
    return o


def _cyl(radius, width, cx, cy, cz, mat):
    b = _bpy()
    b.ops.mesh.primitive_cylinder_add(
        radius=radius * MM, depth=width * MM, vertices=96,
        location=(cx * MM, cy * MM, cz * MM),
        rotation=(math.radians(90), 0, 0))
    o = b.context.object
    o.data.materials.append(mat)
    return o


def build_reel(cx, y, z_tape, lane_x, tape_w,
               radius=44.0, hub=13.0, width=9.0):
    """A tape reel standing at the feeding end of the lane, tape running in.

    WHY LANES 1 AND 2 NEED THIS AND THE OTHER TEN DO NOT
    Lanes 1 and 2 are tape reels; 53-62 are cut strips sitting in the tray.
    They are loaded by different operations - a reel is threaded and
    tensioned, a strip is seated - and SETUP_MAP section 2 teaches them
    separately. The 9 December cut showed step 23 (lane 2, reel) and step 27
    (lane 56, strip) the SAME picture, which tells the operator they are the
    same job. They are not.

    The reel stands on the bench so its lowest point is exactly tape height,
    and a leader runs from there into the lane. That is the whole claim of
    the figure: this lane is fed from a reel, and the tape arrives flat.

    radius 44 mm is the one presentational number in these figures. A real
    7 inch reel is 89 mm in radius - twice this - and at true scale it fills
    the frame and hides the lane it is supposed to be feeding. Flagged here
    rather than hidden, because every other dimension in this file is real.
    """
    b = _bpy()
    out = []
    plastic = _m('reel plastic', (0.021, 0.023, 0.029), 0.55)
    wound = _m('wound tape', (0.330, 0.258, 0.130), 0.88)
    steel = _m('spindle', (0.520, 0.530, 0.545), 0.26, 1.0)

    cz = z_tape + radius                 # lowest point of the reel = tape height

    # wound tape first, so the flanges read as rings in front of it
    out.append(_annulus(radius * 0.86, hub, width - 1.6, cx, y, cz, wound))
    for sy in (-width / 2, width / 2):
        out.append(_annulus(radius, radius * 0.66, 1.1, cx, y + sy, cz,
                            plastic))
        out.append(_annulus(radius * 0.62, hub * 0.98, 0.9, cx, y + sy, cz,
                            plastic))
    out.append(_cyl(hub, width, cx, y, cz, plastic))
    out.append(_cyl(2.5, width + 16.0, cx, y, cz, steel))

    # the leader: tape off the bottom of the reel, flat into the lane
    run = lane_x - cx
    if run > 1.0:
        out.append(_box((run, tape_w, 1.10),
                        (cx + run / 2, y, z_tape + 0.55), wound))
    return out


def build_cover_film(x_peel, x_end, y, z_top, tape_w, M=None):
    """The clear cover film, peeled back at x_peel.

    WHY IT IS IN THE PICTURE AT ALL
    Manual p27, step 2 of the Short Tape Feeder procedure, is three words:
    "Tear the strip film carefully." Step 24 of the film teaches it in
    narration - "Tear the cover film back carefully" - and then shows a
    picture with no film in it, on the step that says it is teaching the
    method for all ten strips. A part cannot be picked through the film and
    the operator has no picture of what peeled looks like.

    WHERE IT SITS, which is not down the middle.
    bench_scene.scad punches the sprocket holes at y - TAPE_W/2 + 1.75, so
    they run along the NEAR edge and the pockets sit centred. Real 8 mm
    cover tape is about 5.4 mm wide and is sealed over the pockets with the
    sprocket row left clear, so the film is offset toward the far edge and
    is NOT the full width of the carrier. Centring it would cover the
    sprocket holes, which is both wrong and the exact detail that tells an
    operator which way round the strip goes.
    """
    b = _bpy()
    film_w = max(tape_w - 2.6, 2.0)
    cy = y + tape_w / 2 - film_w / 2          # flush with the far edge
    # ALPHA, NOT TRANSMISSION.
    # Transmission Weight is the right socket and it was being set, but
    # refraction through a 60 micron ribbon built from quads depends on
    # clean manifold normals, and this strip has none - it rendered as
    # opaque white paper and hid the pockets it is supposed to reveal.
    # Alpha gives a thin clear film with a visible edge and a sheen, and
    # does not care about the solid being watertight.
    mat = _m('cover film', (0.780, 0.800, 0.810), 0.10)
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Alpha'].default_value = 0.26
    bsdf.inputs['Specular IOR Level'].default_value = 0.6

    t = 0.06                                   # film is thin; 60 microns
    # path in (x, z): the lifted flap, the fold at the peel line, then the
    # still-sealed run ahead of it
    pts = [(x_peel - 11.0, z_top + 7.6),
           (x_peel - 6.4, z_top + 4.6),
           (x_peel - 3.0, z_top + 2.1)]
    for i in range(1, 7):                      # fold radius ~1.2 mm
        a = math.radians(140 - 50 * i / 6.0)
        pts.append((x_peel - 1.2 + 1.2 * math.cos(a),
                    z_top + 1.2 + 1.2 * math.sin(a)))
    pts += [(x_peel + 1.0, z_top + 0.02), (x_end, z_top + 0.02)]

    verts, faces = [], []
    half = film_w / 2
    for (x, z) in pts:
        verts += [(x * MM, (cy - half) * MM, z * MM),
                  (x * MM, (cy + half) * MM, z * MM),
                  (x * MM, (cy - half) * MM, (z - t) * MM),
                  (x * MM, (cy + half) * MM, (z - t) * MM)]
    for i in range(len(pts) - 1):
        a, c = i * 4, (i + 1) * 4
        faces += [(a, a + 1, c + 1, c), (a + 2, c + 2, c + 3, a + 3),
                  (a, c, c + 2, a + 2), (a + 1, a + 3, c + 3, c + 1)]
    me = b.data.meshes.new('cover film')
    me.from_pydata(verts, [], faces)
    me.update()
    me.validate()
    o = b.data.objects.new('cover film', me)
    b.context.collection.objects.link(o)
    o.data.materials.append(mat)
    return [o]
