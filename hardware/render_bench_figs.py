"""To-scale Blender renders of the ESP-FLY bench setup.

Run:  blender -b --python render_bench_figs.py -- <output folder> [fig ...]

HOUSE RULE, same as the LEVIATHAN renders: every load-bearing dimension comes
from a real source and is named below. Anything else is presentation only and
is labelled as such. Nothing about the YY1's screens or menus is modelled,
because I have never seen them and would be inventing them.

Sources
  tray          hardware/strip_feeder.scad (the file the STL was built from)
  board         imu-plus-motor-driver-2-edge_cuts.gbr -> 17.750 x 21.000 x 1.2
  nozzle CN100  NeoDen YY1 manual 4.5.1, via the operator course: 1.8 / 1.0 mm
  datum         Nozzle Height Datum 20.00 mm, Parameters, serial 249
  0805 part     2.00 x 1.25 x 0.45 mm (EIA 0805, nominal)
  8 mm tape     8.00 wide, 4.00 pitch, 1.10 thick paper carrier (EIA-481)
Presentation only: colours, fillets, the cut plane, the nozzle's outer taper.
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.getcwd(), 'renders')
ONLY = set(argv[1:])
os.makedirs(OUT, exist_ok=True)
W, H = 1600, 900

# ---------------------------------------------------------------- dimensions
TRAY_L, TRAY_W, TRAY_H = 112.0, 60.0, 6.0      # strip_feeder.scad
LANES, LANE_PITCH = 4, 13.0
LANE_W, SEAT_D = 8.25, 1.10                     # TAPE_W + TAPE_FIT
LANE_LEN, END_WALL, SIDE_WALL = 100.0, 6.0, 4.0
STOP_H = 1.2
MAG_W, MAG_D, MAG_INSET = 13.0, 1.6, 14.0

TAPE_W_, TAPE_T, TAPE_PITCH = 8.0, 1.10, 4.0    # EIA-481 8 mm paper carrier
POCKET_L, POCKET_W, POCKET_D = 2.20, 1.55, 0.80

PART_L, PART_W, PART_H = 2.00, 1.25, 0.45       # 0805

NOZ_OD, NOZ_ID = 1.80, 1.00                     # CN100
NOZ_BODY_D, NOZ_LEN = 4.0, 22.0
DATUM = 20.00

# ------------------------------------------------------------------- helpers
def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    for block in (bpy.data.meshes, bpy.data.materials):
        for b in list(block):
            if b.users == 0:
                block.remove(b)


def apply_mod(obj, name):
    """Blender 5 refuses modifier_apply unless the object is selected AND
    active. Setting only the active object silently does nothing, which is how
    the first render came out with a flat tray and no lanes."""
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=name)


def mat(name, rgb, rough=0.55, metal=0.0, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if alpha < 1.0:
        b.inputs['Alpha'].default_value = alpha
        m.blend_method = 'BLEND'
    return m


def box(name, size, loc, material):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material)
    return o


def tube(name, od, idia, length, loc, material):
    """A hollow cylinder, for the nozzle tip: the bore is the whole point."""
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


def cut_away(objs, y_keep):
    """Remove everything with y > y_keep so the lane interior is visible.
    A boolean against a big block, not a bisect: bisect leaves an open shell
    with no cut face, which renders as a hole. Presentation only."""
    bpy.ops.mesh.primitive_cube_add(size=1.0,
                                    location=(TRAY_L / 2, y_keep + 200, 0))
    knife = bpy.context.object
    knife.scale = (TRAY_L * 3, 200, 200)
    bpy.ops.object.transform_apply(scale=True)
    for o in list(objs):
        if o.type != 'MESH' or o is knife:
            continue
        m = o.modifiers.new('cut', 'BOOLEAN')
        m.operation = 'DIFFERENCE'
        m.object = knife
        m.solver = 'EXACT'
        apply_mod(o, 'cut')
    bpy.data.objects.remove(knife, do_unlink=True)


# --------------------------------------------------------------- the subject
def build_tray(with_tape=True, with_nozzle=True):
    grey = mat('tray_pla', (0.30, 0.33, 0.38), rough=0.6)
    black = mat('magnet', (0.07, 0.07, 0.08), rough=0.9)
    paper = mat('tape', (0.80, 0.70, 0.46), rough=0.9)
    partm = mat('part0805', (0.12, 0.11, 0.10), rough=0.4)
    steel = mat('nozzle', (0.33, 0.34, 0.37), rough=0.3, metal=0.9)

    parts = []
    # tray body as a slab, with each lane cut into it
    body = box('tray', (TRAY_L, TRAY_W, TRAY_H),
               (TRAY_L / 2, TRAY_W / 2, TRAY_H / 2), grey)
    parts.append(body)

    lane_y = []
    for i in range(LANES):
        y = SIDE_WALL + LANE_PITCH / 2 + i * LANE_PITCH
        lane_y.append(y)
        # the seat: a cut, so model it as a negative we boolean away
        cut = box('cut%d' % i, (LANE_LEN, LANE_W, SEAT_D + 1),
                  (END_WALL + LANE_LEN / 2, y, TRAY_H - SEAT_D + (SEAT_D + 1) / 2),
                  grey)
        m = body.modifiers.new('lane%d' % i, 'BOOLEAN')
        m.operation = 'DIFFERENCE'
        m.object = cut
        m.solver = 'EXACT'
        apply_mod(body, 'lane%d' % i)
        bpy.data.objects.remove(cut, do_unlink=True)
        # end stop
        parts.append(box('stop%d' % i, (1.2, LANE_W, SEAT_D + STOP_H),
                         (END_WALL + LANE_LEN - 0.6, y,
                          TRAY_H - SEAT_D + (SEAT_D + STOP_H) / 2 - 0.2), grey))

    # magnet strips underneath
    for sy in (MAG_INSET + MAG_W / 2, TRAY_W - MAG_INSET - MAG_W / 2):
        parts.append(box('mag', (TRAY_L, MAG_W, MAG_D),
                         (TRAY_L / 2, sy, MAG_D / 2), black))

    picked = None
    if with_tape:
        # tape in the two front lanes only, so the empty lanes read as empty
        for li in (0, 1):
            y = lane_y[li]
            z0 = TRAY_H - SEAT_D
            t = box('tape%d' % li, (LANE_LEN - 4, TAPE_W_, TAPE_T),
                    (END_WALL + (LANE_LEN - 4) / 2, y, z0 + TAPE_T / 2), paper)
            # punch the pockets and drop a part in each
            n = int((LANE_LEN - 12) / TAPE_PITCH)
            for k in range(n):
                x = END_WALL + 4 + k * TAPE_PITCH
                pk = box('pk', (POCKET_L, POCKET_W, POCKET_D + 0.4),
                         (x, y, z0 + TAPE_T - POCKET_D / 2 + 0.2), paper)
                md = t.modifiers.new('p%d' % k, 'BOOLEAN')
                md.operation = 'DIFFERENCE'
                md.object = pk
                md.solver = 'EXACT'
                apply_mod(t, 'p%d' % k)
                bpy.data.objects.remove(pk, do_unlink=True)
                if li == 0 and k == 1:
                    continue           # the pocket the nozzle is about to take
                parts.append(box('part', (PART_L, PART_W, PART_H),
                                 (x, y, z0 + TAPE_T - POCKET_D + PART_H / 2),
                                 partm))
            parts.append(t)
        picked = (END_WALL + 4 + TAPE_PITCH, lane_y[0],
                  TRAY_H - SEAT_D + TAPE_T - POCKET_D + PART_H)

    if with_nozzle and picked:
        x, y, z = picked
        parts.append(tube('nozzle_tip', NOZ_OD, NOZ_ID, 6.0,
                          (x, y, z + 3.0), steel))
        parts.append(box('nozzle_body', (NOZ_BODY_D, NOZ_BODY_D, NOZ_LEN),
                         (x, y, z + 6.0 + NOZ_LEN / 2), steel))
        # the part being lifted
        parts.append(box('part_picked', (PART_L, PART_W, PART_H),
                         (x, y, z - PART_H / 2), partm))
    return parts, picked


# ------------------------------------------------------------------ scene io
def setup_world():
    w = bpy.data.worlds.new('w') if not bpy.data.worlds else bpy.data.worlds[0]
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.80, 0.83, 0.86, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.1
    # The scene is modelled in millimetres but Blender reads a unit as a metre,
    # so lamp power has to suit a 112-unit object, not a 112-metre one.
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 0.001
    bpy.context.scene.unit_settings.length_unit = 'MILLIMETERS'

    bpy.ops.object.light_add(type='AREA', location=(40, -80, 90))
    key = bpy.context.object
    key.data.energy = 6000
    key.data.size = 90
    key.rotation_euler = (math.radians(32), 0, math.radians(24))

    bpy.ops.object.light_add(type='AREA', location=(-60, 30, 55))
    fill = bpy.context.object
    fill.data.energy = 1400
    fill.data.size = 120

    # a floor, so the part casts a shadow and the eye can read height
    bpy.ops.mesh.primitive_plane_add(size=600, location=(TRAY_L / 2, TRAY_W / 2, 0))
    bpy.context.object.data.materials.append(
        mat('floor', (0.52, 0.54, 0.57), rough=0.95))


def shoot(name, cam_loc, look_at, ortho_scale=None):
    bpy.ops.object.camera_add(location=cam_loc)
    cam = bpy.context.object
    d = Vector(look_at) - Vector(cam_loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho_scale
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.film_transparent = False
    sc.render.filepath = os.path.join(OUT, name + '.png')
    for engine in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE', 'CYCLES'):
        try:
            sc.render.engine = engine
            break
        except TypeError:
            continue
    if sc.render.engine == 'CYCLES':
        sc.cycles.samples = 64
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    print('wrote', sc.render.filepath, flush=True)


FIGS = {}


def fig(name):
    def deco(fn):
        FIGS[name] = fn
        return fn
    return deco


@fig('tray_loaded_3q')
def _f1():
    clear(); setup_world(); build_tray()
    shoot('tray_loaded_3q', (-55, -95, 70), (56, 30, 3))


@fig('tray_cut')
def _f2():
    clear(); setup_world()
    parts, picked = build_tray()
    cut_away([o for o in parts if o.type == 'MESH'],
             SIDE_WALL + LANE_PITCH / 2 + 4.3)
    shoot('tray_cut', (40, -70, 26), (26, 6, 4))


@fig('pick_point')
def _f3():
    """Close on the nozzle, the pocket and the part. This is the geometry the
    pick-height number is describing."""
    clear(); setup_world()
    parts, picked = build_tray()
    cut_away([o for o in parts if o.type == 'MESH'],
             SIDE_WALL + LANE_PITCH / 2 + 4.3)
    x, y, z = picked
    shoot('pick_point', (x - 14, y - 26, z + 14), (x, y, z + 1), ortho_scale=26)


def main():
    for name, fn in FIGS.items():
        if ONLY and name not in ONLY:
            continue
        print('=== figure', name, flush=True)
        fn()


main()
