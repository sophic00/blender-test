"""Part 3: camera choreography, warm-up/glitch animation, compositor and render settings."""
import bpy
import math
from mathutils import Vector

sc = bpy.context.scene

def fcurves_of(idblock):
    ad = getattr(idblock, 'animation_data', None)
    if not ad or not ad.action:
        return []
    out = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out

# ------------------------------------------------------------------- camera
cam_data = bpy.data.cameras.new('Cinematic_Camera_Data')
cam_data.clip_start = 0.0004
cam_data.clip_end = 300
cam_data.sensor_width = 36
cam = bpy.data.objects.new('Cinematic_Camera', cam_data)
bpy.context.collection.objects.link(cam)
sc.camera = cam

# frame, position, look-at target, focal length
path = [
 (1,    (0.62,-3.30,1.62), (0,-0.414,1.16), 52),
 (70,   (0.62,-3.30,1.62), (0,-0.414,1.16), 52),
 (100,  (0.45,-2.15,1.50), (0,-0.414,1.16), 31),
 (130,  (0.22,-1.35,1.32), (0,-0.414,1.16), 18.5),
 (150,  (0.07,-0.88,1.20), (0,-0.414,1.14), 10.5),
 (163,  (0.00,-0.48,1.12), (0,-0.20,1.06), 10.0),
 (175,  (0.00,-0.30,1.07), (0, 0.00,1.03), 17),
 (200,  (-0.025,-0.22,1.045), (0.00,0.02,1.035), 24),
 (240,  (0.018,-0.12,1.052), (0.00,0.06,1.040), 26),
 (280,  (-0.020,-0.02,1.048), (0.01,0.10,1.040), 26),
 (320,  (0.020, 0.10,1.045), (0.00,0.34,1.080), 28),
 (345,  (0.000, 0.20,1.052), (0.00,0.42,1.075), 30),
 (360,  (0.000, 0.12,1.050), (0.00,0.30,1.040), 27),
 (375,  (0.000,-0.05,1.055), (0.00,0.16,1.055), 28),
 (390,  (0.020,-0.42,1.100), (0.00,-0.10,1.100), 31),
 (410,  (0.10,-1.20,1.28), (0,-0.40,1.14), 34),
 (440,  (0.32,-2.50,1.35), (0,-0.42,0.72), 34),
 (480,  (0.45,-3.80,1.32), (0,-0.40,0.52), 32),
]
for f, pos, target, lens in path:
    d = Vector(target) - Vector(pos)
    cam.location = pos
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.keyframe_insert('location', frame=f)
    cam.keyframe_insert('rotation_euler', frame=f)
    cam.data.keyframe_insert('lens', frame=f)
# smooth, eased moves but keep the opening shot locked
for fc in fcurves_of(cam):
    for kp in fc.keyframe_points:
        kp.interpolation = 'BEZIER'
        kp.handle_left_type = 'AUTO_CLAMPED'
        kp.handle_right_type = 'AUTO_CLAMPED'
for fc in fcurves_of(cam.data):
    for kp in fc.keyframe_points:
        kp.interpolation = 'BEZIER'
        kp.handle_left_type = 'AUTO_CLAMPED'
        kp.handle_right_type = 'AUTO_CLAMPED'
# ensure the opening is perfectly static
for fc in fcurves_of(cam):
    for kp in fc.keyframe_points:
        if kp.co.x in (1, 70):
            kp.interpolation = 'CONSTANT'

# the TV's solid back panel would block the miniature alley: hide it while we are inside
back_panel = bpy.data.objects['TV_Back']
for f, v in [(1,False),(168,False),(170,True),(378,True),(380,False),(480,False)]:
    back_panel.hide_render = v
    back_panel.keyframe_insert('hide_render', frame=f)

