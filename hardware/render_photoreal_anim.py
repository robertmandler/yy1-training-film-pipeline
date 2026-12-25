"""Photoreal animation of the pick. Cycles, keyframed in Blender.

Run: blender -b --python render_photoreal_anim.py -- <outdir> [frames] [samples]

WHY NOT RE-EXPORT PER FRAME
The flat OpenSCAD animation rendered 72 separate processes, one per frame,
because OpenSCAD cannot hold a GL context across frames. Doing that here would
mean 72 CGAL exports plus 72 path-traced renders - hours.

Only two objects move: the nozzle and the part on its tip. So the geometry is
exported ONCE with both seated at zero lift, and Blender keyframes their Z.
One import, one scene, N frames. The motion curve is identical to the OpenSCAD
version so the two films stay in step.
"""
import bpy, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.getcwd(), 'renders', 'anim_pr')
FRAMES = int(argv[1]) if len(argv) > 1 else 48
SAMPLES = int(argv[2]) if len(argv) > 2 else 110
HW = os.path.dirname(os.path.abspath(__file__))
EXPORT = os.path.join(HW, 'export')
os.makedirs(OUT, exist_ok=True)

MM = 0.001
BEVEL = 0.00008
ANIM_TOP_MM = 13.0          # same clear height as bench_scene.scad

sys.path.insert(0, HW)
import importlib.util
_spec = importlib.util.spec_from_file_location(
    'pr', os.path.join(HW, 'render_photoreal.py'))

# reuse the material + lighting work rather than duplicating it
GROUPS = {
    'anim_tray':     ('PLA blue',   (0.0030, 0.0231, 0.2501), 0.55, 0.0, True),
    'anim_tape':     ('paper tape', (0.400, 0.310, 0.155), 0.90, 0.0, False),
    'anim_parts':    ('0805 body',  (0.012, 0.012, 0.014), 0.34, 0.0, False),
    'anim_pickpart': ('0805 picked',(0.012, 0.012, 0.014), 0.34, 0.0, False),
    'anim_nozzle':   ('steel',      (0.560, 0.570, 0.590), 0.24, 1.0, False),
}
MOVING = ('anim_nozzle', 'anim_pickpart')


def ease(u):
    return u * u * (3 - 2 * u)


def lift_mm(t):
    """Identical curve to anim_lift() in bench_scene.scad."""
    if t < 0.40:
        return ANIM_TOP_MM * (1 - ease(t / 0.40))
    if t < 0.52:
        return 0.0
    return ANIM_TOP_MM * ease((t - 0.52) / 0.48)


def wipe():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()


def import_stl(path):
    try:
        bpy.ops.wm.stl_import(filepath=path)
    except AttributeError:
        bpy.ops.import_mesh.stl(filepath=path)
    return bpy.context.selected_objects[:]


def pbr(name, base, rough, metal, layer_lines):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if layer_lines:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mapn = nt.nodes.new('ShaderNodeMapping')
        wav = nt.nodes.new('ShaderNodeTexWave')
        bmp = nt.nodes.new('ShaderNodeBump')
        wav.wave_type = 'BANDS'
        wav.bands_direction = 'Z'
        wav.wave_profile = 'SIN'
        wav.inputs['Scale'].default_value = 1.0
        mapn.inputs['Scale'].default_value = (1.0, 1.0, 1.0 / 0.0004)
        bmp.inputs['Strength'].default_value = 0.40
        bmp.inputs['Distance'].default_value = 0.000035
        nt.links.new(tc.outputs['Object'], mapn.inputs['Vector'])
        nt.links.new(mapn.outputs['Vector'], wav.inputs['Vector'])
        nt.links.new(wav.outputs['Fac'], bmp.inputs['Height'])
        nt.links.new(bmp.outputs['Normal'], b.inputs['Normal'])
    return m


