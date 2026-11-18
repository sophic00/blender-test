"""Part 1: clear the scene, build the dark living room, CRT TV and sleeping cat."""
import bpy
import math
from mathutils import Vector

# ---------------------------------------------------------------- clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials):
    bpy.data.materials.remove(m)
for ng in list(bpy.data.node_groups):
    bpy.data.node_groups.remove(ng)
for im in list(bpy.data.images):
    if im.users == 0:
        bpy.data.images.remove(im)

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.film_transparent = False
sc.world.color = (0.006, 0.009, 0.016)
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.010, 0.016, 0.028, 1)
bg.inputs['Strength'].default_value = 0.45

# ------------------------------------------------------------------ materials
def material(name, color, metallic=0.0, rough=0.5, emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = tuple(color) + (1,)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    if emission is not None:
        p.inputs['Emission Color'].default_value = tuple(emission) + (1,)
        p.inputs['Emission Strength'].default_value = strength
    return m

def noisy_material(name, color_a, color_b, scale, rough_a, rough_b, bump=0.06):
    m = material(name, color_a, rough=(rough_a + rough_b) / 2)
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    tex = nt.nodes.new('ShaderNodeTexNoise')
    tex.name = 'Grain'
    tex.inputs['Scale'].default_value = scale
    tex.inputs['Detail'].default_value = 3.0
    tex.inputs['Roughness'].default_value = 0.7
    tex.location = (-520, 100)
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.location = (-300, 120)
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = tuple(color_a) + (1,)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = tuple(color_b) + (1,)
    nt.links.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeValToRGB')
    rr.location = (-300, -120)
    rr.color_ramp.elements[0].color = (rough_a,) * 3 + (1,)
    rr.color_ramp.elements[1].color = (rough_b,) * 3 + (1,)
    nt.links.new(tex.outputs['Fac'], rr.inputs['Fac'])
    nt.links.new(rr.outputs['Color'], p.inputs['Roughness'])
    if bump:
        b = nt.nodes.new('ShaderNodeBump')
        b.name = 'SurfaceBump'
        b.inputs['Strength'].default_value = bump
        b.inputs['Distance'].default_value = 0.012
        b.location = (-60, -180)
        nt.links.new(tex.outputs['Fac'], b.inputs['Height'])
        nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m

mat_plastic = noisy_material('TV_Scuffed_Cream_Plastic', (0.45, 0.42, 0.35),
                             (0.62, 0.58, 0.48), 85, 0.42, 0.78, bump=0.10)
mat_plastic_dark = noisy_material('TV_Dark_Grey_Plastic', (0.10, 0.10, 0.11),
                                  (0.19, 0.19, 0.20), 120, 0.40, 0.72, bump=0.08)
mat_bezel = material('TV_Bezel_Inner', (0.018, 0.021, 0.025), rough=0.55)
mat_metal = material('Brushed_Metal', (0.28, 0.30, 0.31), metallic=0.8, rough=0.34)
mat_rubber = material('Rubber_Feet', (0.03, 0.03, 0.032), rough=0.9)
mat_carpet = noisy_material('Room_Carpet_Teal', (0.035, 0.055, 0.058),
                            (0.085, 0.105, 0.100), 260, 0.85, 1.0, bump=0.22)
mat_wall = noisy_material('Room_Wall_Dark', (0.035, 0.039, 0.050),
                          (0.065, 0.071, 0.083), 55, 0.85, 1.0, bump=0.04)
mat_wood = noisy_material('Stand_Wood', (0.075, 0.045, 0.030),
                          (0.16, 0.10, 0.065), 22, 0.35, 0.62, bump=0.10)
mat_couch = noisy_material('Couch_Fabric', (0.045, 0.040, 0.055),
                           (0.09, 0.08, 0.10), 120, 0.85, 1.0, bump=0.12)
mat_cat = noisy_material('Cat_Fur', (0.075, 0.055, 0.045),
                         (0.16, 0.115, 0.085), 180, 0.85, 1.0, bump=0.25)
mat_cat_dark = material('Cat_Dark_Fur', (0.045, 0.033, 0.028), rough=0.95)
mat_eye = material('Cat_Eye_Glow', (0.05, 0.10, 0.08), emission=(0.25, 0.95, 0.55), strength=1.2)
mat_dust = material('Moon_Dust', (0.1, 0.1, 0.1), emission=(0.35, 0.55, 0.8), strength=0.5)
mat_screen_glow = material('Screen_Spill', (0.02, 0.05, 0.08),
                           emission=(0.12, 0.70, 1.0), strength=2.0)

# ------------------------------------------------------------------- geometry
def add_box(name, loc, size, mat, bevel=0.0, parent=None, rot=None):
    hx, hy, hz = [s * 0.5 for s in size]
    verts = [(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),
             (-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz)]
    faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me = bpy.data.meshes.new(name + '_mesh')
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    if mat:
        ob.data.materials.append(mat)
    if bevel:
        mod = ob.modifiers.new('soft_edges', 'BEVEL')
        mod.width = bevel
        mod.segments = 3
        mod.affect = 'EDGES'
        wn = ob.modifiers.new('weighted_normals', 'WEIGHTED_NORMAL')
        wn.keep_sharp = True
    return ob

def add_cyl(name, loc, radius, depth, mat, verts=24, parent=None, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=(0,0,0))
    ob = bpy.context.object
    ob.name = name
    if parent:
        ob.parent = parent
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    if mat:
        ob.data.materials.append(mat)
    return ob

def add_uvsphere(name, loc, scale, mat, parent=None, seg=20, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=(0,0,0))
    ob = bpy.context.object
    ob.name = name
    if parent:
        ob.parent = parent
    ob.location = loc
    ob.scale = scale
    if mat:
        ob.data.materials.append(mat)
    return ob

# ---- room shell
add_box('Room_Floor', (0, 0, -0.06), (18, 18, 0.12), mat_carpet)
add_box('Room_BackWall', (0, 2.0, 2.3), (18, 0.12, 4.6), mat_wall)
add_box('Room_LeftWall', (-5.2, 0, 2.3), (0.12, 9, 4.6), mat_wall)
add_box('Room_RightWall', (5.2, 0, 2.3), (0.12, 9, 4.6), mat_wall)
add_box('Room_Ceiling', (0, 0, 4.6), (18, 9, 0.12), mat_wall)
add_box('Room_Baseboard', (0, 1.92, 0.08), (18, 0.06, 0.16), mat_plastic_dark)

# window with blinds on the back-left wall
add_box('Window_Glow', (-2.7, 1.92, 2.7), (2.0, 0.03, 1.5),
        material('Window_Moonlight', (0.35, 0.50, 0.75), emission=(0.35, 0.55, 0.85), strength=1.5))
for i in range(9):
    add_box('Blind_%02d' % i, (-2.7, 1.88, 2.02 + i * 0.17), (2.06, 0.025, 0.035), mat_wall)
add_box('Window_Frame_T', (-2.7, 1.86, 3.48), (2.2, 0.09, 0.09), mat_dust)
add_box('Window_Frame_B', (-2.7, 1.86, 1.92), (2.2, 0.09, 0.09), mat_dust)

# couch silhouette (right) and a low table
add_box('Couch_Base', (3.4, 0.35, 0.30), (2.3, 1.2, 0.6), mat_couch, bevel=0.10)
add_box('Couch_Back', (3.4, 0.92, 0.80), (2.3, 0.28, 1.0), mat_couch, bevel=0.10)
add_box('Couch_Arm_L', (2.28, 0.35, 0.62), (0.25, 1.2, 0.65), mat_couch, bevel=0.07)
add_box('Couch_Arm_R', (4.52, 0.35, 0.62), (0.25, 1.2, 0.65), mat_couch, bevel=0.07)
add_box('Coffee_Table_Top', (2.25, -1.55, 0.42), (1.3, 0.7, 0.06), mat_wood, bevel=0.02)
for dx in (-0.55, 0.55):
    for dy in (-0.25, 0.25):
        add_box('Table_Leg', (2.25 + dx, -1.55 + dy, 0.21), (0.06, 0.06, 0.42), mat_wood)

# ---- TV stand
add_box('Stand_Top', (0, 0.0, 0.46), (1.42, 0.92, 0.07), mat_wood, bevel=0.02)
add_box('Stand_Body', (0, 0.10, 0.25), (1.30, 0.78, 0.36), mat_wood, bevel=0.02)
for dx in (-0.55, 0.55):
    for dy in (-0.30, 0.38):
        add_box('Stand_Leg', (dx, dy, 0.10), (0.07, 0.07, 0.20), mat_wood)

# ---- CRT cabinet (hollow shell so the miniature world fits behind the glass)
ZC = 0.98
add_box('TV_Back', (0, 0.345, ZC), (1.04, 0.07, 0.96), mat_plastic, bevel=0.035)
add_box('TV_LeftSide', (-0.49, -0.005, ZC), (0.06, 0.75, 0.96), mat_plastic, bevel=0.025)
add_box('TV_RightSide', (0.49, -0.005, ZC), (0.06, 0.75, 0.96), mat_plastic, bevel=0.025)
add_box('TV_Top', (0, -0.005, 1.435), (1.04, 0.75, 0.06), mat_plastic, bevel=0.03)
add_box('TV_Bottom', (0, -0.005, 0.525), (1.04, 0.75, 0.06), mat_plastic, bevel=0.03)
# front bezel, opening x +/-0.36, z 0.91..1.41
add_box('TV_Front_Left', (-0.435, -0.375, ZC), (0.17, 0.055, 0.96), mat_plastic, bevel=0.025)
add_box('TV_Front_Right', (0.435, -0.375, ZC), (0.17, 0.055, 0.96), mat_plastic, bevel=0.025)
add_box('TV_Front_Top', (0, -0.375, 1.435), (0.70, 0.055, 0.055), mat_plastic, bevel=0.02)
add_box('TV_Front_Bottom', (0, -0.375, 0.705), (0.70, 0.055, 0.41), mat_plastic, bevel=0.025)
# inner black bezel lips
add_box('Bezel_Lip_L', (-0.355, -0.408, 1.16), (0.012, 0.012, 0.51), mat_bezel)
add_box('Bezel_Lip_R', (0.355, -0.408, 1.16), (0.012, 0.012, 0.51), mat_bezel)
add_box('Bezel_Lip_T', (0, -0.408, 1.414), (0.72, 0.012, 0.012), mat_bezel)
add_box('Bezel_Lip_B', (0, -0.408, 0.906), (0.72, 0.012, 0.012), mat_bezel)

# speaker grille (lower-left)
for i in range(11):
    add_box('Speaker_Slot_%02d' % i, (-0.19, -0.407, 0.60 + i * 0.028),
            (0.28, 0.008, 0.014), mat_plastic_dark, bevel=0.004)
# dials and knobs (lower-right)
for i, x in enumerate((0.14, 0.26, 0.36)):
    add_cyl('Dial_%d' % i, (x, -0.412, 0.70), 0.036, 0.022, mat_plastic_dark,
            rot=(math.pi / 2, 0, 0))
    add_cyl('Dial_Cap_%d' % i, (x, -0.428, 0.70), 0.022, 0.008, mat_metal,
            rot=(math.pi / 2, 0, 0))
# tuning strip
add_box('Tuning_Strip', (0.25, -0.407, 0.84), (0.20, 0.008, 0.055), mat_plastic_dark)
for i in range(7):
    add_box('Tuning_Mark_%d' % i, (0.17 + i * 0.026, -0.412, 0.84),
            (0.004, 0.004, 0.028), mat_dust)
# vents on the sides and top
for i in range(7):
    add_box('Vent_R_%02d' % i, (0.521, -0.18 + i * 0.05, ZC), (0.008, 0.018, 0.44), mat_plastic_dark)
    add_box('Vent_T_%02d' % i, (-0.30 + i * 0.10, 0.02, 1.468), (0.045, 0.42, 0.008), mat_plastic_dark)
# feet and rabbit-ear antenna
for dx in (-0.42, 0.42):
    add_box('TV_Foot', (dx, -0.08, 0.495), (0.12, 0.20, 0.035), mat_rubber, bevel=0.01)
for sgn in (-1, 1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.008, depth=0.85, location=(0,0,0))
    rod = bpy.context.object
    rod.name = 'Antenna_%s' % ('L' if sgn < 0 else 'R')
    rod.parent = None
    rod.location = (sgn * 0.06, 0.18, 1.86)
    rod.rotation_euler = (0.42, sgn * 0.55, sgn * 0.30)
    rod.data.materials.append(mat_metal)
add_cyl('Antenna_Base', (0, 0.18, 1.47), 0.055, 0.04, mat_plastic_dark)

# ---- curved phosphor glass with procedural CRT pattern
def build_screen():
    W, H = 0.72, 0.52
    nx, ny = 28, 22
    verts, uvs, faces = [], [], []
    for j in range(ny + 1):
        v = j / ny
        for i in range(nx + 1):
            u = i / nx
            x = (u - 0.5) * W
            z = (v - 0.5) * H
            bulge = -0.030 * (1 - (2*u - 1)**2) * (1 - (2*v - 1)**2)
            verts.append((x, bulge, z))
            uvs.append((u, v))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a+1, a+nx+2, a+nx+1))
    me = bpy.data.meshes.new('PhosphorGlassMesh')
    me.from_pydata(verts, [], faces)
    me.update()
    uv = me.uv_layers.new(name='UVMap')
    for k, idx in enumerate(me.loops):
        uv.data[k].uv = uvs[idx.vertex_index]
    ob = bpy.data.objects.new('CRT_Phosphor_Glass', me)
    bpy.context.collection.objects.link(ob)
    ob.location = (0, -0.414, 1.16)
    return ob

