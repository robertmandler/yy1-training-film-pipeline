"""Photoreal Cycles render of ONE feeder lane, loaded with its real part.

Run (via build_lane_figs.py, which does the OpenSCAD exports first):
    blender -b --python render_lane_photoreal.py -- <stldir> <prefix> <out.png>
            <part kind> [samples]

WHERE THE GEOMETRY COMES FROM
-----------------------------
    bench_scene.scad -> STL    the lane, the tape, the pocket, the nozzle
    lane_parts.py              the component sitting in the pocket

The scad models every component as one cube, which is right for the
pick-height figure and useless here: the whole job of a per-lane figure is to
let the operator tell a SOT-23 from an 0805 from a QFN at a glance. So the
lane comes from CAD and the body comes from lane_parts, both at true scale in
the same Cycles scene. Nothing in the frame is a drawing.

THREE THINGS THAT MAKE IT READ AS A PHOTOGRAPH, all inherited from
render_photoreal.py, which produced renders/photoreal_pick.png:

  1. True scale. STLs are millimetres, Blender units are metres, so
     everything is scaled by 0.001. Light falloff and depth of field only
     behave at real scale.
  2. A 0.08 mm bevel on every edge. Nothing real has a sharp edge and the
     specular line along each one does more than any texture.
  3. A real lens with real depth of field.

TWO TRAPS THIS FILE HAS ALREADY FALLEN INTO, both of which render a frame
that is uniformly grey and tell you nothing about which one you hit:

  * THE NEAR CLIP. Blender's default camera clip_start is 0.1 m. This subject
    is 3 mm across with the camera 38 mm from it, so the entire scene sat
    inside the near plane and was clipped away. Geometry, lights and exposure
    were all correct and no amount of adjusting them would ever have helped.
  * EXPOSURE. Watts here look absurdly small and are right. Inverse square is
    brutal at macro distance; the numbers from the 112 mm tray shot are
    roughly direct sunlight at 80 mm and blow the frame to white.

Albedos are LINEAR, not sRGB. AgX lifts and desaturates.
"""
import bpy, math, os, sys
from mathutils import Vector

HW = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HW)
import lane_parts as LP

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
STLDIR, PREFIX, OUT, KIND = argv[0], argv[1], argv[2], argv[3]
SAMPLES = int(argv[4]) if len(argv) > 4 else 128
FEEDER = argv[5] if len(argv) > 5 else 'strip'      # 'strip' | 'reel'
QTY = int(argv[6]) if len(argv) > 6 else 0          # parts actually loaded
MODE = argv[7] if len(argv) > 7 else 'pick'        # 'pick' | 'load'

MM = 0.001
BEVEL = 0.00008
W, H = 1600, 900

# --- constants mirrored from bench_scene.scad. If that file changes, so must
# --- these: they are what places the parts in the pockets the STL has cut.
TRAY_H, SEAT_D, TAPE_T = 6.0, 1.10, 1.10
SIDE_WALL, LANE_PITCH, END_WALL = 4.0, 13.0, 6.0
# Which pocket the nozzle is taking. Derived from the quantity, not fixed:
# it used to be pocket 6, which for lane 58 - one MPU-6050 - put the nozzle
# over empty tape six pockets past the only part there is. Picking from the
# middle of the loaded run also keeps tape on both sides of the frame.
LIFT, N_POCKETS = 2.60, 20
REEL_X = -50.0           # reel centre, far enough left to clear the tray


