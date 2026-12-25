"""Photoreal pick-cycle animation for ONE feeder lane.

    blender -b --python render_lane_anim.py -- <stldir> <prefix> <outdir>
            <kind> <qty> [frames] [samples]

WHY NOT RE-EXPORT THE GEOMETRY PER FRAME
The flat OpenSCAD animation rendered 72 separate processes, one per frame,
because OpenSCAD cannot hold a GL context across frames. Doing that here
would mean 72 CGAL exports plus 72 path-traced renders.

Only two things move: the nozzle and the part on its tip. So the scene is
built ONCE and Blender keyframes their Z. One build, one scene, N frames.

THE MOTION CURVE is the same one in bench_scene.scad's anim_lift(), so the
rendered film and the flat CAD figures stay in step:

    0.00 - 0.40   descend from clear height to contact
    0.40 - 0.52   dwell at contact while the vacuum takes hold
    0.52 - 1.00   lift, carrying the part

THE PART ONLY EXISTS ON THE TIP AFTER CONTACT. Before the dwell it is still
in its pocket, so the sequence shows a part being taken rather than a part
that was always stuck to the nozzle. Two copies, each hidden for the half of
the cycle it does not belong in - renders at zero cost and avoids a shot that
quietly lies about what a pick is.

Geometry and shading: see render_lane_photoreal.py, including the two traps
(near clip, macro exposure) that make a wrong frame look uniformly grey.
"""
import bpy, math, os, sys
from mathutils import Vector

HW = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HW)
import lane_parts as LP

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
STLDIR, PREFIX, OUTDIR, KIND = argv[0], argv[1], argv[2], argv[3]
QTY = int(argv[4])
FRAMES = int(argv[5]) if len(argv) > 5 else 48
SAMPLES = int(argv[6]) if len(argv) > 6 else 64

MM = 0.001
BEVEL = 0.00008
W, H = 1280, 720
ANIM_TOP = 13.0              # clear height above the pocket floor, mm

TRAY_H, SEAT_D, TAPE_T = 6.0, 1.10, 1.10
SIDE_WALL, LANE_PITCH, END_WALL = 4.0, 13.0, 6.0
LIFT = 2.60
SEAT_Z = TRAY_H - SEAT_D
TAPE_TOP = SEAT_Z + TAPE_T
LANE_Y = SIDE_WALL + LANE_PITCH / 2

GROUPS = {
    'tray':   ('PLA blue',   (0.170, 0.340, 0.400), 0.55, 0.0),
    'tape':   ('paper tape', (0.400, 0.310, 0.155), 0.90, 0.0),
    'nozzle': ('steel',      (0.560, 0.570, 0.590), 0.24, 1.0),
}