screen = build_screen()
m = bpy.data.materials.new('CRT_Pattern_Material')
m.use_nodes = True
m.surface_render_method = 'BLENDED'
nt = m.node_tree
nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (900, 0)
mixvis = nt.nodes.new('ShaderNodeMixShader'); mixvis.name = 'VisMix'; mixvis.location = (660, 0)
trans = nt.nodes.new('ShaderNodeBsdfTransparent'); trans.location = (420, -120)
emis = nt.nodes.new('ShaderNodeEmission'); emis.name = 'PatternEmission'; emis.location = (420, 120)
emis.inputs['Strength'].default_value = 1.0
nt.links.new(trans.outputs['BSDF'], mixvis.inputs[1])
nt.links.new(emis.outputs['Emission'], mixvis.inputs[2])
nt.links.new(mixvis.outputs[0], out.inputs['Surface'])
mixvis.inputs[0].default_value = 1.0

tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-1100, 200)
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); sep.location = (-900, 200)
nt.links.new(tc.outputs['UV'], sep.inputs[0])

# white turn-on dot: radial mask around the middle of the glass
dist = nt.nodes.new('ShaderNodeVectorMath'); dist.operation = 'DISTANCE'; dist.location = (-880, 420)
nt.links.new(tc.outputs['UV'], dist.inputs[0])
center = nt.nodes.new('ShaderNodeCombineXYZ'); center.location = (-1100, 420)
center.inputs['X'].default_value = 0.5
center.inputs['Y'].default_value = 0.5
nt.links.new(center.outputs[0], dist.inputs[1])
radius = nt.nodes.new('ShaderNodeValue'); radius.name = 'DotRadius'; radius.location = (-1080, 620)
radius.outputs[0].default_value = 0.008
div = nt.nodes.new('ShaderNodeMath'); div.operation = 'DIVIDE'; div.location = (-680, 420)
nt.links.new(dist.outputs['Value'], div.inputs[0])
nt.links.new(radius.outputs[0], div.inputs[1])
inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.location = (-470, 420)
inv.inputs[0].default_value = 1.0
nt.links.new(div.outputs[0], inv.inputs[1])
clamp = nt.nodes.new('ShaderNodeClamp'); clamp.location = (-270, 420)
nt.links.new(inv.outputs[0], clamp.inputs[0])