def build():
    wipe()
    objs, movers = [], []
    for stem, (mname, base, rough, metal, ll) in GROUPS.items():
        p = os.path.join(EXPORT, stem + '.stl')
        if not os.path.exists(p):
            print('missing', p); continue
        for o in import_stl(p):
            o.name = stem
            o.scale = (MM, MM, MM)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.transform_apply(scale=True)
            o.data.materials.clear()
            o.data.materials.append(pbr(mname, base, rough, metal, ll))
            bv = o.modifiers.new('bevel', 'BEVEL')
            bv.width = BEVEL; bv.segments = 2
            bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(35)
            try:
                bpy.ops.object.shade_auto_smooth(angle=math.radians(32))
            except (AttributeError, TypeError):
                pass
            objs.append(o)
            if stem in MOVING:
                movers.append(o)
    return objs, movers


def keyframe(movers, frames):
    """One keyframe per rendered frame, LINEAR between them, because the
    easing already lives in lift_mm(). Letting Bezier handles smooth it again
    would double-ease and the dwell would drift."""
    for o in movers:
        o.animation_data_clear()
    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        z = lift_mm(t) * MM
        for o in movers:
            o.location.z = z
            o.keyframe_insert('location', index=2, frame=f)
    for o in movers:
        for fc in _fcurves(o.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'


def _fcurves(action):
    """Blender 4.4 replaced Action.fcurves with slotted actions, where the
    curves live under layers -> strips -> channelbags. Handle both, because
    the old attribute is simply gone in 5.0."""
    if hasattr(action, 'fcurves'):
        return list(action.fcurves)
    out = []
    for layer in getattr(action, 'layers', []):
        for strip in getattr(layer, 'strips', []):
            for bag in getattr(strip, 'channelbags', []):
                out.extend(bag.fcurves)
    return out


def bounds(objs):
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector((min(lo[i], w[i]) for i in range(3)))
            hi = Vector((max(hi[i], w[i]) for i in range(3)))
    return lo, hi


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
    o.name = name; o.data.size = size; o.data.energy = power
    o.rotation_euler = (Vector(target) - Vector(loc)) \
        .to_track_quat('-Z', 'Y').to_euler()


def gpu():
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP'):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        if [d for d in prefs.devices if d.type == kind]:
            for d in prefs.devices:
                d.use = (d.type == kind)
            bpy.context.scene.cycles.device = 'GPU'
            print('cycles device:', kind)
            return
    print('cycles device: CPU')


def main():
    objs, movers = build()
    if not objs:
        print('nothing imported'); return
    keyframe(movers, FRAMES)
    lo, hi = bounds(objs)
    world()

    bpy.ops.mesh.primitive_plane_add(size=1.2, location=(0, 0, lo.z - 0.0001))
    bpy.context.object.data.materials.append(
        pbr('bench top', (0.022, 0.024, 0.028), 0.38, 0.0, False))

    noz = next(o for o in objs if o.name == 'anim_nozzle')
    nl, nh = bounds([noz])
    focus = Vector(((nl.x + nh.x) / 2, (nl.y + nh.y) / 2, nl.z))
    light('key',  (focus.x - 0.10, focus.y - 0.16, focus.z + 0.14), focus, 0.18, 1.5)
    light('fill', (focus.x + 0.16, focus.y - 0.06, focus.z + 0.07), focus, 0.26, 0.55)
    light('rim',  (focus.x + 0.04, focus.y + 0.18, focus.z + 0.10), focus, 0.14, 0.75)

    bpy.ops.object.camera_add(
        location=(focus.x - 0.072, focus.y - 0.108, focus.z + 0.052))
    cam = bpy.context.object
    d = focus - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 72.0
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = d.length
    cam.data.dof.aperture_fstop = 13.0
    bpy.context.scene.camera = cam

    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    gpu()
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.cycles.caustics_reflective = False
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    for tf in ('AgX', 'Filmic', 'Standard'):
        try:
            sc.view_settings.view_transform = tf; break
        except TypeError:
            continue
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = -1.25
    sc.frame_start, sc.frame_end = 1, FRAMES
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = os.path.join(OUT, 'pr')
    bpy.ops.render.render(animation=True)
    print('wrote', FRAMES, 'frames to', OUT)


main()
