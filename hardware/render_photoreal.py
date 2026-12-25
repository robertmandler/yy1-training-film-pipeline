"""Photoreal pass over the bench geometry. Cycles, real materials, real scale.

Run: blender -b --python render_photoreal.py -- <outdir> [samples]

The geometry is identical to the flat OpenSCAD figures - the same four STLs
exported from bench_scene.scad. Nothing here invents shape. What changes is
shading: path tracing, measured-ish materials, a real lens and real depth of
field. So it looks like a photograph of the thing without being a guess about
the thing.

THREE DETAILS THAT DO MOST OF THE WORK
  1. Physical scale. STLs are in millimetres; Blender treats a unit as a
     metre. Everything is scaled by 0.001, which is what makes light falloff
     and depth of field behave. Getting this wrong is what made the earlier
     Blender attempt look like a 112-metre object under stadium lights.
  2. Edge bevels. Nothing real has a perfectly sharp edge. A 0.08 mm bevel
     gives every corner a specular highlight, and that single change does more
     for realism than any amount of texture work.
  3. A real lens. 100 mm at f/4 focused on the pick point. The shallow focus
     is what the eye reads as "photograph" rather than "CAD".
"""
import bpy, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.getcwd(), 'renders')
SAMPLES = int(argv[1]) if len(argv) > 1 else 192
HW = os.path.dirname(os.path.abspath(__file__))
EXPORT = os.path.join(HW, 'export')
os.makedirs(OUT, exist_ok=True)

MM = 0.001            # millimetre -> metre
BEVEL = 0.00008       # 0.08 mm


def wipe():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()


def import_stl(path):
    try:
        bpy.ops.wm.stl_import(filepath=path)          # Blender 4.x / 5.x
    except AttributeError:
        bpy.ops.import_mesh.stl(filepath=path)        # older
    return bpy.context.selected_objects[:]


def pbr(name, base, rough, metal=0.0, spec=0.5, layer_lines=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = spec

    if layer_lines:
        # 0.2 mm layers, banded along Z, driven into a bump. This is the one
        # detail that reads unmistakably as "printed" rather than "moulded":
        # the eye catches the horizontal banding on curved walls long before
        # it notices anything else.
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        wav = nt.nodes.new('ShaderNodeTexWave')
        bmp = nt.nodes.new('ShaderNodeBump')
        comb = nt.nodes.new('ShaderNodeCombineXYZ')
        wav.wave_type = 'BANDS'
        wav.bands_direction = 'Z'
        wav.wave_profile = 'SIN'
        wav.inputs['Scale'].default_value = 1.0
        # one band per 0.2 mm: object space is metres, so 0.0002 m
        wav.inputs['Distortion'].default_value = 0.0
        mapn = nt.nodes.new('ShaderNodeMapping')
        mapn.inputs['Scale'].default_value = (1.0, 1.0, 1.0 / 0.0004)
        bmp.inputs['Strength'].default_value = 0.40
        bmp.inputs['Distance'].default_value = 0.000035
        nt.links.new(tc.outputs['Object'], mapn.inputs['Vector'])
        nt.links.new(mapn.outputs['Vector'], wav.inputs['Vector'])
        nt.links.new(wav.outputs['Fac'], bmp.inputs['Height'])
        nt.links.new(bmp.outputs['Normal'], b.inputs['Normal'])
        # and a touch more roughness variation, because printed walls are not
        # uniformly glossy
        nt.links.new(wav.outputs['Fac'], b.inputs['Roughness'])             if False else None
    return m


GROUPS = {
    # file stem        material name   base colour            rough  metal
    # AgX lifts and desaturates, so albedos sit lower than you would guess
    # from a colour picker. The first pass used 0.35 grey for the tray and it
    # came out white.
    # Not a guessed grey: this is the filament actually loaded in the AMS.
    # The printer reported tray_color 0A2989FF over MQTT, which is sRGB
    # (10, 41, 137) - Bambu PLA Basic in blue - converted to linear here
    # because Blender's Base Color input is linear, not sRGB.
    'pick_tray':   ('PLA blue',   (0.0030, 0.0231, 0.2501), 0.55, 0.0),
    'pick_tape':   ('paper tape', (0.400, 0.310, 0.155), 0.90, 0.0),
    'pick_parts':  ('0805 body',  (0.012, 0.012, 0.014), 0.34, 0.0),
    'pick_nozzle': ('steel',      (0.560, 0.570, 0.590), 0.24, 1.0),
}


def build():
    wipe()
    objs = []
    for stem, (mname, base, rough, metal) in GROUPS.items():
        p = os.path.join(EXPORT, stem + '.stl')
        if not os.path.exists(p):
            print('missing', p); continue
        for o in import_stl(p):
            o.name = stem
            o.scale = (MM, MM, MM)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.transform_apply(scale=True)
            o.data.materials.clear()
            o.data.materials.append(
                pbr(mname, base, rough, metal,
                    layer_lines=(stem == 'pick_tray')))
            bv = o.modifiers.new('bevel', 'BEVEL')
            bv.width = BEVEL
            bv.segments = 2
            bv.limit_method = 'ANGLE'
            bv.angle_limit = math.radians(35)
            # Blender 4.1 removed mesh.use_auto_smooth in favour of the
            # "Smooth by Angle" operator. Flat STL facets must stay flat on
            # the tray and tape, but the nozzle is a cylinder and needs
            # smoothing, so shade by angle and let the threshold decide.
            try:
                bpy.ops.object.shade_auto_smooth(angle=math.radians(32))
            except (AttributeError, TypeError):
                bpy.ops.object.shade_flat()
            objs.append(o)
    return objs


def bounds(objs):
    lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9))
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
    o.name = name
    o.data.size = size
    o.data.energy = power
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o


