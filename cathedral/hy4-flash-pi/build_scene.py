"""Procedural build: tiny gothic cathedral inside a cut-crystal perfume bottle.
Executed inside Blender via the Blender MCP tool.
"""
import bpy, math, random, os
from mathutils import Vector

random.seed(1729)
ROOT = "/home/vaibhav/work/blender-test/cathedral/hy4-flash"

# ---------------------------------------------------------------------------
# scene reset / collections
# ---------------------------------------------------------------------------
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for store in (bpy.data.materials, bpy.data.meshes, bpy.data.cameras,
              bpy.data.lights, bpy.data.actions, bpy.data.worlds,
              bpy.data.node_groups):
    for block in list(store):
        try:
            store.remove(block)
        except Exception:
            pass
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
BASE = bpy.data.collections.new('00_SCENE')
bpy.context.scene.collection.children.link(BASE)

def mkcol(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c

C_BOTTLE = mkcol('01_CRYSTAL_BOTTLE')
C_CATH   = mkcol('02_GOTHIC_CATHEDRAL')
C_GEAR   = mkcol('03_BRASS_GEAR_BUTTRESSES')
C_GLASS  = mkcol('04_STAINED_GLASS')
C_MIST   = mkcol('05_VAPOR_AND_MIST')
C_LIGHT  = mkcol('06_LIGHTING')
C_VANITY = mkcol('07_VANITY_TABLE')
C_CAM    = mkcol('08_CAMERA_RIG')

def link(ob, col):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob

# ---------------------------------------------------------------------------
# material helpers
# ---------------------------------------------------------------------------
def lin(hexstr):
    h = hexstr.lstrip('#')
    s = [int(h[i:i+2], 16)/255.0 for i in (0, 2, 4)]
    return tuple(v/12.92 if v <= 0.04045 else ((v+0.055)/1.055)**2.4 for v in s)

def rgba(hexstr, a=1.0):
    return (*lin(hexstr), a)

def nodes_of(mat):
    mat.use_nodes = True
    return mat.node_tree, mat.node_tree.nodes, mat.node_tree.links

def mat_simple(name, color, metallic=0.0, rough=0.5, emission=None, estrength=0.0,
               transmission=0.0, ior=1.45, alpha=1.0, thinfilm=0.0, blend=False):
    m = bpy.data.materials.new(name)
    nt, ns, lk = nodes_of(m)
    p = ns.get('Principled BSDF')
    p.inputs['Base Color'].default_value = rgba(color)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    p.inputs['IOR'].default_value = ior
    p.inputs['Alpha'].default_value = alpha
    p.inputs['Transmission Weight'].default_value = transmission
    p.inputs['Coat Weight'].default_value = 0.25 if metallic < 0.5 else 0.0
    p.inputs['Coat Roughness'].default_value = 0.12
    if thinfilm:
        p.inputs['Thin Film Thickness'].default_value = thinfilm
        p.inputs['Thin Film IOR'].default_value = 1.36
    if emission:
        p.inputs['Emission Color'].default_value = rgba(emission)
        p.inputs['Emission Strength'].default_value = estrength
    m.surface_render_method = 'BLENDED' if (blend or alpha < 1.0 or transmission > 0.0) else 'DITHERED'
    m.use_transparency_overlap = True
    return m, p, nt, ns, lk

# Aged brass: mottled gold/brown with patina in the recesses
BRASS, bp, bnt, bns, blk = mat_simple('Aged Brass', '#b98b3e', metallic=0.92, rough=0.34)
bn = bns.new('ShaderNodeTexNoise'); bn.inputs['Scale'].default_value = 16.0
bn.inputs['Detail'].default_value = 4.0
br = bns.new('ShaderNodeValToRGB')
br.color_ramp.elements[0].position = 0.28
br.color_ramp.elements[0].color = rgba('#4e3517')
br.color_ramp.elements[1].position = 0.78
br.color_ramp.elements[1].color = rgba('#e0b768')
blk.new(bn.outputs['Fac'], br.inputs['Fac'])
blk.new(br.outputs['Color'], bp.inputs['Base Color'])
bruff = bns.new('ShaderNodeMapRange')
bruff.inputs['From Min'].default_value = 0.2
bruff.inputs['From Max'].default_value = 0.8
bruff.inputs['To Min'].default_value = 0.22
bruff.inputs['To Max'].default_value = 0.52
blk.new(bn.outputs['Fac'], bruff.inputs['Value'])
blk.new(bruff.outputs['Result'], bp.inputs['Roughness'])

GOLD, *_ = mat_simple('Gold Leaf', '#f2c65a', metallic=1.0, rough=0.21)
DARK_GOLD, *_ = mat_simple('Antique Gold Shadow', '#8d6a2c', metallic=0.95, rough=0.4)
STONE, *_ = mat_simple('Pale Limestone', '#cdbfa6', metallic=0.0, rough=0.72)
STONE_DARK, *_ = mat_simple('Shadowed Stone', '#7c7468', metallic=0.0, rough=0.8)
RUBBER, *_ = mat_simple('Atomizer Bulb - Oxblood Rubber', '#4a1424', metallic=0.05, rough=0.42)
RUBBER.inputs if False else None
# subtle sheen on rubber
rub_nodes = RUBBER.node_tree.nodes.get('Principled BSDF')
rub_nodes.inputs['Sheen Weight'].default_value = 0.45
rub_nodes.inputs['Sheen Roughness'].default_value = 0.4

# Faceted dispersion crystal
CRYSTAL, cp, cnt, cns, clk = mat_simple('Cut Crystal - dispersion', '#dff2ff', metallic=0.0,
        rough=0.035, transmission=0.45, ior=1.55, thinfilm=420, blend=True)
fr = cns.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.48
rainbow = cns.new('ShaderNodeValToRGB')
ramp = rainbow.color_ramp
ramp.elements.remove(ramp.elements[1])
for pos, col in [(0.0, '#7b4dff'), (0.2, '#3aa8ff'), (0.4, '#9ff7ef'),
                 (0.6, '#ffe6a1'), (0.8, '#ff9ad5'), (1.0, '#ffffff')]:
    e = ramp.elements[0] if pos == 0.0 else ramp.elements.new(pos)
    e.position = pos; e.color = rgba(col)
clk.new(fr.outputs['Fac'], rainbow.inputs['Fac'])
crystal_mix = cns.new('ShaderNodeMixRGB')
crystal_mix.blend_type = 'MIX'
crystal_mix.inputs[1].default_value = rgba('#eaf8ff')
clk.new(fr.outputs['Fac'], crystal_mix.inputs[0])
clk.new(rainbow.outputs['Color'], crystal_mix.inputs[2])
clk.new(crystal_mix.outputs['Color'], cp.inputs['Base Color'])
cp.inputs['Emission Color'].default_value = rgba('#a9d8ff')
cp.inputs['Emission Strength'].default_value = 0.02
# EEVEE's screen-space transmission is unreliable for nested glass: use a real
# transparent/specular mix so the cathedral stays visible through the bottle.
cr_transp = cns.new('ShaderNodeBsdfTransparent')
cr_mix = cns.new('ShaderNodeMixShader')
cr_mix.inputs[0].default_value = 0.76
clk.new(cr_transp.outputs['BSDF'], cr_mix.inputs[1])
clk.new(cp.outputs['BSDF'], cr_mix.inputs[2])
clk.new(cr_mix.outputs[0], cns.get('Material Output').inputs['Surface'])

DISP, dp, dnt, dns, dlk = mat_simple('Dispersion Rainbow Rim', '#ffffff', metallic=0.0,
        rough=0.02, alpha=0.14, transmission=0.2, emission='#b7e5ff', estrength=0.35, blend=True)
dfr = dns.new('ShaderNodeFresnel'); dfr.inputs['IOR'].default_value = 1.3
drain = dns.new('ShaderNodeValToRGB'); dr = drain.color_ramp
dr.elements.remove(dr.elements[1])
for pos, col in [(0.0,'#ff376b'),(0.18,'#ffae3d'),(0.38,'#c8ff6b'),(0.58,'#4fffe2'),(0.78,'#7c8bff'),(1.0,'#ff8be5')]:
    e = dr.elements[0] if pos == 0.0 else dr.elements.new(pos)
    e.position = pos; e.color = rgba(col)
dlk.new(dfr.outputs['Fac'], drain.inputs['Fac'])
dlk.new(drain.outputs['Color'], dp.inputs['Emission Color'])
dalpha = dns.new('ShaderNodeMapRange')
dalpha.inputs['From Min'].default_value = 0.28
dalpha.inputs['From Max'].default_value = 0.95
dalpha.inputs['To Min'].default_value = 0.0
dalpha.inputs['To Max'].default_value = 0.62
dlk.new(dfr.outputs['Fac'], dalpha.inputs['Value'])
dlk.new(dalpha.outputs['Result'], dp.inputs['Alpha'])

FROST, *_ = mat_simple('Frosted Glass', '#dce8f5', rough=0.38, transmission=0.72,
                       ior=1.42, alpha=0.55, blend=True)
WATER, wp, wnt, wns, wlk = mat_simple('Condensation Water', '#eaf6ff', rough=0.02,
        transmission=1.0, ior=1.333, alpha=0.72, thinfilm=340, blend=True)
wp.inputs['Coat Weight'].default_value = 0.6
wt = wns.new('ShaderNodeBsdfTransparent')
wmix = wns.new('ShaderNodeMixShader')
wmix.inputs[0].default_value = 0.55
wlk.new(wt.outputs['BSDF'], wmix.inputs[1])
wlk.new(wp.outputs['BSDF'], wmix.inputs[2])
wlk.new(wmix.outputs[0], wns.get('Material Output').inputs['Surface'])

# Mirrored marble: veined, polished, slightly reflective
MARBLE, mp, mnt, mns, mlk = mat_simple('Mirrored Marble Floor', '#d9d5e4',
        metallic=0.62, rough=0.09)
mn = mns.new('ShaderNodeTexNoise'); mn.inputs['Scale'].default_value = 5.5
mn.inputs['Detail'].default_value = 5.0
mn.inputs['Roughness'].default_value = 0.72
mr = mns.new('ShaderNodeValToRGB')
mr.color_ramp.elements[0].position = 0.32
mr.color_ramp.elements[0].color = rgba('#2b2540')
mr.color_ramp.elements[1].position = 0.72
mr.color_ramp.elements[1].color = rgba('#f3eefc')
mlk.new(mn.outputs['Fac'], mr.inputs['Fac'])
mlk.new(mr.outputs['Color'], mp.inputs['Base Color'])
VEIN, *_ = mat_simple('Gold Vein Inlay', '#e7c877', metallic=1.0, rough=0.18)

WALNUT, wd, wdt, wds, wdl = mat_simple('Dark Walnut Vanity', '#3b2119', metallic=0.05, rough=0.34)
wn = wds.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 3.2
wn.inputs['Detail'].default_value = 3.0
wr = wds.new('ShaderNodeValToRGB')
wr.color_ramp.elements[0].color = rgba('#23120f')
wr.color_ramp.elements[1].color = rgba('#6b4129')
wdl.new(wn.outputs['Fac'], wr.inputs['Fac'])
wdl.new(wr.outputs['Color'], wd.inputs['Base Color'])

MIRROR, mirp, *_ = mat_simple('Cool Lavender Mirror', '#b9a8e8', metallic=1.0, rough=0.10)
MIRROR.inputs if False else None
MIRROR.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value = rgba('#6f63b5')
MIRROR.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value = 0.06
BACKDROP, *_ = mat_simple('Velvet Backdrop', '#151025', metallic=0.0, rough=0.95)

STAIN_COLORS = {
    'ruby': '#ff2f55', 'amber': '#ffb238', 'emerald': '#31e08a',
    'sapphire': '#3d78ff', 'violet': '#a75cff', 'cyan': '#39e7e0',
    'rose': '#ff7fb8', 'gold': '#ffd97a',
}
STAIN = {}
for k, v in STAIN_COLORS.items():
    STAIN[k], *_ = mat_simple('Stained Glass - ' + k, v, rough=0.16, transmission=0.28,
                              emission=v, estrength=6.0, ior=1.48, blend=True)

FLAME, *_ = mat_simple('Candle Flame', '#ffd27a', rough=1.0,
                       emission='#ffb347', estrength=8.0, blend=True, alpha=0.9)
WICK, *_ = mat_simple('Wick', '#1a1110', rough=1.0)

# ---------------------------------------------------------------------------
# geometry helpers
# ---------------------------------------------------------------------------
def mesh_obj(name, verts, faces, mat=None, col=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    (col or C_CATH).objects.link(ob)
    if mat:
        ob.data.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return ob

def cyl(name, r, depth, loc, mat, v=16, col=None, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=depth, location=loc)
    ob = link(bpy.context.object, col or C_CATH)
    ob.name = name
    if rot: ob.rotation_euler = rot
    if mat: ob.data.materials.append(mat)
    return ob

def box(name, dims, loc, mat, col=None, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = link(bpy.context.object, col or C_CATH)
    ob.name = name
    ob.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if rot: ob.rotation_euler = rot
    if mat: ob.data.materials.append(mat)
    return ob

def sph(name, r, loc, mat, col=None, seg=16, rings=10, smooth=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=loc)
    ob = link(bpy.context.object, col or C_CATH)
    ob.name = name
    if mat: ob.data.materials.append(mat)
    if smooth:
        for p in ob.data.polygons: p.use_smooth = True
    return ob

def cone(name, r1, r2, depth, loc, mat, v=12, col=None, rot=None):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=depth, location=loc)
    ob = link(bpy.context.object, col or C_CATH)
    ob.name = name
    if rot: ob.rotation_euler = rot
    if mat: ob.data.materials.append(mat)
    return ob

def torus(name, major, minor, loc, mat, col=None, rot=None, vmajor=32, vminor=8):
    bpy.ops.mesh.primitive_torus_add(major_segments=vmajor, minor_segments=vminor,
        location=loc, major_radius=major, minor_radius=minor)
    ob = link(bpy.context.object, col or C_CATH)
    ob.name = name
    if rot: ob.rotation_euler = rot
    if mat: ob.data.materials.append(mat)
    return ob

def beam(name, a, b, r, mat, col=None, v=8):
    a, b = Vector(a), Vector(b)
    d = b - a
    ob = cyl(name, r, d.length, (a+b)/2, mat, v=v, col=col)
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return ob

def empty(name, loc=(0,0,0), col=None):
    ob = bpy.data.objects.new(name, None)
    (col or C_CATH).objects.link(ob)
    ob.location = loc
    ob.empty_display_size = 0.08
    return ob

def key(ob, frames, path='location', interp='BEZIER'):
    """frames: list of (frame, value)."""
    for f, val in frames:
        setattr(ob, path, val)
        ob.keyframe_insert(data_path=path, frame=f)

def all_fcurves(obj):
    ad = getattr(obj, 'animation_data', None)
    if not ad or not ad.action:
        return []
    a = ad.action
    if hasattr(a, 'layers') and len(a.layers):
        out = []
        for layer in a.layers:
            for strip in layer.strips:
                for bag in getattr(strip, 'channelbags', []):
                    out.extend(bag.fcurves)
        return out
    return list(getattr(a, 'fcurves', []))

def set_interp(obj, interp='BEZIER', before=None, after=None, mode='all'):
    for fc in all_fcurves(obj):
        for kp in fc.keyframe_points:
            if mode == 'constant_below' and kp.co.x < (before or 0):
                kp.interpolation = 'CONSTANT'
            elif mode == 'constant_above' and kp.co.x > (after or 0):
                kp.interpolation = 'CONSTANT'
            else:
                kp.interpolation = interp

# ===========================================================================
# 1. CUT-CRYSTAL PERFUME BOTTLE
# ===========================================================================
def lathe(name, profile, segments, mat, col, phase=0.0, smooth=False):
    verts = []
    for r, z in profile:
        for i in range(segments):
            a = phase + 2*math.pi*i/segments
            verts.append((r*math.cos(a), r*math.sin(a), z))
    faces = []
    for j in range(len(profile)-1):
        for i in range(segments):
            a = j*segments + i
            b = j*segments + (i+1) % segments
            faces.append((a, b, b+segments, a+segments))
    ob = mesh_obj(name, verts, faces, mat, col, smooth=smooth)
    return ob

profile = [
    (0.00, 0.085), (0.88, 0.085), (1.075, 0.12), (1.14, 0.22),
    (1.14, 1.86), (1.115, 2.04), (0.99, 2.26), (0.74, 2.47),
    (0.40, 2.61), (0.315, 2.68), (0.315, 2.98), (0.355, 3.02),
    (0.355, 3.075), (0.00, 3.075),
]
bottle = lathe('Cut crystal bottle body', profile, 16, CRYSTAL, C_BOTTLE, phase=math.pi/16)
bottle['description'] = 'Faceted cut-crystal vessel with thin-film dispersion shader'

# rainbow edge shell
disp_shell = lathe('Dispersion spectral edge shell',
    [(r*1.006, z if 0.08 < z < 3.05 else z) for r, z in profile], 16, DISP, C_BOTTLE,
    phase=math.pi/16)

# structural cut facets around the shoulder: individual prism diamonds
for i in range(16):
    a = math.pi/16 + 2*math.pi*i/16
    r = 1.0
    f = mesh_obj('Shoulder diamond facet %02d' % i,
        [(r*math.cos(a-0.09), r*math.sin(a-0.09), 2.08),
         (r*math.cos(a+0.09), r*math.sin(a+0.09), 2.08),
         (0.70*math.cos(a+0.07), 0.70*math.sin(a+0.07), 2.42),
         (0.70*math.cos(a-0.07), 0.70*math.sin(a-0.07), 2.42),
         (r*math.cos(a), r*math.sin(a), 2.25)],
        [(0,1,4),(1,2,4),(2,3,4),(3,0,4)], CRYSTAL, C_BOTTLE)

# heavy faceted base and gold bands
base = cyl('Faceted crystal base plinth', 1.13, 0.10, (0,0,0.09), CRYSTAL, 16, C_BOTTLE)
torus('Gold base fillet', 1.14, 0.019, (0,0,0.155), GOLD, C_BOTTLE)
torus('Gold shoulder fillet', 0.40, 0.016, (0,0,2.64), GOLD, C_BOTTLE)
torus('Neck gold collar', 0.367, 0.045, (0,0,3.045), GOLD, C_BOTTLE)
torus('Frosted glass neck ring', 0.34, 0.028, (0,0,2.80), FROST, C_BOTTLE)

# Atomizer assembly (bulb squeezed by animation)
stem = cyl('Atomizer pump stem', 0.075, 0.28, (0,0,3.16), GOLD, 12, C_BOTTLE)
ferrule = cyl('Atomizer crimp ferrule', 0.155, 0.10, (0,0,3.21), DARK_GOLD, 16, C_BOTTLE)
bulb = sph('Squeezing atomizer bulb', 0.205, (0,0,3.47), RUBBER, C_BOTTLE, seg=24, rings=16)
bulb.scale = (1, 1, 1)
torus('Bulb gold cap ring', 0.105, 0.018, (0,0,3.655), GOLD, C_BOTTLE)
nozzle = cyl('Atomizer nozzle', 0.045, 0.09, (0,0,3.10), DARK_GOLD, 10, C_BOTTLE)

# Condensation beads on the cold outer crystal
bead = sph('HERO condensation bead', 0.062, (0.0, -1.145, 1.34), WATER, C_BOTTLE, seg=20, rings=14)
CATCH, *_ = mat_simple('Bead catchlight', '#ffffff', rough=0.0,
                       emission='#ffffff', estrength=6.0, blend=True)
sph('Bead specular catchlight', 0.011, (0.018, -1.193, 1.372), CATCH, C_BOTTLE, seg=10, rings=7)
for b in [(-0.11,-1.135,1.27),(0.10,-1.132,1.42),(-0.07,-1.14,1.50)]:
    sph('Hero bead companion', 0.024, b, WATER, C_BOTTLE, seg=12, rings=8)
for i in range(22):
    ang = random.uniform(-math.pi*0.75, math.pi*0.75)
    z = random.uniform(0.35, 2.05)
    rr = 1.146
    sph('Condensation bead %02d' % i, random.uniform(0.012, 0.032),
        (rr*math.sin(ang), -rr*math.cos(ang), z), WATER, C_BOTTLE, seg=10, rings=7)

# ===========================================================================
# 2. MIRRORED MARBLE FLOOR AND CATHEDRAL SHELL
# ===========================================================================
floor = cyl('Mirrored marble cathedral floor', 1.035, 0.05, (0,0,0.205), MARBLE, 16, C_CATH)
torus('Floor gold perimeter', 1.03, 0.014, (0,0,0.235), GOLD, C_CATH)
torus('Floor nave inlay', 0.62, 0.009, (0,0,0.235), VEIN, C_CATH)
box('Gold nave axis inlay', (0.014, 1.75, 0.004), (0,0,0.236), VEIN, C_CATH)
box('Gold transept inlay', (1.55, 0.014, 0.004), (0,0,0.236), VEIN, C_CATH)
for i in range(12):
    a = 2*math.pi*i/12
    beam('Marble radial inlay %02d' % i, (0,0,0.237),
         (0.98*math.cos(a), 0.98*math.sin(a), 0.237), 0.005, VEIN, C_CATH, v=6)

# arcade columns, pointed arches, vault ribs
y_positions = [-0.80, -0.44, -0.08, 0.28, 0.64]
for side in (-1, 1):
    for j, y in enumerate(y_positions):
        x = side*0.52
        cyl('Pier %s%d' % ('L' if side<0 else 'R', j), 0.055, 0.94, (x,y,0.70), STONE, 10, C_CATH)
        cyl('Pier base %s%d' % ('L' if side<0 else 'R', j), 0.078, 0.055, (x,y,0.245), STONE_DARK, 10, C_CATH)
        cyl('Pier capital %s%d' % ('L' if side<0 else 'R', j), 0.086, 0.075, (x,y,1.19), GOLD, 10, C_CATH)
    # pointed arcade arches between consecutive piers
    for j in range(len(y_positions)-1):
        y0, y1 = y_positions[j], y_positions[j+1]
        for k in range(7):
            t0, t1 = k/7, (k+1)/7
            p0 = (side*0.52, y0+(y1-y0)*t0, 1.23+0.27*math.sin(math.pi*t0))
            p1 = (side*0.52, y0+(y1-y0)*t1, 1.23+0.27*math.sin(math.pi*t1))
            beam('Pointed arcade rib %s%d_%d' % (side,j,k), p0, p1, 0.018, STONE, C_CATH, v=6)
    # transverse vault ribs across the nave
    for j, y in enumerate(y_positions):
        for k in range(10):
            t0, t1 = -1+2*k/10, -1+2*(k+1)/10
            z0 = 1.27 + 0.40*math.sqrt(max(0, 1-t0*t0))
            z1 = 1.27 + 0.40*math.sqrt(max(0, 1-t1*t1))
            beam('Vault rib %s%d_%d' % (side,j,k), (side*0.52*t0,y,z0),
                 (side*0.52*t1,y,z1), 0.013, GOLD, C_CATH, v=6)
# ridge
beam('Nave golden ridge', (0,-0.9,1.67), (0,0.88,1.67), 0.017, GOLD, C_CATH)

# side aisle walls with lancet stained glass
for side in (-1, 1):
    for j, y in enumerate([-0.66, -0.22, 0.22, 0.66]):
        wx = side*0.80
        box('Aisle wall panel %s%d' % (side,j), (0.035, 0.34, 0.95), (wx,y,0.72), STONE_DARK, C_CATH)
        pane = box('Lancet stained glass %s%d' % (side,j), (0.012, 0.12, 0.48),
                   (wx-side*0.025, y, 0.83), STAIN[['ruby','sapphire','emerald','amber'][j]], C_CATH)
        box('Lancet gold trefoil %s%d' % (side,j), (0.02, 0.16, 0.035),
            (wx-side*0.03, y, 1.10), GOLD, C_CATH)

# ===========================================================================
# 3. ROSE WINDOWS
# ===========================================================================
def rose_window(name, center, radius, count=12):
    root = empty(name + ' ROOT', center, C_GLASS)
    root.rotation_euler = (math.pi/2, 0, 0)  # local +Z points toward -Y

    def part(ob):
        ob.parent = root
        ob.location = (0, 0, 0)
        return ob

    hm, *_ = mat_simple(name+' soft glow halo', '#ffffff', rough=1.0,
        emission='#ffd9f2', estrength=1.4, alpha=0.16, blend=True)
    part(torus(name+' rose halo', radius*1.13, 0.052, (0,0,-0.035), hm, C_GLASS, vmajor=48))
    part(torus(name+' outer gold rim', radius, 0.021, (0,0,0), GOLD, C_GLASS, vmajor=48))
    part(torus(name+' inner tracery ring', radius*0.64, 0.012, (0,0,0.004), GOLD, C_GLASS, vmajor=40))
    part(torus(name+' oculus ring', radius*0.27, 0.012, (0,0,0.006), GOLD, C_GLASS, vmajor=28))
    part(sph(name+' central gold boss', 0.032, (0,0,0.012), GOLD, C_GLASS, seg=12, rings=8))
    keys = ['ruby','amber','emerald','sapphire','violet','cyan','rose','gold']
    for i in range(count):
        a0 = 2*math.pi*i/count + 0.015
        a1 = 2*math.pi*(i+1)/count - 0.015
        # outer pane
        verts = []
        for r, a in [(radius*0.68,a0),(radius*0.95,a0),(radius*0.95,a1),(radius*0.68,a1)]:
            verts.append((r*math.cos(a), r*math.sin(a), 0.0))
        part(mesh_obj(name+' outer pane %02d'%i, verts, [(0,1,2,3)],
                      STAIN[keys[i % len(keys)]], C_GLASS))
        # inner pane
        verts = []
        for r, a in [(radius*0.29,a0),(radius*0.60,a0),(radius*0.60,a1),(radius*0.29,a1)]:
            verts.append((r*math.cos(a), r*math.sin(a), 0.003))
        part(mesh_obj(name+' inner pane %02d'%i, verts, [(0,1,2,3)],
                      STAIN[keys[(i+3) % len(keys)]], C_GLASS))
        # radial mullion
        a = 2*math.pi*i/count
        bar = box(name+' mullion %02d'%i, (radius, 0.013, 0.022),
                  (radius*0.5*math.cos(a), radius*0.5*math.sin(a), 0.016), GOLD, C_GLASS)
        bar.rotation_euler.z = a
        part(bar)
        # tiny tracery circles at the outer ring
        if i % 2 == 0:
            cx, cy = radius*0.80*math.cos(a), radius*0.80*math.sin(a)
            part(torus(name+' tracery circle %02d'%i, 0.033, 0.005,
                       (cx,cy,0.02), GOLD, C_GLASS, vmajor=12, vminor=6))
    return root

faux = rose_window('Western facade rose window', (0, -0.88, 1.50), 0.265, count=12)
apse_rose = rose_window('Apse rose window', (0, 0.865, 1.53), 0.305, count=12)

# facade wall, twin towers, spires and portal
for s in (-1, 1):
    box('West facade side wall %s'%s, (0.18, 0.05, 1.45), (s*0.44,-0.905,0.93), STONE, C_CATH)
box('West facade rose lintel', (0.72, 0.05, 0.26), (0,-0.905,1.57), STONE, C_CATH)
for side in (-1, 1):
    cyl('Facade tower %s'%side, 0.14, 1.10, (side*0.43,-0.91,1.10), STONE, 8, C_CATH)
    cone('Tower spire %s'%side, 0.16, 0.0, 0.42, (side*0.43,-0.91,1.86), DARK_GOLD, 8, C_CATH)
    sph('Tower finial %s'%side, 0.025, (side*0.43,-0.91,2.09), GOLD, C_CATH, seg=10, rings=6)
box('Golden portal frame', (0.30, 0.05, 0.50), (0,-0.94,0.52), GOLD, C_CATH)
box('Portal shadow', (0.22, 0.06, 0.44), (0,-0.965,0.50), STONE_DARK, C_CATH)
for s in (-1, 1):
    box('Apse side wall %s'%s, (0.18, 0.05, 1.45), (s*0.44,0.89,0.93), STONE, C_CATH)
box('Apse rose lintel', (0.72, 0.05, 0.26), (0,0.89,1.57), STONE, C_CATH)

# ===========================================================================
# 4. FLYING BUTTRESSES MADE OF BRASS GEARS
# ===========================================================================
def gear(name, radius, teeth, thickness, mat, col, parent=None, loc=(0,0,0)):
    pts = []
    for t in range(teeth):
        base = 2*math.pi*t/teeth
        for frac, rr in [(0.00,0.83),(0.18,1.0),(0.52,1.0),(0.70,0.83)]:
            a = base + frac*2*math.pi/teeth
            pts.append((rr*radius*math.cos(a), rr*radius*math.sin(a)))
    n = len(pts)
    verts = [(x,y,-thickness/2) for x,y in pts] + [(x,y,thickness/2) for x,y in pts]
    faces = [tuple(range(n-1,-1,-1)), tuple(range(n,2*n))]
    for i in range(n):
        j = (i+1)%n
        faces.append((i,j,j+n,i+n))
    ob = mesh_obj(name, verts, faces, mat, col)
    if parent:
        ob.parent = parent
    ob.location = loc
    hub = cyl(name+' hub', radius*0.22, thickness*1.6, (0,0,0), DARK_GOLD, 12, col)
    hub.parent = ob
    riv = cyl(name+' axle', radius*0.08, thickness*2.4, (0,0,0), GOLD, 8, col)
    riv.parent = ob
    for k in range(6):
        a = 2*math.pi*k/6
        spoke = box(name+' spoke %d'%k, (radius*0.62, radius*0.075, thickness*1.1),
                    (radius*0.32*math.cos(a), radius*0.32*math.sin(a), 0), mat, col)
        spoke.rotation_euler.z = a
        spoke.parent = ob
    return ob

gear_parts = []
for side in (-1, 1):
    sx = side*1.0
    for j, y in enumerate([-0.60, 0.0, 0.60]):
        # fly buttress arm from upper wall to outer pier
        beam('Flying buttress arm %s%d' % (side,j),
             (side*0.56,y,1.38), (side*0.83,y,0.98), 0.030, BRASS, C_GEAR, v=8)
        beam('Flying buttress lower strut %s%d' % (side,j),
             (side*0.56,y,1.12), (side*0.81,y,0.87), 0.019, GOLD, C_GEAR, v=8)
        cyl('Outer buttress pier %s%d' % (side,j), 0.055, 0.72,
            (side*0.86,y,0.60), STONE_DARK, 8, C_GEAR)
        cone('Pier gilded tip %s%d' % (side,j), 0.065, 0.0, 0.16,
             (side*0.86,y,1.03), GOLD, 8, C_GEAR)
        # gear train facing outward along X
        parent = empty('Gear tilt %s%d' % (side,j), (side*0.80, y, 1.16), C_GEAR)
        parent.rotation_euler = (0, side*math.pi/2, 0)
        g1 = gear('Buttress great gear %s%d'%(side,j), 0.125, 16, 0.028, BRASS, C_GEAR, parent)
        g2 = gear('Buttress pinion %s%d'%(side,j), 0.072, 11, 0.025, GOLD, C_GEAR, parent,
                  loc=(0, 0.195, 0))
        g3 = gear('Buttress escape gear %s%d'%(side,j), 0.055, 9, 0.022, BRASS, C_GEAR, parent,
                  loc=(0.01, -0.175, 0.01))
        for g, sgn in [(g1, 1), (g2, -1), (g3, -1)]:
            base_angle = 0.0
            steps = [(1,0),(74,0),(82,0.14*sgn),(90,0.14*sgn),(98,0.35*sgn),
                     (106,0.35*sgn),(114,0.66*sgn),(122,0.66*sgn)]
            for f in range(130, 486, 14):
                steps.append((f, 0.66*sgn + (f-122)*0.026*sgn))
            # stepped ticking, then linear acceleration handled by constant interpolation
            for f, val in steps:
                g.rotation_euler = (0, 0, val)
                g.keyframe_insert(data_path='rotation_euler', frame=f, index=2)
            set_interp(g, 'CONSTANT')
            gear_parts.append(g)

# interior clockwork at the apse
clock = empty('Apse clockwork root', (0, 0.79, 0.78), C_GEAR)
clock.rotation_euler = (math.pi/2, 0, 0)
cg1 = gear('Apse great wheel', 0.19, 22, 0.03, BRASS, C_GEAR, clock)
cg2 = gear('Apse pinion', 0.10, 13, 0.026, GOLD, C_GEAR, clock, loc=(0.285,0,0))
cg3 = gear('Apse upper wheel', 0.075, 11, 0.024, BRASS, C_GEAR, clock, loc=(-0.25,0.06,0))
for g, sgn, speed in [(cg1,1,0.035),(cg2,-1,0.075),(cg3,-1,0.10)]:
    for f in range(1, 486, 10):
        g.rotation_euler = (0,0,sgn*speed*max(0,f-70))
        g.keyframe_insert(data_path='rotation_euler', frame=f, index=2)
    set_interp(g, 'LINEAR')

# ===========================================================================
# 5. WARM CANDLES, COLORED LIGHT SWEEP, COOL MIRROR LIGHT
# ===========================================================================
def point_light(name, loc, color, energy, radius=0.1, col=C_LIGHT):
    data = bpy.data.lights.new(name, 'POINT')
    data.color = lin(color)
    data.energy = energy
    data.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, data)
    col.objects.link(ob)
    ob.location = loc
    return ob

def spot_light(name, loc, color, energy, size, target, col=C_LIGHT):
    data = bpy.data.lights.new(name, 'SPOT')
    data.color = lin(color)
    data.energy = energy
    data.spot_size = size
    data.spot_blend = 0.55
    data.shadow_soft_size = 0.08
    ob = bpy.data.objects.new(name, data)
    col.objects.link(ob)
    ob.location = loc
    con = ob.constraints.new('TRACK_TO')
    con.target = target
    con.track_axis = 'TRACK_NEGATIVE_Z'
    con.up_axis = 'UP_Y'
    return ob

# candle flames along the nave
for side in (-1, 1):
    for j, y in enumerate([-0.62, -0.18, 0.28, 0.70]):
        x = side*0.69
        cyl('Candle stub %s%d'%(side,j), 0.018, 0.11, (x,y,0.34), STONE, 8, C_LIGHT)
        fl = cone('Candle flame %s%d'%(side,j), 0.017, 0.0, 0.07, (x,y,0.43), FLAME, 8, C_LIGHT)
        fl.scale = (1,1,1)
        for f in range(1, 486, 19):
            s = 1 + 0.13*math.sin(f*0.7+j)
            fl.scale = (s, s, 1+0.18*math.cos(f*0.9+j))
            fl.keyframe_insert(data_path='scale', frame=f)
        point_light('Candle glow %s%d'%(side,j), (x,y,0.46), '#ffab48', 3.2, 0.09)

# rose-window colored beams sweeping across the mirrored floor
sweep = empty('Colored light sweep pivot', (0, 0.55, 1.50), C_LIGHT)
PATCH_MATS = []
for i, keyc in enumerate(['ruby','amber','emerald','sapphire','violet','cyan']):
    a = 2*math.pi*i/6
    sx, sy = 0.22*math.cos(a), 0.22*math.sin(a)
    tgt = empty('Rose beam target %d'%i, (sx, -0.35, 0.24), C_LIGHT)
    spot = spot_light('Rose ray %d'%i, (sx, 0.72, 1.50), STAIN_COLORS[keyc], 16.0, 0.24, tgt)
    for f in range(1, 486, 12):
        t = f/24.0
        tgt.location = (0.62*math.sin(t*0.62+i*1.05),
                        -0.40+0.55*math.cos(t*0.45+i*0.7), 0.245)
        tgt.keyframe_insert(data_path='location', frame=f)
    # additive stained-glass patch visible on the marble
    pm, *_ = mat_simple('Light patch %d'%i, STAIN_COLORS[keyc], rough=1.0,
        emission=STAIN_COLORS[keyc], estrength=1.3, alpha=0.30, blend=True)
    PATCH_MATS.append(pm)
    patch = mesh_obj('Colored light patch %d'%i,
        [(-0.10,-0.035,0),(0.10,-0.035,0),(0.10,0.035,0),(-0.10,0.035,0)],
        [(0,1,2,3)], pm, C_LIGHT)
    patch.parent = tgt
    patch.location = (0,0,0)
    for f in range(1, 486, 12):
        patch.rotation_euler.z = f*0.011+i
        patch.keyframe_insert(data_path='rotation_euler', frame=f)

# interior warm key + cool lavender rim from mirror
point_light('Warm nave key', (0, 0.0, 1.34), '#ffc27a', 11.0, 0.35)
area_data = bpy.data.lights.new('Cool lavender mirror bounce', 'AREA')
area_data.color = lin('#9a86ff'); area_data.energy = 45.0
area_data.shape = 'RECTANGLE'; area_data.size = 3.0; area_data.size_y = 2.0
area_ob = bpy.data.objects.new('Cool lavender mirror bounce', area_data)
C_LIGHT.objects.link(area_ob); area_ob.location = (0.3, 1.55, 2.1)
area_ob.rotation_euler = (math.radians(68), 0, math.radians(-12))
spot_light('Crystal back rim cyan', (2.1, 1.3, 2.6), '#7fe7ff', 55.0, 0.9,
           empty('Rim target crystal', (0,0,1.5), C_LIGHT))
spot_light('Crystal front lavender rim', (-2.0, -1.8, 2.3), '#b696ff', 40.0, 0.9,
           empty('Rim target crystal 2', (0,0,1.6), C_LIGHT))

# ===========================================================================
# 6. DRIFTING VAPOR AND THE ATOMIZER PUFF
# ===========================================================================
vol_mat = bpy.data.materials.new('Bottle vapor volume')
vol_mat.use_nodes = True
vnt = vol_mat.node_tree
vnt.nodes.clear()
vout = vnt.nodes.new('ShaderNodeOutputMaterial')
vvol = vnt.nodes.new('ShaderNodeVolumePrincipled')
vvol.inputs['Color'].default_value = rgba('#c9b6ef')
vvol.inputs['Density'].default_value = 0.0
vvol.inputs['Anisotropy'].default_value = 0.25
vnt.links.new(vvol.outputs['Volume'], vout.inputs['Volume'])
volume_cube = box('Bottle vapor volume', (2.05, 2.05, 2.30), (0,0,1.25), None, C_MIST)
volume_cube.data.materials.append(vol_mat)
density_steps = [(1,0.0),(43,0.0),(52,0.010),(68,0.042),(90,0.034),
                 (150,0.024),(260,0.017),(380,0.011),(480,0.008)]
for f, val in density_steps:
    vvol.inputs['Density'].default_value = val
    vvol.inputs['Density'].keyframe_insert(data_path='default_value', frame=f)

# translucent drifting wisps
WISP_MATS = []
for i, c in enumerate(['#dcd0ff','#a9d9ff','#ffd9e8']):
    wm, wp2, _, wns2, wlk2 = mat_simple('Mist wisp %d'%i, c, rough=1.0,
        emission=c, estrength=0.65, alpha=0.035, blend=True)
    wt = wns2.new('ShaderNodeBsdfTransparent')
    wx = wns2.new('ShaderNodeMixShader')
    wx.inputs[0].default_value = 0.82
    wlk2.new(wt.outputs['BSDF'], wx.inputs[1])
    wlk2.new(wp2.outputs['BSDF'], wx.inputs[2])
    wlk2.new(wx.outputs[0], wns2.get('Material Output').inputs['Surface'])
    WISP_MATS.append(wm)

for i in range(14):
    mat = WISP_MATS[i % 3]
    ob = sph('Drifting vapor wisp %02d'%i, 1.0, (0,0,0), mat, C_MIST, seg=10, rings=7)
    ob.visible_shadow = False
    r = random.uniform(0.11, 0.25)
    ob.scale = (r, r*random.uniform(0.9,1.5), r*random.uniform(0.20,0.40))
    base = Vector((random.uniform(-0.55,0.55), random.uniform(-0.6,0.6),
                   random.uniform(0.45,1.9)))
    # drift before the puff (nearly invisible), then bloom after atomizer squeeze
    for f in range(1, 486, 24):
        t = f/24.0
        ob.location = (base.x + 0.12*math.sin(t*0.35+i),
                       base.y + 0.10*math.cos(t*0.28+i*1.7),
                       base.z + 0.22*math.sin(t*0.22+i*0.8) + 0.10*math.cos(t*0.5+i))
        ob.keyframe_insert(data_path='location', frame=f)
    s0 = 0.04 if i % 5 else 0.0
    for f, mul in [(1,s0),(44,s0),(60,0.55),(82,1.0),(180,0.85),(360,0.55),(480,0.40)]:
        ob.scale = (r*mul, r*mul*1.2, r*mul*0.5)
        ob.keyframe_insert(data_path='scale', frame=f)

# atomizer burst: droplets from nozzle fanning out and falling into the bottle
for i in range(16):
    a = 2*math.pi*i/16
    mat = WISP_MATS[i % 3]
    p = sph('Atomizer puff droplet %02d'%i, 1.0, (0,0,3.12), mat, C_MIST, seg=8, rings=6)
    p.visible_shadow = False
    rr = random.uniform(0.03, 0.07)
    p.scale = (0,0,0)
    for f, loc, s in [
        (1, (0,0,3.12), 0.0), (48, (0,0,3.12), 0.0),
        (56, (0.05*math.cos(a),0.05*math.sin(a),3.20), rr*0.8),
        (66, (0.24*math.cos(a),0.24*math.sin(a),3.02), rr*1.4),
        (82, (0.42*math.cos(a),0.42*math.sin(a),2.62), rr*1.1),
        (105, (0.40*math.cos(a),0.40*math.sin(a),2.10), rr*0.7),
        (140, (0.32*math.cos(a),0.32*math.sin(a),1.60), 0.0)]:
        p.location = loc
        p.scale = (s,s,s)
        p.keyframe_insert(data_path='location', frame=f)
        p.keyframe_insert(data_path='scale', frame=f)

# ===========================================================================
# 7. VANITY TABLE, MIRROR, SET DRESSING
# ===========================================================================
box('Vanity tabletop', (5.0, 3.0, 0.14), (0,0,-0.09), WALNUT, C_VANITY)
box('Vanity felt inlay', (3.4, 2.0, 0.015), (0,0,0.002), STONE_DARK, C_VANITY)
for x in (-2.2, 2.2):
    for y in (-1.2, 1.2):
        cyl('Vanity leg %s%s'%(x,y), 0.10, 1.5, (x,y,-0.88), WALNUT, 8, C_VANITY)
        cyl('Vanity leg gold foot %s%s'%(x,y), 0.12, 0.07, (x,y,-1.56), GOLD, 8, C_VANITY)
box('Vanity front gold trim', (4.9, 0.045, 0.035), (0,-1.49,-0.02), GOLD, C_VANITY)

mirror = box('Vanity mirror glass', (3.5, 0.06, 3.0), (0,1.42,1.65), MIRROR, C_VANITY)
box('Vanity mirror outer frame', (3.75, 0.10, 3.25), (0,1.50,1.65), GOLD, C_VANITY)
box('Vanity mirror inner shadow', (3.55, 0.12, 3.05), (0,1.46,1.65), DARK_GOLD, C_VANITY)
for s in (-1,1):
    sph('Mirror frame rosette %s'%s, 0.105, (s*1.79,1.44,1.65), GOLD, C_VANITY, seg=12, rings=8)
box('Backdrop wall', (12, 0.12, 7), (0,2.6,1.6), BACKDROP, C_VANITY)

# set dressing: little perfume flacons, pearls, burning candles
for i, (x,y,c) in enumerate([(-1.55,-0.5,'#a06bd8'),(-1.25,-0.72,'#e0aa5b'),
                              (1.45,-0.35,'#75c8e8')]):
    m, *_ = mat_simple('Flacon glass %d'%i, c, rough=0.06, transmission=0.8,
                       alpha=0.7, emission=c, estrength=0.35, blend=True)
    box('Flacon body %d'%i, (0.22,0.18,0.34), (x,y,0.18), m, C_VANITY)
    cyl('Flacon stopper %d'%i, 0.06, 0.12, (x,y,0.40), GOLD, 10, C_VANITY)
for i in range(18):
    px = random.uniform(-1.8,1.8); py = random.uniform(-1.1,0.9)
    if abs(px) < 0.7 and abs(py) < 0.6: continue
    sph('Scattered pearl %02d'%i, random.uniform(0.025,0.045),
        (px,py,0.045), STONE, C_VANITY, seg=10, rings=7)
for i, x in enumerate([-2.0, 2.05]):
    cyl('Vanity candle %d'%i, 0.07, 0.32, (x,-0.75,0.17), STONE, 12, C_VANITY)
    cone('Vanity candle flame %d'%i, 0.025, 0, 0.09, (x,-0.75,0.38), FLAME, 10, C_VANITY)
    point_light('Vanity candle glow %d'%i, (x,-0.75,0.42), '#ffb765', 9.0, 0.12)

# ===========================================================================
# 8. CAMERA: macro bead -> mist -> nave -> rose window -> neck -> vanity reveal
# ===========================================================================
cam_data = bpy.data.cameras.new('Cinematic Camera')
cam = bpy.data.objects.new('MAIN CAMERA', cam_data)
C_CAM.objects.link(cam)
cam_data.clip_start = 0.008
cam_data.clip_end = 100
cam_data.dof.use_dof = True
cam_data.dof.aperture_blades = 7
cam_data.dof.aperture_fstop = 2.0
cam_data.lens = 85

target = empty('Camera aim target', (0,-1.145,1.34), C_CAM)
con = cam.constraints.new('TRACK_TO')
con.target = target
con.track_axis = 'TRACK_NEGATIVE_Z'
con.up_axis = 'UP_Y'

shots = [
    # frame, camera position, aim point, lens, focus distance, fstop
    (1,   (0.10,-1.79,1.36), (0.0,-1.145,1.34), 70, 0.67, 1.9),
    (24,  (0.08,-1.70,1.36), (0.0,-1.145,1.34), 72, 0.59, 1.9),
    (44,  (0.00,-1.29,1.16), (-0.02,-0.45,1.18), 60, 0.85, 2.2),
    (66,  (0.00,-1.04,1.00), (0.0,0.16,1.05),   50, 1.10, 2.6),
    (100, (0.05,-0.72,0.87), (0.0,0.55,1.03),   43, 1.20, 2.8),
    (145, (0.02,-0.10,0.81),  (0.0,0.85,1.25),   38, 0.95, 3.2),
    (190, (0.00,0.30,0.88),   (0.0,0.86,1.52),   35, 0.72, 3.0),
    (238, (0.00,0.16,1.16),   (0.0,0.84,1.55),   40, 0.82, 2.8),
    (274, (0.00,-0.03,1.62),  (0.0,0.60,1.70),   44, 0.75, 3.2),
    (310, (0.00,0.00,2.38),   (0.0,0.05,2.85),   46, 0.60, 3.6),
    (342, (0.00,-0.02,3.16),  (0.0,0.0,3.36),    46, 0.50, 3.6),
    (372, (0.70,-1.60,3.55),  (0.0,0.0,2.70),    42, 1.55, 4.0),
    (416, (2.60,-3.70,3.10),  (0.0,0.0,1.90),    38, 4.20, 5.6),
    (480, (4.60,-6.60,2.90),  (0.0,0.0,1.65),    38, 7.90, 8.0),
]
for f, loc, aim, lens, focus, fs in shots:
    cam.location = loc; cam.keyframe_insert('location', frame=f)
    target.location = aim; target.keyframe_insert('location', frame=f)
    cam_data.lens = lens; cam_data.keyframe_insert('lens', frame=f)
    cam_data.dof.focus_distance = focus; cam_data.dof.keyframe_insert('focus_distance', frame=f)
    cam_data.dof.aperture_fstop = fs; cam_data.dof.keyframe_insert('aperture_fstop', frame=f)
set_interp(cam, 'BEZIER')
set_interp(target, 'BEZIER')

# atomizer squeeze animation
for f, loc, sc in [
    (1,(0,0,3.47),(1,1,1)), (40,(0,0,3.47),(1,1,1)),
    (51,(0,0,3.44),(1.13,1.13,0.81)), (58,(0,0,3.42),(1.16,1.16,0.74)),
    (70,(0,0,3.48),(0.95,0.95,1.07)), (84,(0,0,3.48),(1.03,1.03,0.96)),
    (100,(0,0,3.47),(1,1,1)), (480,(0,0,3.47),(1,1,1))]:
    bulb.location = loc; bulb.scale = sc
    bulb.keyframe_insert('location', frame=f); bulb.keyframe_insert('scale', frame=f)
for f, z in [(1,3.16),(42,3.16),(55,3.12),(60,3.115),(72,3.16),(480,3.16)]:
    stem.location.z = z; stem.keyframe_insert('location', frame=f)
set_interp(bulb, 'BEZIER')
set_interp(stem, 'BEZIER')

# ===========================================================================
# 9. WORLD / RENDER SETTINGS
# ===========================================================================
world = bpy.data.worlds.new('Midnight violet world')
bpy.context.scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = rgba('#120d21')
bg.inputs['Strength'].default_value = 0.75

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 8
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 4
sc.cycles.volume_bounces = 1
sc.render.resolution_x = 512
sc.render.resolution_y = 288
sc.render.resolution_percentage = 100
sc.render.fps = 24
sc.frame_start = 1
sc.frame_end = 480
sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = 0.25
sc.view_settings.gamma = 1.0
os.makedirs(os.path.join(ROOT, 'frames'), exist_ok=True)
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.filepath = os.path.join(ROOT, 'frames', 'frame_')
sc.camera = cam
sc.frame_set(1)

# viewport camera for convenience
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_perspective = 'CAMERA'

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'cathedral_perfume.blend'))
result = {
    'built': True,
    'objects': len(bpy.data.objects),
    'materials': len(bpy.data.materials),
    'frames': [sc.frame_start, sc.frame_end],
    'resolution': [sc.render.resolution_x, sc.render.resolution_y],
    'saved': os.path.join(ROOT, 'cathedral_perfume.blend'),
}