# horizontal scanlines that stretch outward as the dot opens
mul_y = nt.nodes.new('ShaderNodeMath'); mul_y.operation = 'MULTIPLY'; mul_y.location = (-880, -80)
mul_y.inputs[1].default_value = 260.0
nt.links.new(sep.outputs['Y'], mul_y.inputs[0])
sine = nt.nodes.new('ShaderNodeMath'); sine.operation = 'SINE'; sine.location = (-680, -80)
nt.links.new(mul_y.outputs[0], sine.inputs[0])
remap = nt.nodes.new('ShaderNodeMapRange'); remap.location = (-470, -80)
remap.inputs['From Min'].default_value = -1
remap.inputs['From Max'].default_value = 1
remap.inputs['To Min'].default_value = 0.0
remap.inputs['To Max'].default_value = 1.0
nt.links.new(sine.outputs[0], remap.inputs['Value'])
powr = nt.nodes.new('ShaderNodeMath'); powr.operation = 'POWER'; powr.location = (-270, -80)
powr.inputs[1].default_value = 6.0
nt.links.new(remap.outputs[0], powr.inputs[0])
scanamt = nt.nodes.new('ShaderNodeValue'); scanamt.name = 'ScanAmount'; scanamt.location = (-470, -260)
scanamt.outputs[0].default_value = 0.0
scanmix = nt.nodes.new('ShaderNodeMath'); scanmix.operation = 'MULTIPLY'; scanmix.location = (-60, -80)
nt.links.new(powr.outputs[0], scanmix.inputs[0])
nt.links.new(scanamt.outputs[0], scanmix.inputs[1])

