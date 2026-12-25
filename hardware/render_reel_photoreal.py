"""Photoreal figure of a TAPE REEL feeding a lane on the NeoDen YY1.

    blender -b --python render_reel_photoreal.py -- <out.png> [samples]

WHY THIS IS A DIFFERENT PICTURE FROM A STRIP
Lanes 1 and 2 are reels. Lanes 53 to 62 are cut strips in a printed tray.
The 9 December cut of the film showed step 23 (lane 2, a reel) and step 27
(lane 56, a strip) the same photograph, which tells the operator the two
jobs are the same. They are not: a strip is seated flat in a lane you can
see, a reel is threaded.

WHAT THE GEOMETRY ACTUALLY IS - manual p25, "4.2 Install the Tape Reel"
The first version of this figure, drawn here from imagination, stood a reel
on the bench beside the tray with the tape running in horizontally. That is
wrong in every particular. From the photograph on p25:

  - the reel hangs on a HORIZONTAL ROD through its hub, in the magazine
    compartment BELOW the deck, with black comb racks spacing the reels
  - the tape leaves the front of the reel and runs very nearly VERTICALLY
    UP, past the edge of the deck
  - at the top it turns over and runs horizontally into the feeder lane
  - the reel is WHITE translucent plastic, not black
  - the feeder bank above is dark, with a comb of white latches along it
    ("Press here to unlock the feeder easily", p26)

That vertical run is the whole point of the picture. It is why a reel has to
be threaded and tensioned and a strip does not, and it is why the two
operations needed two pictures.

The tape path is built as a real swept strip - vertical, then a quarter
arc, then horizontal - rather than faked with a flat rectangle, because the
bend over the deck edge is the part an operator has to get right.
"""
import bpy, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0]
SAMPLES = int(argv[1]) if len(argv) > 1 else 160

MM = 0.001
W, H = 1400, 1050

# --- scene dimensions, mm -------------------------------------------------
DECK_Z = 0.0              # top face of the deck plate
DECK_T = 6.0
REEL_R = 44.0             # see note on scale below
REEL_W = 9.0
HUB_R = 13.0
REEL_CZ = -70.0           # hub centre, below the deck
TAPE_W = 8.0
TAPE_T = 1.05
BEND_R = 7.0              # radius the tape turns over the deck edge
DECK_EDGE = 0.0           # x of the deck's front edge
LANE_END = 104.0           # how far into the bank the tape runs

# The reel is drawn at 44 mm radius. A real 7 inch reel is 89 mm. At true
# scale the reel is taller than the whole deck assembly and the threading
# path - the thing this figure exists to show - becomes a sliver. This is
# the only presentational dimension in the figure; everything else is real.


def wipe():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()


_M = {}


def mat(name, base, rough, metal=0.0, trans=0.0):
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if trans:
        b.inputs['Transmission Weight'].default_value = trans
        b.inputs['IOR'].default_value = 1.46
    _M[name] = m
    return m


def box(size, loc, material):
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    o = bpy.context.object
    o.scale = tuple(s * MM for s in size)
    o.location = tuple(c * MM for c in loc)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material)
    return o