def floor(z, span):
    bpy.ops.mesh.primitive_plane_add(size=span, location=(0, 0, z))
    f = bpy.context.object
    f.data.materials.append(pbr('bench top', (0.022, 0.024, 0.028), 0.38))
    return f


def camera(focus, loc, lens=100.0, fstop=4.0):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object
    d = Vector(focus) - Vector(loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    c.data.lens = lens
    c.data.dof.use_dof = True
    c.data.dof.focus_distance = d.length
    c.data.dof.aperture_fstop = fstop
    bpy.context.scene.camera = c
    return c


def gpu():
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        on = [d for d in prefs.devices if d.type == kind]
        if on:
            for d in prefs.devices:
                d.use = (d.type == kind)
            bpy.context.scene.cycles.device = 'GPU'
            print('cycles device:', kind, '->', [d.name for d in on])
            return kind
    print('cycles device: CPU')
    return None


def main():
    objs = build()
    if not objs:
        print('nothing imported'); return
    lo, hi = bounds(objs)
    mid = (lo + hi) / 2
    print('bounds m:', tuple(round(v, 4) for v in lo),
          tuple(round(v, 4) for v in hi))
    world()
    floor(lo.z - 0.0001, 1.2)

    # the pick point is where the nozzle is, near the top of the bbox
    noz = next((o for o in objs if o.name == 'pick_nozzle'), None)
    nl, nh = bounds([noz]) if noz else (lo, hi)
    focus = Vector(((nl.x + nh.x) / 2, (nl.y + nh.y) / 2, nl.z))

    # Watts, at a subject 112 mm across with the lamps ~150 mm away.
    # The first attempt used 95 W, which at that distance is roughly direct
    # sunlight and blew the frame to pure white. Inverse square is brutal at
    # macro distances: halving the distance quadruples the irradiance.
    light('key',  (focus.x - 0.10, focus.y - 0.16, focus.z + 0.14), focus,
          0.18, 1.5)
    light('fill', (focus.x + 0.16, focus.y - 0.06, focus.z + 0.07), focus,
          0.26, 0.55)
    light('rim',  (focus.x + 0.04, focus.y + 0.18, focus.z + 0.10), focus,
          0.14, 0.75)

    # Macro depth of field is unforgiving. At 100 mm and f/4, 110 mm from the
    # subject, the focus plane is a fraction of a millimetre deep - the first
    # render had the tape dissolving either side of one pocket. Real product
    # macro work lives at f/11 to f/22, so: step back, go a little wider, and
    # stop well down.
    camera(focus, (focus.x - 0.085, focus.y - 0.142, focus.z + 0.068),
           lens=65.0, fstop=13.0)

    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    gpu()
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.cycles.caustics_reflective = False
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX' \
        if 'AgX' in [v.name for v in
                     bpy.types.ColorManagedViewSettings.bl_rna
                     .properties['view_transform'].enum_items] else 'Filmic'
    sc.view_settings.look = 'None'
    sc.render.filepath = os.path.join(OUT, 'photoreal_pick.png')
    bpy.ops.render.render(write_still=True)
    print('wrote', sc.render.filepath)


main()