# ------------------------------------------------------ CRT warm-up animation
m = bpy.data.materials['CRT_Pattern_Material']
nt = m.node_tree
def anim_value(node_name, keys, output=0, index=None):
    n = nt.nodes[node_name]
    sock = n.outputs[output]
    for f, v in keys:
        if index is None:
            sock.default_value = v
        else:
            sock.default_value[index] = v
        sock.keyframe_insert('default_value', index=index if index is not None else -1, frame=f)
    for fc in fcurves_of(nt):
        if node_name in fc.data_path or True:
            pass
    return n

anim_value('DotRadius', [(1,0.022),(10,0.024),(20,0.055),(32,0.12),(46,0.32),
                         (62,0.85),(82,1.6),(120,2.2),(480,2.2)])
anim_value('ScanAmount', [(1,0),(16,0),(28,0.12),(44,0.50),(62,0.80),(88,0.55),
                          (110,0.22),(140,0.04),(165,0.0),(345,0.0),(360,0.25),
                          (380,0.72),(400,0.88),(425,0.48),(452,0.10),(480,0.02)])
anim_value('StaticAmount', [(1,0),(12,0),(24,0.22),(40,0.45),(60,0.26),(88,0.10),
                            (115,0.0),(345,0.0),(360,0.32),(378,0.85),(396,1.15),
                            (412,0.95),(438,0.30),(462,0.04),(480,0.0)])
anim_value('NoiseOffset', [(1,0),(18,0),(19,7),(20,0),(52,0),(53,22),(54,0),
                           (90,0),(91,12),(92,0),(345,0),(346,0),(360,4),
                           (361,90),(362,4),(392,4),(400,160),(408,4),(431,4),
                           (432,120),(433,4),(470,4)], index=1)

# overall phosphor brightness: blinding dot -> restrained cyan -> static -> dark glass
bright = nt.nodes['ScreenBrightness'].inputs[1]
for f, v in [(1,1.40),(18,0.70),(40,0.34),(65,0.28),(120,0.18),(165,0.12),
             (345,0.12),(362,0.30),(380,0.62),(396,0.85),(410,0.55),
             (435,0.18),(462,0.025),(480,0.012)]:
    bright.default_value = v
    bright.keyframe_insert('default_value', frame=f)

# VisMix: input 0 = glass opacity during the different phases
vis = nt.nodes['VisMix'].inputs[0]
for f, v in [(1,1),(155,1),(165,0.85),(175,0.0),(340,0.0),(355,0.0),
             (370,0.18),(384,0.92),(400,1.0),(480,1.0)]:
    vis.default_value = v
    vis.keyframe_insert('default_value', frame=f)

# make the noise-offset keys step sharply so glitches snap
if nt.animation_data and nt.animation_data.action:
    for fc in fcurves_of(nt):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