# animated noise static
nois = nt.nodes.new('ShaderNodeTexNoise'); nois.name = 'StaticNoise'; nois.location = (-880, -440)
nois.inputs['Scale'].default_value = 1.0
nois.inputs['Detail'].default_value = 1.0
vecmul = nt.nodes.new('ShaderNodeVectorMath'); vecmul.operation = 'MULTIPLY'; vecmul.location = (-1080, -440)
vecmul.inputs[1].default_value = (260, 190, 1)
nt.links.new(tc.outputs['UV'], vecmul.inputs[0])
noff = nt.nodes.new('ShaderNodeCombineXYZ'); noff.name = 'NoiseOffset'; noff.location = (-1080, -650)
noff.inputs['X'].default_value = 0
noff.inputs['Y'].default_value = 0
vadd = nt.nodes.new('ShaderNodeVectorMath'); vadd.operation = 'ADD'; vadd.location = (-880, -650)
nt.links.new(vecmul.outputs[0], vadd.inputs[0])
nt.links.new(noff.outputs[0], vadd.inputs[1])
nt.links.new(vadd.outputs[0], nois.inputs['Vector'])
thresh = nt.nodes.new('ShaderNodeValToRGB'); thresh.location = (-680, -440)
thresh.color_ramp.elements[0].position = 0.47
thresh.color_ramp.elements[0].color = (0, 0, 0, 1)
thresh.color_ramp.elements[1].position = 0.62
thresh.color_ramp.elements[1].color = (1, 1, 1, 1)
nt.links.new(nois.outputs['Fac'], thresh.inputs['Fac'])
staticamt = nt.nodes.new('ShaderNodeValue'); staticamt.name = 'StaticAmount'; staticamt.location = (-680, -680)
staticamt.outputs[0].default_value = 0.0
statmul = nt.nodes.new('ShaderNodeMath'); statmul.operation = 'MULTIPLY'; statmul.location = (-470, -440)
nt.links.new(thresh.outputs['Color'], statmul.inputs[0])
nt.links.new(staticamt.outputs[0], statmul.inputs[1])

