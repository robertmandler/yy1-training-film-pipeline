"""Photoreal figure of a WHOLE printed strip feeder tray.

    blender -b --python render_tray_photoreal.py -- <tray.stl> <out.png>
            [samples] [label]

WHY THIS FIGURE EXISTS
The per-lane figures are macro shots: one pocket, one part, one nozzle tip.
At that magnification everything that identifies the tray is out of frame -
the engraved lane numbers at the loading end, the stop ridge at the far end,
the magnet recesses, and above all the relief channel that tells the two
printed variants apart.

Telling them apart is a real decision with a real cost. strip_feeder.scad:
an embossed strip in a flat lane "rocks on its own bubbles and the pick
height wanders part to part", and pick height is the one number the YY1
cannot work out for itself. Six of the ten strips are embossed. There was no
picture of either tray anywhere in the project.

The tray is drawn EMPTY on purpose. Tape covers the relief channel, and the
channel is the whole difference between the two parts.
"""
import bpy, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
STL, OUT = argv[0], argv[1]
SAMPLES = int(argv[2]) if len(argv) > 2 else 128
LABEL = argv[3] if len(argv) > 3 else ''

MM = 0.001
W, H = 1600, 900
# TRAY COLOUR, MEASURED NOT GUESSED.
# Sampled from hardware/media/photos/NeoDen_YY1_deck_feeders.jpg - a
# photograph of serial 249's own deck - over six patches on the printed
# trays: mean sRGB 0.555 0.706 0.754, linear 0.268 0.456 0.529.
# That is a LIT reading, not an albedo, and the bench light in that photo is
# warm, so it is scaled down by a quarter and the red pulled back to undo
# the tungsten cast. The old value (0.003, 0.023, 0.250) was a deep navy
# invented here; his trays are light cyan. He would not have recognised
# his own part.
PLA = (0.170, 0.340, 0.400)


def wipe():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()


def pbr(name, base, rough, metal=0.0, layer_lines=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if layer_lines:
        # 0.2 mm layer lines. The tray is a printed part and at this framing
        # the print texture is the strongest cue that it is one.
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        wv = nt.nodes.new('ShaderNodeTexWave')
        bm = nt.nodes.new('ShaderNodeBump')
        wv.wave_type = 'BANDS'
        wv.bands_direction = 'Z'
        wv.wave_profile = 'SIN'
        wv.inputs['Scale'].default_value = 1.0
        mp.inputs['Scale'].default_value = (1.0, 1.0, 1.0 / 0.0002)
        bm.inputs['Strength'].default_value = 0.45
        bm.inputs['Distance'].default_value = 0.00004
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], wv.inputs['Vector'])
        nt.links.new(wv.outputs['Fac'], bm.inputs['Height'])
        nt.links.new(bm.outputs['Normal'], b.inputs['Normal'])
    return m


def import_stl(path):
    try:
        bpy.ops.wm.stl_import(filepath=path)
    except AttributeError:
        bpy.ops.import_mesh.stl(filepath=path)
    return bpy.context.selected_objects[:]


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
    ramp.color_ramp.elements[0].color = (0.050, 0.055, 0.065, 1)
    ramp.color_ramp.elements[1].color = (0.380, 0.410, 0.450, 1)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], grad.inputs['Vector'])
    nt.links.new(grad.outputs['Color'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.42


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
            p = o.matrix_world @ Vector(c)
            lo = Vector((min(lo[i], p[i]) for i in range(3)))
            hi = Vector((max(hi[i], p[i]) for i in range(3)))
    return lo, hi


def main():
    wipe()
    objs = import_stl(STL)
    mat = pbr('PLA blue', PLA, 0.55, 0.0, layer_lines=True)
    for o in objs:
        o.scale = (MM, MM, MM)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(scale=True)
        o.data.materials.clear()
        o.data.materials.append(mat)
        bv = o.modifiers.new('bevel', 'BEVEL')
        bv.width = 0.00010
        bv.segments = 2
        bv.limit_method = 'ANGLE'
        bv.angle_limit = math.radians(32)

    lo, hi = bounds(objs)
    ctr = (lo + hi) / 2
    span = max(hi.x - lo.x, hi.y - lo.y)

    world()
    bpy.ops.mesh.primitive_plane_add(size=1.4, location=(ctr.x, ctr.y,
                                                         lo.z - 0.00008))
    bpy.context.object.data.materials.append(
        pbr('bench top', (0.020, 0.022, 0.026), 0.42))

    focus = Vector((ctr.x, ctr.y, hi.z))
    # Rig scaled to the plate AND to the albedo. The distance alone said
    # ~8 W, which is what the navy tray wanted; the measured cyan reflects
    # about three times as much light, so it blew out at that power and the
    # colour washed to near white. Exposure follows the surface, not just
    # the lamp distance.
    light('key',  (focus.x - 0.07, focus.y - 0.26, focus.z + 0.24), focus,
          0.30, 3.0)
    light('fill', (focus.x + 0.28, focus.y - 0.14, focus.z + 0.10), focus,
          0.42, 0.85)
    light('rim',  (focus.x - 0.02, focus.y + 0.26, focus.z + 0.13), focus,
          0.30, 1.25)

    LENS, SENSOR = 85.0, 36.0
    fov_w = span * 1.30
    dist = fov_w * LENS / SENSOR
    # From the loading end and low enough that the engraved numbers read,
    # high enough to see down the lanes to the stop ridges.
    v = Vector((0.52, 0.66, -0.54))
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
    c.data.dof.aperture_fstop = 8.0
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
    print('DBG span_mm', round(span / MM, 1), 'dist_mm', round(dist / MM, 1),
          LABEL, flush=True)
    bpy.ops.render.render(write_still=True)
    print('wrote', OUT, flush=True)


main()