def pick_index(qty):
    return max(0, min(qty - 1, qty // 2)) if qty > 0 else 6

SEAT_Z = TRAY_H - SEAT_D
TAPE_TOP = SEAT_Z + TAPE_T
LANE_Y = SIDE_WALL + LANE_PITCH / 2

# STL groups imported from the scad. 'parts' and 'pickpart' are deliberately
# NOT here - those cubes are replaced by real bodies from lane_parts.
# TRAY COLOUR, MEASURED NOT GUESSED.
# Sampled from hardware/media/photos/NeoDen_YY1_deck_feeders.jpg - a
# photograph of serial 249's own deck - over six patches on the printed
# trays: mean sRGB 0.555 0.706 0.754, linear 0.268 0.456 0.529.
# That is a LIT reading, not an albedo, and the bench light in that photo is
# warm, so it is scaled down by a quarter and the red pulled back to undo
# the tungsten cast. The old value (0.003, 0.023, 0.250) was a deep navy
# invented here; his trays are light cyan. He would not have recognised
# his own part.
GROUPS = {
    'tray':   ('PLA blue',   (0.170, 0.340, 0.400), 0.55, 0.0),
    'tape':   ('paper tape', (0.400, 0.310, 0.155), 0.90, 0.0),
    'nozzle': ('steel',      (0.560, 0.570, 0.590), 0.24, 1.0),
}


def wipe():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()


def pbr(name, base, rough, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    return m


def import_stl(path):
    try:
        bpy.ops.wm.stl_import(filepath=path)
    except AttributeError:
        bpy.ops.import_mesh.stl(filepath=path)
    return bpy.context.selected_objects[:]


def finish(objs, smooth=True):
    """Bevel and shade. Flat STL facets must stay flat on the tray and tape;
    the nozzle is a cylinder and needs smoothing, so shade by angle."""
    for o in objs:
        if o.type != 'MESH':
            continue
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bv = o.modifiers.new('bevel', 'BEVEL')
        bv.width = BEVEL
        bv.segments = 2
        bv.limit_method = 'ANGLE'
        bv.angle_limit = math.radians(35)
        if smooth:
            try:
                bpy.ops.object.shade_auto_smooth(angle=math.radians(32))
            except (AttributeError, TypeError):
                bpy.ops.object.shade_flat()


def build_scene():
    wipe()
    stl = {}
    for stem, (mname, base, rough, metal) in GROUPS.items():
        p = os.path.join(STLDIR, '%s_%s.stl' % (PREFIX, stem))
        if not os.path.exists(p):
            print('missing', p)
            continue
        got = []
        for o in import_stl(p):
            o.name = stem
            o.scale = (MM, MM, MM)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.transform_apply(scale=True)
            o.data.materials.clear()
            o.data.materials.append(pbr(mname, base, rough, metal))
            got.append(o)
        stl[stem] = got
        finish(got)

    # the components, built at true size and dropped into the pockets the
    # scad has already cut, using the same constants that cut them
    M = LP.mats()
    _, _, pdep = LP.POCKET[KIND]
    _, pitch = LP.TAPE[KIND]

    # WHERE A PART ACTUALLY RESTS.
    # The scad puts parts at tape_top - POCKET_D. For anything whose pocket
    # is deeper than the 1.10 mm tape - the SOT-23, the SOD-323, the QFN -
    # that is BELOW the underside of the tape, so the parts were buried in
    # the lane seat and every pocket rendered empty.
    # In real 8 mm paper tape the pocket is punched clean through and the
    # part rests on the bottom cover tape, i.e. on the underside of the
    # carrier. That is seat_z, and it is the same for every part; what
    # changes is how far each one's top sits below the tape surface.
    rest_z = SEAT_Z
    made = []
    # ONLY as many parts as the job files say this lane carries. Filling every
    # pocket drew lane 58 as a full strip of MPU-6050s when Robert has exactly
    # one, and lane 59 as a strip of green LEDs when he has one. The feeder
    # screen wants rows = part count, so the picture has to agree with it.
    loaded = QTY if QTY > 0 else N_POCKETS
    pk = pick_index(QTY)
    for k in range(loaded):
        if k == pk:
            continue                      # this one is on the nozzle
        x = END_WALL + 4 + k * pitch
        made += LP.build(KIND, x, LANE_Y, rest_z, M)

    # The picked one keeps the scad's lift, so it stays in contact with the
    # nozzle tip the STL already placed.
    picked = LP.build(KIND, END_WALL + 4 + pick_index(QTY) * pitch, LANE_Y,
                      TAPE_TOP - pdep + LIFT, M)
    if MODE == 'load':
        # Nothing is being picked while a strip is being loaded, and the
        # nozzle in frame would say otherwise.
        for o in picked + stl.get('nozzle', []):
            o.hide_render = True
        tw, _ = LP.TAPE[KIND]
        peel_x = END_WALL + 4 + 2.4 * pitch
        film = LP.build_cover_film(peel_x, END_WALL + 2 + N_POCKETS * pitch,
                                   LANE_Y, TAPE_TOP, tw)
        finish(film, smooth=False)
        stl['film'] = film
    finish(made + picked, smooth=False)

    if FEEDER == 'reel':
        # the reel stands off the feeding end of the lane, so the figure
        # says "reel" at a glance and cannot be confused with a cut strip
        reel = LP.build_reel(REEL_X, LANE_Y, SEAT_Z, END_WALL + 2.0,
                             LP.TAPE[KIND][0])
        finish(reel)
        stl['reel'] = reel
    return stl, picked


def world():
    w = bpy.data.worlds.new('studio')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    grad = nt.nodes.new('ShaderNodeTexGradient')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    mapn = nt.nodes.new('ShaderNodeMapping')
    texc = nt.nodes.new('ShaderNodeTexCoord')
    mapn.inputs['Rotation'].default_value = (math.radians(90), 0, 0)
    ramp.color_ramp.elements[0].color = (0.055, 0.060, 0.070, 1)
    ramp.color_ramp.elements[1].color = (0.400, 0.430, 0.470, 1)
    nt.links.new(texc.outputs['Generated'], mapn.inputs['Vector'])
    nt.links.new(mapn.outputs['Vector'], grad.inputs['Vector'])
    nt.links.new(grad.outputs['Color'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.45


def light(name, loc, target, size, power):
    bpy.ops.object.light_add(type='AREA', location=loc)
    o = bpy.context.object
    o.name = name
    o.data.size = size
    o.data.energy = power
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o


def bounds(objs):
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector((min(lo[i], w[i]) for i in range(3)))
            hi = Vector((max(hi[i], w[i]) for i in range(3)))
    return lo, hi


def main():
    stl, picked = build_scene()
    allo = [o for g in stl.values() for o in g] + picked
    if not allo:
        raise SystemExit('nothing in scene for ' + PREFIX)

    world()
    lo, _ = bounds(allo)
    bpy.ops.mesh.primitive_plane_add(size=1.2, location=(0, 0, lo.z - 0.0001))
    bpy.context.object.data.materials.append(
        pbr('bench top', (0.022, 0.024, 0.028), 0.38))

    # Focus on the PICKED part. It is the subject: the thing that differs
    # between lane 53 and lane 57. If it is not the sharp thing in frame the
    # figure has said nothing.
    pl, ph = bounds(picked)
    focus = Vector(((pl.x + ph.x) / 2, (pl.y + ph.y) / 2, (pl.z + ph.z) / 2))
    if FEEDER == 'reel':
        # aim between the reel and the lane, not at the 2 mm part: the
        # subject of a reel figure is the path the tape takes to get there
        focus = Vector((-8.0 * MM, focus.y, (SEAT_Z + 11.0) * MM))
    if MODE == 'load':
        focus = Vector(((END_WALL + 14.0) * MM, LANE_Y * MM,
                        (TAPE_TOP + 1.0) * MM))

    if FEEDER == 'reel':
        # The macro rig puts a 90 mm area light 45 mm from the subject. With
        # a reel in frame that light sits inside the reel and blows it to
        # white. Scale the whole rig to the scene instead.
        # KEY COMES FROM THE LANE SIDE, NOT THE REEL SIDE.
        # Placed at -x it sat level with the reel's own face and hit the
        # flange broadside at point blank range, so a 0.021 albedo rendered
        # as mid grey while the bench - same albedo, grazing light - stayed
        # black. Measuring the material proved the albedo was right; the
        # fault was where the lamp stood. From +x the flange is raked, the
        # wound edge catches the light, and the tape path into the lane is
        # lit along its length.
        light('key',  (focus.x + 0.15, focus.y - 0.17, focus.z + 0.22),
              focus, 0.26, 7.0)
        light('fill', (focus.x + 0.26, focus.y - 0.10, focus.z + 0.07),
              focus, 0.40, 1.6)
        light('rim',  (focus.x - 0.12, focus.y + 0.20, focus.z + 0.12),
              focus, 0.28, 3.0)
    else:
        light('key',  (focus.x - 0.045, focus.y - 0.075, focus.z + 0.070), focus,
              0.09, 0.42)
        light('fill', (focus.x + 0.090, focus.y - 0.040, focus.z + 0.045),
              focus, 0.14, 0.115)
        light('rim',  (focus.x + 0.030, focus.y + 0.080, focus.z + 0.035),
              focus, 0.10, 0.155)
        # 1.10 / 0.30 / 0.40 was balanced for a navy tray at 0.09 mean
        # albedo. The measured cyan is 0.30 - about two and a half times
        # brighter - and clipped to white at the old power, taking the
        # tape with it. Same geometry, same ratios, 2.6x less light.

    # FRAME FROM THE PART, NOT FROM THE TRAY.
    # The subject is one component. Sizing the shot off the lane put a 2.9 mm
    # SOT-23 across 11% of the frame, where it reads as a dark bar and its
    # three leads - the only thing that identifies it - are invisible. So:
    # pick a field of view as a multiple of the part's own length, then solve
    # for the distance a 120 mm macro needs to deliver it.
    LENS, SENSOR = 100.0, 36.0
    # A MEDIUM shot, not a macro. Framing on the part alone gave a beautiful
    # 2.9 mm body and no idea which lane it was in. The operator's question
    # here is "is this the right strip in the right lane", so the frame has to
    # carry the lane, the tape, the sprocket holes and several pockets as well
    # as the part. Eight part-lengths does both.
    fov_w = LP.SPECS[KIND]['L'] * 8.0 * MM
    if MODE == 'load':
        # wide enough for the chamfered mouth, the peel and the lane number
        fov_w = 0.052
    if FEEDER == 'reel':
        # 88 mm of reel plus 58 mm of leader plus the lane itself. Framing
        # this on the 2 mm part would crop away the only feature that says
        # "reel" rather than "strip".
        fov_w = 0.185
    dist = fov_w * LENS / SENSOR

    # unit view direction, a three-quarter look down the lane
    vx, vy, vz = (-0.42, 0.80, -0.40) if FEEDER == 'reel' else (0.46, 0.78,
                                                                 -0.43)
    n = math.sqrt(vx * vx + vy * vy + vz * vz)
    cam_loc = (focus.x - vx / n * dist, focus.y - vy / n * dist,
               focus.z - vz / n * dist)
    bpy.ops.object.camera_add(location=cam_loc)
    c = bpy.context.object
    d = focus - Vector(cam_loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    c.data.clip_start = 0.0005        # see the near-clip note in the header
    c.data.clip_end = 5.0
    c.data.lens = LENS
    c.data.dof.use_dof = True
    c.data.dof.focus_distance = d.length
    # f/16. At this magnification depth of field is a fraction of a
    # millimetre; anything faster and the leads on the far side of the body
    # are gone.
    c.data.dof.aperture_fstop = 22.0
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
    sc.render.filepath = OUT
    try:
        sc.view_settings.view_transform = 'AgX'
    except TypeError:
        pass
    bpy.ops.render.render(write_still=True)
    print('wrote', OUT, flush=True)


main()