def pick_index(qty):
    return max(0, min(qty - 1, qty // 2)) if qty > 0 else 6


def ease(u):
    return u * u * (3 - 2 * u)


def lift_mm(t):
    """Identical curve to anim_lift() in bench_scene.scad."""
    if t < 0.40:
        return ANIM_TOP * (1 - ease(t / 0.40))
    if t < 0.52:
        return 0.0
    return ANIM_TOP * ease((t - 0.52) / 0.48)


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


def _fcurves(action):
    """Blender 5.0 moved curves off Action onto layered slots.

    `action.fcurves` exists up to 4.3 and is gone in 5.0, where curves live
    under action.layers[].strips[].channelbags[]. Both are handled so this
    script is not pinned to one Blender.
    """
    fc = getattr(action, 'fcurves', None)
    if fc is not None:
        return list(fc)
    out = []
    for layer in getattr(action, 'layers', []):
        for strip in getattr(layer, 'strips', []):
            for cb in getattr(strip, 'channelbags', []):
                out.extend(cb.fcurves)
    return out


def keyframe_z(objs, base_z_m, frames, corr=0.0):
    """Keyframe a Z offset on every object in the group.

    The STL was exported with the nozzle already at LIFT, so the offset at
    any time t is lift_mm(t) - LIFT. At the dwell that is -LIFT: the tip
    comes all the way down to the part.

    `corr` closes a mismatch between two files. bench_scene.scad places the
    nozzle above a pocket FLOOR at tape_top - POCKET_D, but a part in paper
    tape rests on the underside of the carrier, at seat_z. For the SOT-23
    that is 0.3 mm apart, and the tip drove visibly through the part at the
    dwell. corr = seat_z - (tape_top - pocket_depth).
    """
    for o in objs:
        o.animation_data_clear()
    for f in range(1, frames + 1):
        t = (f - 1) / float(frames - 1)
        dz = (lift_mm(t) - LIFT + corr) * MM
        for o in objs:
            o.location.z = base_z_m[o.name_full] + dz
            o.keyframe_insert(data_path='location', index=2, frame=f)
    for o in objs:
        if o.animation_data and o.animation_data.action:
            for fc in _fcurves(o.animation_data.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'


def hide_over(objs, frames, visible_from=None, visible_to=None):
    """Hide objects outside a frame window, in render and viewport."""
    for o in objs:
        for f in range(1, frames + 1):
            on = True
            if visible_from is not None and f < visible_from:
                on = False
            if visible_to is not None and f > visible_to:
                on = False
            o.hide_render = not on
            o.hide_viewport = not on
            o.keyframe_insert(data_path='hide_render', frame=f)
            o.keyframe_insert(data_path='hide_viewport', frame=f)


def main():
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

    M = LP.mats()
    _, _, pdep = LP.POCKET[KIND]
    _, pitch = LP.TAPE[KIND]
    pk = pick_index(QTY)
    px = END_WALL + 4 + pk * pitch

    resting = []
    for k in range(QTY):
        if k == pk:
            continue
        resting += LP.build(KIND, END_WALL + 4 + k * pitch, LANE_Y, SEAT_Z, M)

    # the target part, still in its pocket, visible until the vacuum takes it
    in_pocket = LP.build(KIND, px, LANE_Y, SEAT_Z, M)
    # and the same part on the tip, visible only after
    on_tip = LP.build(KIND, px, LANE_Y, TAPE_TOP - pdep + LIFT, M)
    finish(resting + in_pocket + on_tip, smooth=False)

    world()
    allo = [o for g in stl.values() for o in g] + resting + in_pocket + on_tip
    lo, _ = bounds(allo)
    bpy.ops.mesh.primitive_plane_add(size=1.2, location=(0, 0, lo.z - 0.0001))
    bpy.context.object.data.materials.append(
        pbr('bench top', (0.022, 0.024, 0.028), 0.38))

    pl, ph = bounds(on_tip)
    focus = Vector(((pl.x + ph.x) / 2, (pl.y + ph.y) / 2, SEAT_Z * MM))

    # scaled to the measured cyan tray, same as the stills
    light('key',  (focus.x - 0.045, focus.y - 0.075, focus.z + 0.070), focus,
          0.09, 0.42)
    light('fill', (focus.x + 0.090, focus.y - 0.040, focus.z + 0.045), focus,
          0.14, 0.115)
    light('rim',  (focus.x + 0.030, focus.y + 0.080, focus.z + 0.035), focus,
          0.10, 0.155)

    # FRAME THE TRAVEL, NOT THE PART.
    # The still's framing gives a 14.7 mm tall frame. The nozzle lifts 13 mm,
    # so the part left the top of frame two thirds of the way up and the
    # clip ended on an empty pocket. A pick is a vertical move; the frame
    # has to be tall enough to hold it.
    LENS, SENSOR = 100.0, 36.0
    fov_w = max(LP.SPECS[KIND]['L'] * 9.0, 38.0) * MM
    dist = fov_w * LENS / SENSOR
    vx, vy, vz = 0.46, 0.78, -0.30
    n = math.sqrt(vx * vx + vy * vy + vz * vz)
    # centre on the middle of the travel, not on the pocket
    aim = Vector((focus.x, focus.y, focus.z + ANIM_TOP * MM / 2))
    cam_loc = (aim.x - vx / n * dist, aim.y - vy / n * dist,
               aim.z - vz / n * dist)
    bpy.ops.object.camera_add(location=cam_loc)
    c = bpy.context.object
    d = aim - Vector(cam_loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    c.data.clip_start = 0.0005
    c.data.clip_end = 5.0
    c.data.lens = LENS
    c.data.dof.use_dof = True
    c.data.dof.focus_distance = d.length
    c.data.dof.aperture_fstop = 22.0
    bpy.context.scene.camera = c

    movers = stl.get('nozzle', []) + on_tip
    base_z = {o.name_full: o.location.z for o in movers}
    keyframe_z(movers, base_z, FRAMES, corr=SEAT_Z - (TAPE_TOP - pdep))

    # contact happens at t = 0.40; that is the frame the part changes hands
    contact = int(round(0.46 * (FRAMES - 1))) + 1
    hide_over(in_pocket, FRAMES, visible_to=contact)
    hide_over(on_tip, FRAMES, visible_from=contact + 1)

    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, FRAMES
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
    sc.render.filepath = os.path.join(OUTDIR, 'f')
    try:
        sc.view_settings.view_transform = 'AgX'
    except TypeError:
        pass
    os.makedirs(OUTDIR, exist_ok=True)
    bpy.ops.render.render(animation=True)
    print('wrote', FRAMES, 'frames to', OUTDIR, flush=True)


main()