# combine white dot + cyan scanlines + static
add1 = nt.nodes.new('ShaderNodeMath'); add1.operation = 'ADD'; add1.location = (140, 300)
nt.links.new(clamp.outputs[0], add1.inputs[0])
nt.links.new(scanmix.outputs[0], add1.inputs[1])
add2 = nt.nodes.new('ShaderNodeMath'); add2.operation = 'ADD'; add2.location = (300, 180)
nt.links.new(add1.outputs[0], add2.inputs[0])
nt.links.new(statmul.outputs[0], add2.inputs[1])
# tint: warm white dot, cold cyan scanlines, neutral static
colmix = nt.nodes.new('ShaderNodeMixRGB'); colmix.blend_type = 'MIX'; colmix.location = (140, 20)
colmix.inputs[1].default_value = (0.86, 0.95, 1.0, 1)
colmix.inputs[2].default_value = (0.10, 0.70, 1.0, 1)
nt.links.new(clamp.outputs[0], colmix.inputs[0])
nt.links.new(colmix.outputs[0], emis.inputs['Color'])
bright = nt.nodes.new('ShaderNodeMath'); bright.name = 'ScreenBrightness'
bright.operation = 'MULTIPLY'; bright.inputs[1].default_value = 0.30; bright.location = (260, 180)
nt.links.new(add2.outputs[0], bright.inputs[0])
nt.links.new(bright.outputs[0], emis.inputs['Strength'])
screen.data.materials.append(m)
print('SCREEN_MATERIAL', m.name)

