"""Part 2: the miniature cyberpunk alley living inside the CRT glass."""
import bpy
import math
import random
from mathutils import Vector

random.seed(2088)
sc = bpy.context.scene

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

def alpha_emission(name, color, strength, alpha):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = 'BLENDED'
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission'); em.name = 'Glow'
    em.inputs['Color'].default_value = tuple(color) + (1,)
    em.inputs['Strength'].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader'); mix.name = 'AlphaMix'
    mix.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m

def textured(name, a, b, scale, rough_a, rough_b, bump=0.1):
    m = material(name, a, rough=(rough_a + rough_b) / 2)
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = 4
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = tuple(a) + (1,)
    r.color_ramp.elements[1].color = tuple(b) + (1,)
    r.color_ramp.elements[0].position = 0.28
    r.color_ramp.elements[1].position = 0.72
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], p.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeValToRGB')
    rr.color_ramp.elements[0].color = (rough_a,) * 3 + (1,)
    rr.color_ramp.elements[1].color = (rough_b,) * 3 + (1,)
    nt.links.new(n.outputs['Fac'], rr.inputs['Fac'])
    nt.links.new(rr.outputs['Color'], p.inputs['Roughness'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = bump
    bp.inputs['Distance'].default_value = 0.35
    nt.links.new(n.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m

mat_void = material('Alley_Void_Back', (0.002, 0.003, 0.005), rough=1.0)
mat_asphalt = textured('Alley_Wet_Asphalt', (0.012, 0.018, 0.023),
                       (0.055, 0.065, 0.075), 32, 0.07, 0.42, bump=0.20)
mat_puddle = material('Alley_Puddle_Mirror', (0.008, 0.014, 0.020), metallic=0.85, rough=0.035)
mat_concrete = textured('Alley_Concrete', (0.014, 0.017, 0.023),
                        (0.045, 0.050, 0.062), 8, 0.72, 0.96, bump=0.25)
mat_brick = textured('Alley_Brick', (0.030, 0.016, 0.020),
                     (0.075, 0.038, 0.038), 13, 0.75, 0.95, bump=0.3)
mat_metal_dark = material('Alley_Metal_Dark', (0.045, 0.05, 0.06), metallic=0.65, rough=0.38)
mat_plastic_light = material('Alley_Pale_Plastic', (0.30, 0.30, 0.28), rough=0.55)
mat_fig = material('Figure_Dark_Coat', (0.018, 0.020, 0.028), rough=0.55, metallic=0.15)
mat_umb = material('Umbrella_Fabric', (0.035, 0.018, 0.035), rough=0.42)
mat_steam = alpha_emission('Cart_Steam', (0.55, 0.75, 0.85), 0.25, 0.16)

def neon(name, color, strength=12):
    m = material(name, (0.01, 0.01, 0.01), rough=0.4, emission=color, strength=strength)
    return m

mat_neon_magenta = neon('Neon_Magenta', (1.0, 0.06, 0.52), 5.0)
mat_neon_amber = neon('Neon_Amber', (1.0, 0.42, 0.05), 4.8)
mat_neon_cyan = neon('Neon_Cyan', (0.06, 0.88, 1.0), 5.4)
mat_neon_pink2 = neon('Neon_HotPink', (1.0, 0.22, 0.66), 4.0)
mat_text_magenta = neon('Kanji_Magenta', (1.0, 0.05, 0.45), 13)
mat_text_cyan = neon('Kanji_Cyan', (0.05, 0.90, 1.0), 13)
mat_text_amber = neon('Kanji_Amber', (1.0, 0.42, 0.04), 12)
mat_text_pink = neon('Kanji_Pink', (1.0, 0.25, 0.65), 11)
mat_window = neon('Window_Lights', (0.95, 0.62, 0.22), 1.6)
mat_window_cold = neon('Window_Lights_Cold', (0.22, 0.75, 0.95), 1.2)
mat_holo = alpha_emission('Hologram_Cyan', (0.10, 0.85, 1.0), 3.0, 0.42)
mat_holo.name = 'Hologram_Cyan'
mat_rain = alpha_emission('Rain_Streaks', (0.55, 0.85, 1.0), 1.5, 0.42)

# ---------------------------------------------------------------- alley root
root = bpy.data.objects.new('ALLEY_MINIATURE_ROOT', None)
bpy.context.collection.objects.link(root)
root.location = (0, -0.414, 1.16)
root.scale = (0.012, 0.012, 0.012)
root['note'] = 'Miniature world physically inside the CRT glass; 1 local unit = 12 mm'

def box(name, loc, size, mat, parent=root, bevel=0.0, rot=None):
    hx, hy, hz = [s * 0.5 for s in size]
    verts = [(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),
             (-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz)]
    faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me = bpy.data.meshes.new(name + '_mesh')
    me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    if mat:
        ob.data.materials.append(mat)
    if bevel:
        md = ob.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = 2
    return ob

def cyl(name, loc, radius, depth, mat, parent=root, rot=None, verts=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=(0,0,0))
    ob = bpy.context.object
    ob.name = name
    ob.parent = parent
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    if mat:
        ob.data.materials.append(mat)
    return ob

def sphere(name, loc, scale, mat, parent=root, seg=12, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=(0,0,0))
    ob = bpy.context.object
    ob.name = name
    ob.parent = parent
    ob.location = loc
    ob.scale = scale
    if mat:
        ob.data.materials.append(mat)
    return ob

def tube(name, points, radius, mat, parent=root):
    cu = bpy.data.curves.new(name + '_curve', 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = 4
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    sp = cu.splines.new('POLY')
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = tuple(co) + (1,)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.parent = parent
    ob.data.materials.append(mat)
    return ob

# ------------------------------------------------------------ street + sidewalks
box('Alley_Street', (0, 31, -18.45), (38, 76, 0.55), mat_asphalt)
box('Alley_Curb_L', (-17.2, 31, -17.85), (2.0, 76, 0.9), mat_concrete)
box('Alley_Curb_R', (17.2, 31, -17.85), (2.0, 76, 0.9), mat_concrete)
box('Alley_Dark_Ceiling', (0, 31, 30), (70, 78, 0.5), mat_void)
box('Alley_Back_Wall', (0, 70, 4), (70, 0.6, 55), mat_void)

# puddles — elongated flattened mirrors with colored edges
for i in range(26):
    y = random.uniform(2, 66)
    x = random.uniform(-13, 13)
    sx = random.uniform(1.5, 5.5)
    sy = random.uniform(0.8, 3.0)
    box('Puddle_%02d' % i, (x, y, -18.155), (sx, sy, 0.02), mat_puddle)
# neon colour smears on the wet ground (fake reflections)
for i in range(18):
    y = random.uniform(4, 64)
    x = random.choice((-10, -5, 5, 10)) + random.uniform(-2, 2)
    col = random.choice((mat_neon_magenta, mat_neon_amber, mat_neon_cyan))
    box('Reflection_%02d' % i, (x, y, -18.13), (random.uniform(0.2,0.6), random.uniform(2,6), 0.01),
        col, bevel=0.0)

# ------------------------------------------------------------------- buildings
def facade(side, y, depth, height, mat, idx):
    xin = side * 17.5
    xmid = side * (17.5 + depth / 2)
    box('Building_%s_%d' % (side, idx), (xmid, y, -18 + height / 2),
        (depth, 15.5, height), mat)
    # inner face panel lines
    for k in range(4):
        box('PanelLine_%s_%d_%d' % (side, idx, k),
            (xin - side * 0.08, y - 5 + k * 3.4, -16 + height * 0.6),
            (0.14, 0.12, height * 0.8), mat_metal_dark)
    # window grid on the alley-facing wall
    warm = (idx % 3 != 0)
    wm = mat_window if warm else mat_window_cold
    cols = 3
    rows = max(2, int(height / 8))
    for c in range(cols):
        for r in range(rows):
            if random.random() < 0.28:
                continue
            wz = -13 + r * 7.2
            if wz > -18 + height - 2:
                continue
            wy = y - 5.2 + c * 4.6
            box('Window_%s_%d_%d_%d' % (side, idx, c, r),
                (xin - side * 0.12, wy, wz), (0.16, 2.4, 2.9), wm)
    # AC boxes and pipes
    if idx % 2 == 0:
        box('AC_Unit_%s_%d' % (side, idx), (xin - side * 0.9, y + 1.5, 3.5),
            (1.8, 2.6, 1.9), mat_plastic_light, bevel=0.15)
        cyl('AC_Fan_%s_%d' % (side, idx), (xin - side * 1.85, y + 1.5, 3.5),
            0.75, 0.1, mat_metal_dark, rot=(0, math.pi / 2, 0), verts=16)
    tube('Pipe_%s_%d' % (side, idx),
         [(xin - side*0.25, y-7, -14), (xin - side*0.25, y-7, -18+height-3),
          (xin - side*1.2, y-7, -18+height-3)], 0.16, mat_metal_dark)
    # fire escape hints
    if idx % 3 == 1:
        for r in range(2):
            box('Ledge_%s_%d_%d' % (side, idx, r),
                (xin - side * 0.7, y, -6 + r * 9), (1.5, 8, 0.2), mat_metal_dark)

for i, y in enumerate((9, 24, 40, 56)):
    facade(-1, y, random.uniform(7, 11), random.uniform(34, 46),
           mat_brick if i % 2 == 0 else mat_concrete, i)
for i, y in enumerate((13, 29, 46, 61)):
    facade(1, y, random.uniform(7, 11), random.uniform(32, 48),
           mat_concrete if i % 2 == 0 else mat_brick, i)

# overhead cables and hanging lantern wires
for i, y in enumerate((11, 19, 33, 43, 52, 63)):
    z = random.uniform(7, 17)
    tube('Cable_%02d' % i,
         [(-19, y, z + random.uniform(-2,2)), (0, y + 1.2, z - 2.2), (19, y, z + random.uniform(-2,2))],
         0.075, mat_metal_dark)
for i, y in enumerate((15, 27, 39, 51)):
    tube('LanternWire_%02d' % i, [(-18, y, 14), (-9, y, 11), (0, y, 10.5)], 0.05, mat_metal_dark)
    for j, x in enumerate((-13, -7)):
        sphere('PaperLantern_%d_%d' % (i, j), (x, y, 11.0 - abs(x)*0.09),
               (0.85, 0.85, 1.05), mat_neon_amber if j == 0 else mat_neon_magenta, seg=10, rings=7)

# ----------------------------------------------------------------- neon kanji
FONT = None
for fp in ('/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc',
           '/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc',
           '/usr/share/fonts/noto-cjk/NotoSansCJK-Medium.ttc'):
    try:
        FONT = bpy.data.fonts.load(fp)
        print('FONT_LOADED', fp)
        break
    except Exception as e:
        pass

def kanji_sign(name, text, loc, side, colmat, size=4.2, rot_z=0, vertical=False):
    # side: -1 = left wall facing +X, 1 = right wall facing -X
    px = loc[0]
    py = loc[1]
    pz = loc[2]
    box(name + '_Bracket', (side*14.2, py, pz-2.5), (4.5, 0.35, 0.35), mat_metal_dark)
    plate = box(name + '_Panel', (px, py, pz), (0.5, 3.2 if vertical else 9.0,
                                               11.0 if vertical else 3.4), mat_metal_dark, bevel=0.15)
    box(name + '_Edge', (px - side*0.32, py, pz), (0.12, 3.4 if vertical else 9.2,
                                                  11.2 if vertical else 3.6), colmat, bevel=0.06)
    cu = bpy.data.curves.new(name + '_text', 'FONT')
    cu.body = text.replace('|', '\n') if vertical else text
    if FONT:
        cu.font = FONT
    cu.size = size
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.extrude = 0.15
    cu.bevel_depth = 0.035
    cu.space_line = 0.85
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.parent = root
    ob.location = (px - side*0.45, py, pz)
    ob.scale = (1.0, 2.35, 0.58)
    # text plane default faces +Z; rotate it to face into the alley (+X or -X)
    ob.rotation_euler = (math.pi / 2, 0, math.pi / 2 if side < 0 else -math.pi / 2)
    ob.data.materials.append({'Neon_Magenta':mat_text_magenta,'Neon_Cyan':mat_text_cyan,
                              'Neon_Amber':mat_text_amber,'Neon_HotPink':mat_text_pink}.get(colmat.name, colmat))
    return ob


def hanging_sign(name, y, z, text, colmat):
    box(name + '_Bar', (0, y, z + 3.4), (26, 0.3, 0.3), mat_metal_dark)
    box(name + '_Panel', (0, y, z), (0.35, 20, 4.6), mat_metal_dark, bevel=0.2)
    box(name + '_Trim', (0, y + 0.25, z), (0.12, 20.4, 5.0), colmat, bevel=0.1)
    cu = bpy.data.curves.new(name + '_txt', 'FONT')
    cu.body = text
    if FONT:
        cu.font = FONT
    cu.size = 3.1
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = 0.12
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.parent = root
    ob.location = (0, y + 0.55, z)
    ob.rotation_euler = (math.pi / 2, 0, 0)
    ob.scale = (1, 2.1, 0.95)
    ob.data.materials.append(colmat)
    return ob

hanging_sign('Hanging_Sign_1', 22, -4.0, '電脳ラーメン', mat_text_cyan)
hanging_sign('Hanging_Sign_2', 38, -5.0, '雨夜の東京', mat_text_magenta)
hanging_sign('Hanging_Sign_3', 53, -3.0, '未来市', mat_text_amber)

kanji_sign('Sign_MagicNoodles', '拉|麺|大|王', (-12.5, 17, -2.5), -1, mat_neon_magenta, 4.6, vertical=True)
kanji_sign('Sign_ElectricBrain', '電|脳|夜|市', (12.5, 30, -3.0), 1, mat_neon_cyan, 4.4, vertical=True)
kanji_sign('Sign_RainBar', '雨|の|店', (-12.5, 38, -4.0), -1, mat_neon_amber, 4.2, vertical=True)
kanji_sign('Sign_Sushi', '寿|司', (12.5, 48, -3.5), 1, mat_neon_magenta, 5.0, vertical=True)
kanji_sign('Sign_Open', '営業中', (-12.5, 55, -6.0), -1, mat_neon_pink2, 3.6)
kanji_sign('Sign_Hotel', 'ネット|カフェ', (12.5, 12, -5.0), 1, mat_neon_amber, 2.9)
# little horizontal shop awnings with emissive trim
for i, (side, y) in enumerate(((-1, 20), (1, 34), (-1, 47))):
    box('Awning_%d' % i, (side*14.5, y, -4.0), (5.5, 7.0, 0.22),
        mat_neon_magenta if i != 1 else mat_neon_cyan, bevel=0.06)
    box('Awning_Shade_%d' % i, (side*15.5, y, -4.3), (3.5, 7.0, 0.18), mat_umb)

# small point lights at the signs (Eevee needs real lights to spill color)
def point(name, loc, energy, color, radius=0.4):
    bpy.ops.object.light_add(type='POINT', location=(0,0,0))
    o = bpy.context.object
    o.name = name
    o.parent = root
    o.location = loc
    o.data.energy = energy * 0.013
    o.data.color = color
    o.data.shadow_soft_size = radius
    o.data.use_shadow = False
    return o

point('Light_Sign_Magenta_1', (-13, 17, 7), 55, (1.0, 0.05, 0.45))
point('Light_Sign_Magenta_2', (13, 48, 6), 45, (1.0, 0.10, 0.50))
point('Light_Sign_Cyan', (13, 30, 8), 60, (0.05, 0.85, 1.0))
point('Light_Sign_Amber', (-13, 38, 4), 42, (1.0, 0.45, 0.05))
point('Light_Lantern_1', (-9, 15, 10), 25, (1.0, 0.45, 0.10))
point('Light_Lantern_2', (-5, 39, 10), 22, (1.0, 0.10, 0.50))
point('Light_Alley_Fill', (0, 28, 6), 55, (0.16, 0.42, 0.78), 6.0)
point('Light_Alley_Warm', (-4, 20, -6), 35, (0.95, 0.30, 0.10), 4.0)
point('Light_Alley_Cool', (4, 45, -6), 32, (0.08, 0.55, 0.95), 4.0)

# --------------------------------------------------------------- noodle carts
def noodle_cart(name, x, y, z, accent):
    g = bpy.data.objects.new(name + '_Root', None)
    bpy.context.collection.objects.link(g)
    g.parent = root
    g.location = (x, y, z)
    def cb(n, loc, size, mat, bev=0.0):
        hx, hy, hz = [s*.5 for s in size]
        verts=[(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),
               (-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz)]
        faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        me=bpy.data.meshes.new(n); me.from_pydata(verts,[],faces); me.update()
        o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o)
        o.parent=g; o.location=loc
        o.data.materials.append(mat)
        if bev:
            md=o.modifiers.new('bev','BEVEL'); md.width=bev; md.segments=2
        return o
    cb(name+'_Counter', (0,0,2.8), (8.5,4.6,0.6), mat_plastic_light, 0.18)
    cb(name+'_Base', (0,0,0.9), (8.0,4.2,3.2), mat_metal_dark, 0.2)
    for dx in (-3.3,3.3):
        for dy in (-1.6,1.6):
            cb(name+'_Wheel', (dx,dy,-0.5), (1.0,0.6,1.0), mat_rubber_local)
    # striped canopy
    for i in range(8):
        cb(name+'_Canopy_%d'%i, (-3.5+i,0,7.4), (1.0,5.6,0.18),
           accent if i%2==0 else mat_plastic_light)
    for dx in (-4,4):
        for dy in (-2.5,2.5):
            cb(name+'_Post', (dx,dy,5.0), (0.2,0.2,4.5), mat_metal_dark)
    cb(name+'_Menu', (0,-2.9,5.6), (5.5,0.15,2.6), mat_metal_dark)
    for i in range(3):
        cb(name+'_MenuLine_%d'%i, (0,-3.02,4.9+i*0.7), (4.4,0.06,0.20), accent)
    # bowls and a steaming pot
    for i in range(4):
        cyl(name+'_Bowl_%d'%i, (-2.6+i*1.7, 0.2, 3.35), 0.52, 0.35, mat_plastic_light, parent=g)
    cyl(name+'_Pot', (3.0,0,3.5), 1.0, 0.9, mat_metal_dark, parent=g)
    for i in range(3):
        sphere(name+'_Steam_%d'%i, (3.0+random.uniform(-.4,.4), random.uniform(-.4,.4), 5.0+i*1.1),
               (0.7+i*0.25,0.7+i*0.25,0.45), mat_steam, parent=g, seg=8, rings=5)
    sphere(name+'_Lamp', (0, -2.5, 8.0), (0.7,0.7,0.7), accent, parent=g, seg=8, rings=6)
    return g

mat_rubber_local = material('Cart_Wheels', (0.02,0.02,0.025), rough=0.9)
noodle_cart('Noodle_Cart_A', -11.0, 19.0, -18.1, mat_neon_amber)
noodle_cart('Noodle_Cart_B', 10.5, 42.0, -18.1, mat_neon_magenta)
point('Light_Cart_A', (-10, 19, -12), 30, (1.0, 0.55, 0.15))
point('Light_Cart_B', (10, 42, -12), 28, (1.0, 0.13, 0.55))

# ---------------------------------------------------------- lone umbrella figure
fig = bpy.data.objects.new('Lone_Figure_Root', None)
bpy.context.collection.objects.link(fig)
fig.parent = root
fig.location = (-8.0, 31.0, -18.1)
cyl('Figure_Torso', (0,0,5.2), 1.15, 4.2, mat_fig, parent=fig, verts=10)
sphere('Figure_Head', (0,0,8.0), (0.85,0.85,0.95), mat_fig, parent=fig)
for dx in (-0.5,0.5):
    cyl('Figure_Leg_%s'%dx, (dx,0,1.5), 0.34, 3.4, mat_fig, parent=fig, verts=8)
cyl('Umbrella_Shaft', (0,0,10.3), 0.09, 4.6, mat_metal_dark, parent=fig, verts=8)
bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=4.5, radius2=0.35, depth=1.5, location=(0,0,0))
umb = bpy.context.object
umb.name = 'Umbrella_Canopy'
umb.parent = fig
umb.location = (0,0,12.2)
umb.data.materials.append(mat_umb)
for i in range(10):
    a = i * 2 * math.pi / 10
    tube('Umbrella_Rib_%d'%i,
         [(0,0,12.9), (4.2*math.cos(a),4.2*math.sin(a),11.6)],
         0.035, mat_metal_dark, parent=fig)
# dark reflection/shadow puddle at the figure's feet
box('Figure_Reflection', (0,0,-0.02), (5.5,4.5,0.03), mat_puddle, parent=fig)
point('Light_Figure_Rim', (2,36,-9), 18, (0.15,0.65,1.0))

# --------------------------------------------------------------- holograms
def holo_panel(name, loc, text, size, rot=0):
    box(name+'_Frame', loc, (0.2, 6.5, 8.5), mat_metal_dark, bevel=0.2)
    cu = bpy.data.curves.new(name+'_holo_text','FONT')
    cu.body = text
    if FONT: cu.font = FONT
    cu.size = size
    cu.align_x='CENTER'; cu.align_y='CENTER'
    cu.extrude=0.05
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.parent=root
    o.location = (loc[0]-0.25, loc[1], loc[2])
    o.scale = (1, 2.35, 0.8)
    o.rotation_euler = (math.pi/2, 0, -math.pi/2)
    o.data.materials.append(mat_holo)
    return o

holo_panel('Hologram_Net', (0.5, 25, 7.5), '電脳', 3.6)
holo_panel('Hologram_Ad', (-2.0, 50, 9.0), '未来', 3.2)
bpy.ops.mesh.primitive_torus_add(major_radius=2.6, minor_radius=0.13,
                                 major_segments=24, minor_segments=6, location=(0,0,0))
ht = bpy.context.object
ht.name = 'Hologram_Ring'
ht.parent = root
ht.location = (2, 37, 6)
ht.rotation_euler = (math.pi/2, 0, 0)
ht.data.materials.append(mat_holo)

# ------------------------------------------------------------------- rain
# rain is built from individual glowing streaks (broad curtains washed out the view)

# individual near-camera drops
for i in range(90):
    x = random.uniform(-12,12); y = random.uniform(3,66); z = random.uniform(-16,18)
    d = box('RainDrop_%02d'%i, (x,y,z), (0.05,0.05,random.uniform(1.4,3.2)),
            mat_rain, bevel=0.0)

# extra grime/detail: trash, vents, signs' brackets
for i in range(20):
    x = random.choice((-1,1))*random.uniform(14,16)
    y = random.uniform(3,66)
    box('Trash_%02d'%i,(x,y,-17.4),(random.uniform(.5,1.4),random.uniform(.5,1.4),random.uniform(.4,1.2)),
        mat_metal_dark if i%2 else mat_concrete)


# ------------------------------------------------------ glowing gate at the far end
for sx, col in ((-1, mat_neon_magenta), (1, mat_neon_cyan)):
    box('EndGate_Pillar_%s' % sx, (sx*10, 63, -10), (0.8, 0.8, 23), col, bevel=0.15)
    box('EndGate_PillarDark_%s' % sx, (sx*10, 63.5, -10), (1.5, 1.2, 23), mat_metal_dark)
box('EndGate_Beam', (0, 63, 0.5), (22, 1.0, 1.0), mat_neon_amber, bevel=0.2)
box('EndGate_BeamDark', (0, 63.6, 0.5), (23, 1.2, 1.8), mat_metal_dark)
bpy.ops.mesh.primitive_torus_add(major_radius=7.5, minor_radius=0.22,
                                 major_segments=32, minor_segments=8, location=(0,0,0))
gate_ring = bpy.context.object
gate_ring.name = 'EndGate_Halo'
gate_ring.parent = root
gate_ring.location = (0, 64, -8)
gate_ring.rotation_euler = (math.pi/2, 0, 0)
gate_ring.data.materials.append(mat_neon_cyan)
cu = bpy.data.curves.new('EndGate_Kanji_text', 'FONT')
cu.body = '東京'
if FONT:
    cu.font = FONT
cu.size = 4.2
cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
cu.extrude = 0.2
gate_text = bpy.data.objects.new('EndGate_Kanji', cu)
bpy.context.collection.objects.link(gate_text)
gate_text.parent = root
gate_text.location = (0, 64.2, -8)
gate_text.rotation_euler = (math.pi/2, 0, 0)
gate_text.scale = (1, 2.3, 1.1)
gate_text.data.materials.append(mat_text_magenta)
point('Light_EndGate', (0, 62, -8), 110, (0.25, 0.75, 1.0), 5.0)
point('Light_EndGate_Warm', (0, 61, -13), 65, (1.0, 0.28, 0.10), 4.0)

print('ALLEY_BUILT', len(bpy.data.objects))