def cyl(radius, depth, loc, material, axis='Y', verts=96):
    rot = {'Y': (math.radians(90), 0, 0),
           'X': (0, math.radians(90), 0),
           'Z': (0, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(
        radius=radius * MM, depth=depth * MM, vertices=verts,
        location=tuple(c * MM for c in loc), rotation=rot)
    o = bpy.context.object
    o.data.materials.append(material)
    return o


def annulus(outer, inner, width, loc, material):
    o = cyl(outer, width, loc, material)
    cut = cyl(inner, width * 4, loc, material)
    md = o.modifiers.new('ring', 'BOOLEAN')
    md.operation = 'DIFFERENCE'
    md.object = cut
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier='ring')
    bpy.data.objects.remove(cut, do_unlink=True)
    # a boolean leaves every face pointing at slot 0; see lane_parts._annulus
    o.data.materials.clear()
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.material_index = 0
    return o


def tape_path():
    """(x, z) points for the threading path, reel tangent to lane.

    The tape leaves the rightmost point of the reel, where the tangent is
    vertical, so the run really is straight up - that is not a drawing
    convention, it falls out of the geometry on p25.
    """
    x0 = REEL_R                      # tangent point, reel centre at x = 0
    pts = [(x0, REEL_CZ + 0.0)]
    z_turn = DECK_Z - BEND_R
    steps = 14
    for i in range(1, steps + 1):    # straight up
        pts.append((x0, REEL_CZ + (z_turn - REEL_CZ) * i / steps))
    cx, cz = x0 + BEND_R, z_turn     # arc centre, turning up -> +x
    for i in range(1, 13):
        a = math.pi - (math.pi / 2) * i / 12
        pts.append((cx + BEND_R * math.cos(a), cz + BEND_R * math.sin(a)))
    pts.append((LANE_END, DECK_Z))
    return pts


def build_tape(material):
    """Sweep the path into a strip TAPE_W wide and TAPE_T thick."""
    pts = tape_path()
    verts, faces = [], []
    half = TAPE_W / 2
    for (x, z) in pts:
        verts += [(x * MM, -half * MM, z * MM),
                  (x * MM, half * MM, z * MM),
                  (x * MM, -half * MM, (z - TAPE_T) * MM),
                  (x * MM, half * MM, (z - TAPE_T) * MM)]
    n = len(pts)
    for i in range(n - 1):
        a, b = i * 4, (i + 1) * 4
        faces += [(a, a + 1, b + 1, b),            # top
                  (a + 2, b + 2, b + 3, a + 3),    # bottom
                  (a, b, b + 2, a + 2),            # near edge
                  (a + 1, a + 3, b + 3, b + 1)]    # far edge
    me = bpy.data.meshes.new('tape')
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new('tape', me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    return o


def world():
    w = bpy.data.worlds.new('studio')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    grad = nt.nodes.new('ShaderNodeTexGradient')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    mp = nt.nodes.new('ShaderNodeMapping')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp.inputs['Rotation'].default_value = (math.radians(90), 0, 0)
    ramp.color_ramp.elements[0].color = (0.035, 0.038, 0.045, 1)
    ramp.color_ramp.elements[1].color = (0.330, 0.355, 0.395, 1)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], grad.inputs['Vector'])
    nt.links.new(grad.outputs['Color'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.40


def light(name, loc, target, size, power):
    bpy.ops.object.light_add(type='AREA', location=loc)
    o = bpy.context.object
    o.name = name
    o.data.size = size
    o.data.energy = power
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o


def main():
    wipe()
    white_pla = mat('reel plastic', (0.560, 0.575, 0.585), 0.42)
    paper = mat('paper tape', (0.400, 0.310, 0.155), 0.90)
    steel = mat('steel', (0.540, 0.550, 0.565), 0.22, 1.0)
    deck = mat('deck', (0.300, 0.298, 0.288), 0.55)
    dark = mat('feeder block', (0.022, 0.023, 0.026), 0.62)
    latch = mat('latch', (0.480, 0.490, 0.495), 0.48)

    # --- magazine below the deck -----------------------------------------
    box((230, 150, 4), (70, 0, REEL_CZ - 62), dark)          # magazine floor
    for sy in (-34, 34):                                      # comb racks
        for k in range(10):
            box((3, 26, 2.4), (-20 + k * 9, sy, REEL_CZ - 56), dark)

    # --- the reel on its rod ---------------------------------------------
    cyl(3.0, 150, (0, 0, REEL_CZ), steel, verts=32)           # spindle rod
    annulus(REEL_R * 0.86, HUB_R, REEL_W - 1.6, (0, 0, REEL_CZ), paper)
    for sy in (-REEL_W / 2, REEL_W / 2):
        annulus(REEL_R, REEL_R * 0.70, 1.1, (0, sy, REEL_CZ), white_pla)
        annulus(REEL_R * 0.66, HUB_R * 0.98, 0.9, (0, sy, REEL_CZ), white_pla)
    cyl(HUB_R, REEL_W, (0, 0, REEL_CZ), white_pla)

    # --- deck, feeder block, latch comb ----------------------------------
    box((130, 150, DECK_T), (DECK_EDGE + 65, 0, DECK_Z - DECK_T / 2), deck)
    # The lane the tape actually runs in: two rails either side of an
    # 8.5 mm channel, not a pair of distant bars. The tape has to be seen
    # arriving INSIDE something.
    for sy in (-6.75, 6.75):
        box((124, 5.0, 7), (DECK_EDGE + 66, sy, DECK_Z + 3.5), dark)
    for sy in (-20, 20):                      # the neighbouring lanes
        box((124, 5.0, 7), (DECK_EDGE + 66, sy, DECK_Z + 3.5), dark)
    for k in range(7):                        # the white unlock latches
        box((7, 9, 5), (DECK_EDGE + 24 + k * 16, 31, DECK_Z + 9), latch)

    build_tape(paper)

    # --- framing ----------------------------------------------------------
    world()
    focus = Vector((0.026, 0.0, -0.034))
    light('key',  (focus.x - 0.10, focus.y - 0.34, focus.z + 0.26), focus,
          0.34, 3.2)
    light('fill', (focus.x + 0.30, focus.y - 0.20, focus.z + 0.04), focus,
          0.45, 0.90)
    light('rim',  (focus.x - 0.04, focus.y + 0.30, focus.z + 0.16), focus,
          0.32, 1.30)

    LENS, SENSOR = 80.0, 36.0
    fov_w = 0.250                   # reel plus the full threading run
    dist = fov_w * LENS / SENSOR
    # A REEL AND ITS TAPE CANNOT BOTH BE SHOT BROADSIDE.
    # The reel's flanges face along y; the tape's broad face, on the vertical
    # run, faces along x. They are at right angles. Side on gave a correct
    # reel and a tape one pixel wide that read as a wire. Forty-five degrees
    # foreshortens both and loses neither.
    # Camera must stand IN FRONT of the deck edge (-x). Behind it, the deck
    # slab is between the lens and both the reel and the vertical run, and
    # all that survives is a tan rectangle lying on the deck.
    v = Vector((0.70, 0.62, -0.35))
    v.normalize()
    cam_loc = focus - v * dist
    bpy.ops.object.camera_add(location=cam_loc)
    c = bpy.context.object
    d = focus - cam_loc
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    c.data.clip_start = 0.001
    c.data.clip_end = 10.0
    c.data.lens = LENS
    c.data.dof.use_dof = True
    c.data.dof.focus_distance = d.length
    c.data.dof.aperture_fstop = 9.0
    bpy.context.scene.camera = c

    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
            try:
                prefs.compute_device_type = kind
            except TypeError:
                continue
            prefs.get_devices()
            if [x for x in prefs.devices if x.type == kind]:
                for x in prefs.devices:
                    x.use = (x.type == kind)
                sc.cycles.device = 'GPU'
                break
    except Exception as e:
        print('gpu probe failed, CPU:', e)

    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = OUT
    try:
        sc.view_settings.view_transform = 'AgX'
    except TypeError:
        pass
    print('DBG dist_mm', round(dist / MM, 1), flush=True)
    bpy.ops.render.render(write_still=True)
    print('wrote', OUT, flush=True)


main()