# ---- sleeping cat on the carpet, in the foreground right of the final shot
cat_root = bpy.data.objects.new('Sleeping_Cat_Root', None)
bpy.context.collection.objects.link(cat_root)
cat_root.location = (1.02, -1.02, 0.0)
cat_body = add_uvsphere('Cat_Body', (0, 0, 0.10), (0.29, 0.20, 0.13), mat_cat, parent=cat_root)
cat_head = add_uvsphere('Cat_Head', (-0.25, 0.06, 0.14), (0.13, 0.12, 0.12), mat_cat, parent=cat_root)
add_uvsphere('Cat_Ear_L', (-0.28, 0.13, 0.235), (0.045, 0.035, 0.06), mat_cat_dark, parent=cat_root)
add_uvsphere('Cat_Ear_R', (-0.19, 0.13, 0.235), (0.045, 0.035, 0.06), mat_cat_dark, parent=cat_root)
for dy in (-0.07, 0.07):
    add_uvsphere('Cat_Eye', (-0.345, dy, 0.15), (0.008, 0.012, 0.008), mat_eye, parent=cat_root, seg=10, rings=6)
# curled tail
for i in range(9):
    a = -0.4 + i * 0.42
    add_uvsphere('Cat_Tail_%d' % i,
                 (0.22 + 0.10 * math.cos(a), 0.08 + 0.09 * math.sin(a), 0.085),
                 (0.045, 0.045, 0.04), mat_cat if i % 2 == 0 else mat_cat_dark,
                 parent=cat_root, seg=10, rings=6)
for dx in (-0.13, 0.13):
    add_uvsphere('Cat_Paw', (-0.14 + dx, -0.13, 0.035), (0.07, 0.055, 0.03), mat_cat_dark, parent=cat_root)

# ---- room lighting
def add_area(name, loc, energy, color, size, target):
    bpy.ops.object.light_add(type='AREA', location=loc)
    o = bpy.context.object
    o.name = name
    o.data.energy = energy
    o.data.color = color
    o.data.size = size
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o

moon = add_area('Light_Window_Moon', (-2.7, 1.55, 2.9), 180, (0.42, 0.62, 1.0), 2.2, (0, -0.5, 0.5))
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        o.data.use_shadow = (o == moon)
add_area('Light_Screen_Spill', (0, -1.0, 1.15), 1.5, (0.16, 0.75, 1.0), 0.65, (0, -0.2, 0.7))
add_area('Light_Warm_Practical', (3.9, -0.6, 2.7), 26, (1.0, 0.52, 0.22), 0.55, (2.6, -0.6, 0.6))
add_area('Light_Cat_Fill', (0.9, -2.2, 1.4), 4, (0.5, 0.72, 1.0), 0.8, (1.0, -1.2, 0.1))

# dust motes suspended in the screen light
for i in range(12):
    import random
    random.seed(100 + i)
    add_uvsphere('Dust_Mote_%02d' % i,
                 (random.uniform(-1.4, 1.4), random.uniform(-2.4, -0.6), random.uniform(0.4, 2.3)),
                 (0.0035, 0.0035, 0.0035), mat_dust, seg=6, rings=4)

print('ROOM_TV_BUILT', len(bpy.data.objects))