# ------------------------------------------------------- flicker and holograms
def flicker_emission(mat_name, base, events):
    mat = bpy.data.materials[mat_name]
    sock = mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    keys = [(1, base)]
    for fr in range(20, 481, 17):
        keys.append((fr, base * (0.86 + 0.28 * ((fr // 17) % 3) / 2)))
    for f, mult in events:
        keys.extend([(f, base * mult), (f + 2, base * 0.35), (f + 5, base * mult)])
    keys.append((480, base))
    keys = sorted(set(keys))
    for f, v in keys:
        sock.default_value = v
        sock.keyframe_insert('default_value', frame=f)

glitch_frames = [(86,1.9),(87,0.25),(150,1.6),(221,2.0),(222,0.2),
                 (284,1.7),(357,2.2),(358,0.15),(404,1.8),(405,0.2)]
for nm in ('Neon_Magenta','Neon_Amber','Neon_Cyan','Neon_HotPink'):
    flicker_emission(nm, {'Neon_Magenta':5.0,'Neon_Amber':4.8,'Neon_Cyan':5.4,'Neon_HotPink':4.0}[nm],
                     glitch_frames)

for nm in ('Hologram_Cyan',):
    mat = bpy.data.materials[nm]
    sock = mat.node_tree.nodes['AlphaMix'].inputs[0]
    keys = [(1,0.42),(45,0.35),(46,0.05),(49,0.5),(70,0.42),(130,0.5),
            (131,0.0),(134,0.55),(190,0.42),(250,0.55),(251,0.02),(254,0.48),
            (320,0.42),(356,0.05),(359,0.5),(400,0.3),(480,0.42)]
    for f,v in keys:
        sock.default_value = v
        sock.keyframe_insert('default_value', frame=f)

# rain scrolling + figure and cat motion
rn = bpy.data.materials['Rain_Streaks'].node_tree.nodes.get('RainOffset')
if rn:
    for f, v in [(1,0),(480,-46)]:
        rn.inputs['Y'].default_value = v
        rn.inputs['Y'].keyframe_insert('default_value', frame=f)

fig = bpy.data.objects['Lone_Figure_Root']
for f in range(1, 481, 24):
    fig.location.z = -18.1 + 0.10 * math.sin(f * 0.13)
    fig.keyframe_insert('location', frame=f)

cat_body = bpy.data.objects['Cat_Body']
for f in range(1, 481, 30):
    s = 1.0 + 0.018 * math.sin(f * 0.12)
    cat_body.scale = (0.29*s, 0.20*s, 0.13*s)
    cat_body.keyframe_insert('scale', frame=f)

# ------------------------------------------------------------- compositor
for ng in list(bpy.data.node_groups):
    if ng.name == 'CRT_Compositor':
        bpy.data.node_groups.remove(ng)
ng = bpy.data.node_groups.new('CRT_Compositor', 'CompositorNodeTree')
ng.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
sc.use_nodes = True
sc.compositing_node_group = ng
N = ng.nodes
L = ng.links

rl = N.new('CompositorNodeRLayers'); rl.location = (-900, 0)
gl = N.new('CompositorNodeGlare'); gl.location = (-650, 0)
gl.inputs['Type'].default_value = 'Fog Glow'
gl.inputs['Threshold'].default_value = 1.10
gl.inputs['Size'].default_value = 0.48
gl.inputs['Strength'].default_value = 0.40
L.new(rl.outputs['Image'], gl.inputs['Image'])

# chromatic aberration: split R/B, translate sideways, rejoin
sep = N.new('CompositorNodeSeparateColor'); sep.location = (-400, 40)
L.new(gl.outputs['Image'], sep.inputs['Image'])
tr = N.new('CompositorNodeTranslate'); tr.location = (-180, 220)
tb = N.new('CompositorNodeTranslate'); tb.location = (-180, -40)
L.new(sep.outputs['Red'], tr.inputs['Image'])
L.new(sep.outputs['Blue'], tb.inputs['Image'])
for f, off in [(1,0),(85,0),(86,10),(88,0),(149,0),(150,7),(152,0),
               (220,0),(221,13),(223,0),(283,0),(284,8),(286,0),
               (356,0),(357,16),(359,0),(403,0),(404,11),(406,0),(480,0)]:
    tr.inputs['X'].default_value = off
    tr.inputs['X'].keyframe_insert('default_value', frame=f)
    tb.inputs['X'].default_value = -off * 1.15
    tb.inputs['X'].keyframe_insert('default_value', frame=f)
    tb.inputs['Y'].default_value = off * 0.22
    tb.inputs['Y'].keyframe_insert('default_value', frame=f)
comb = N.new('CompositorNodeCombineColor'); comb.location = (60, 60)
L.new(tr.outputs['Image'], comb.inputs['Red'])
L.new(sep.outputs['Green'], comb.inputs['Green'])
L.new(tb.outputs['Image'], comb.inputs['Blue'])
L.new(rl.outputs['Alpha'], comb.inputs['Alpha'])

ab_mix = N.new('ShaderNodeMix'); ab_mix.data_type = 'RGBA'; ab_mix.location = (290, 80)
ab_mix.inputs[0].default_value = 0.0
L.new(gl.outputs['Image'], ab_mix.inputs[6])
L.new(comb.outputs['Image'], ab_mix.inputs[7])
for f, v in [(1,0.18),(84,0.18),(86,0.92),(89,0.18),(149,0.18),(150,0.85),
             (153,0.18),(220,0.18),(221,0.95),(224,0.18),(356,0.18),(357,0.95),
             (360,0.18),(403,0.18),(404,0.88),(407,0.18),(480,0.18)]:
    ab_mix.inputs[0].default_value = v
    ab_mix.inputs[0].keyframe_insert('default_value', frame=f)

# fine scanlines over the whole picture, strongest while watching the set
coords = N.new('CompositorNodeImageCoordinates'); coords.location = (-900, -430)
sepv = N.new('ShaderNodeSeparateXYZ'); sepv.location = (-700, -430)
L.new(coords.outputs['Normalized'], sepv.inputs[0])
mult_y = N.new('ShaderNodeMath'); mult_y.operation = 'MULTIPLY'; mult_y.location = (-500, -430)
mult_y.inputs[1].default_value = 540.0
L.new(sepv.outputs['Y'], mult_y.inputs[0])
sin = N.new('ShaderNodeMath'); sin.operation = 'SINE'; sin.location = (-300, -430)
L.new(mult_y.outputs[0], sin.inputs[0])
rng = N.new('ShaderNodeMapRange'); rng.location = (-100, -430)
rng.inputs['From Min'].default_value = -1
rng.inputs['From Max'].default_value = 1
rng.inputs['To Min'].default_value = 0.86
rng.inputs['To Max'].default_value = 1.0
L.new(sin.outputs[0], rng.inputs['Value'])
cmb = N.new('CompositorNodeCombineColor'); cmb.location = (100, -430)
for s in ('Red','Green','Blue'):
    L.new(rng.outputs['Result'], cmb.inputs[s])
scan_mix = N.new('ShaderNodeMix'); scan_mix.data_type='RGBA'; scan_mix.blend_type='MULTIPLY'
scan_mix.location = (300, -320)
L.new(ab_mix.outputs[2], scan_mix.inputs[6])
L.new(cmb.outputs['Image'], scan_mix.inputs[7])
for f, v in [(1,0.18),(75,0.18),(120,0.12),(170,0.04),(340,0.04),
             (365,0.28),(390,0.32),(420,0.20),(460,0.18),(480,0.14)]:
    scan_mix.inputs[0].default_value = v
    scan_mix.inputs[0].keyframe_insert('default_value', frame=f)

gout = N.new('NodeGroupOutput'); gout.location = (560, -100)
L.new(scan_mix.outputs[2], gout.inputs['Image'])

if ng.animation_data and ng.animation_data.action:
    for fc in fcurves_of(ng):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

# ------------------------------------------------------------ render options
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 12
sc.eevee.use_raytracing = False
sc.eevee.use_fast_gi = False
sc.eevee.use_shadows = True
sc.render.resolution_x = 768
sc.render.resolution_y = 432
sc.render.resolution_percentage = 100
sc.render.fps = 24
sc.frame_start = 1
sc.frame_end = 480
sc.render.use_file_extension = True
sc.render.image_settings.color_mode = 'RGB'
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_depth = '8'
sc.render.filepath = '/home/vaibhav/work/blender-test/world/hy4-flash-pi/frames/frame_'
sc['deliverable_video'] = '/home/vaibhav/work/blender-test/world/hy4-flash-pi/crt_alley_20s.mp4'
try:
    sc.view_settings.view_transform = 'AgX'
except Exception:
    pass

print('ANIM_BUILT frames', sc.frame_start, sc.frame_end,
      'objects', len(bpy.data.objects), 'camera', cam.name)
