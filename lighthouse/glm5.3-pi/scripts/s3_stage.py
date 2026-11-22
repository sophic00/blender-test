import bpy, bmesh, math
from math import radians
from mathutils import Vector, Euler, Quaternion

COL = bpy.data.collections['Outpost']
SC = bpy.context.scene

# idempotent rebuild: purge anything from a previous pass
for o in list(COL.objects):
    COL.objects.unlink(o)
    bpy.data.objects.remove(o, do_unlink=True)

def link(ob, parent=None):
    COL.objects.link(ob)
    if parent:
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob

def new_mesh(name, build, parent=None, smooth=False):
    bm = bmesh.new()
    build(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    if smooth:
        me.shade_smooth()
    bm.free()
    ob = bpy.data.objects.new(name, me)
    link(ob, parent)
    return ob

def mat(ob, name):
    ob.data.materials.clear()
    ob.data.materials.append(bpy.data.materials[name])
    return ob

def simple_mat(name, color, rough=0.9):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            n.inputs['Base Color'].default_value = (*color, 1.0)
            n.inputs['Roughness'].default_value = rough
    return m

# =============================== GlobeRoot ===============================
root = bpy.data.objects.new('GlobeRoot', None)
root.empty_display_size = 0.05
root.location = (0, 0, 0)
link(root)
ROOT = root

# =============================== Desk ===============================
def build_desk(bm):
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(3.4, 2.2, 0.07), verts=bm.verts)
desk = new_mesh('Desk', build_desk)
desk.location = (0, 0, -0.035)
mat(desk, 'WetWood')
bev = desk.modifiers.new('Bevel', 'BEVEL')
bev.width = 0.012
bev.segments = 2
bev.limit_method = 'ANGLE'
bev.angle_limit = radians(75)

# =============================== Backdrop ===============================
simple_mat('Backdrop', (0.010, 0.012, 0.018), 0.95)
def build_plane(bm):
    bmesh.ops.create_grid(bm, x_segments=2, y_segments=2, size=0.5)
    bmesh.ops.scale(bm, vec=(10.0, 7.0, 1.0), verts=bm.verts)
bd = new_mesh('Backdrop', build_plane)
bd.location = (-2.55, 2.25, 0.45)
d = Vector((1.55, -1.35, 0.45)) - bd.location
bd.rotation_quaternion = d.normalized().to_track_quat('Z', 'Y')
mat(bd, 'Backdrop')

# =============================== Desk lamp ===============================
LX, LY = 0.98, -0.62
def build_disc(bm):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.055, radius2=0.055, depth=0.016)
lampbase = new_mesh('DeskLamp_Base', build_disc)
lampbase.location = (LX, LY, 0.008)
mat(lampbase, 'Brass')

def build_stem(bm):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.007, radius2=0.005, depth=0.30)
stem = new_mesh('DeskLamp_Stem', build_stem, smooth=True)
stem.location = (LX, LY, 0.16)
mat(stem, 'Brass')

shade_d = (Vector((0, 0, 0.42)) - Vector((LX, LY, 0.30))).normalized()
def build_shade(bm):
    bmesh.ops.create_cone(bm, cap_ends=False, segments=40, radius1=0.055, radius2=0.020, depth=0.085)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, -0.0425))
shade = new_mesh('DeskLamp_Shade', build_shade, smooth=True)
shade.location = Vector((LX, LY, 0.30)) + shade_d * 0.05
shade.rotation_quaternion = shade_d.to_track_quat('-Z', 'Y')   # mouth (-Z) faces the globe
mat(shade, 'ShadeGreen')

def build_glowbulb(bm):
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.02)
bulb = new_mesh('DeskLamp_Bulb', build_glowbulb)
bulb.location = Vector((LX, LY, 0.30)) + shade_d * 0.045
mat(bulb, 'ShadeGlow')

ld = bpy.data.lights.new('DeskLampLight', type='POINT')
ld.energy = 16.0
ld.color = (1.0, 0.55, 0.28)
ld.shadow_soft_size = 0.035
lob = bpy.data.objects.new('DeskLampLight', ld)
lob.location = Vector((LX, LY, 0.30)) + shade_d * 0.062
link(lob)

# =============================== Brass base ===============================
BASE_PTS = [
    (0.000, 0.000), (0.310, 0.000), (0.355, 0.018), (0.370, 0.070),
    (0.345, 0.120), (0.322, 0.168), (0.348, 0.240), (0.372, 0.300),
    (0.396, 0.352), (0.000, 0.352),
]
def build_base(bm):
    verts = [bm.verts.new((r, 0.0, z)) for r, z in BASE_PTS]
    bmesh.ops.spin(bm, geom=verts, axis=(0, 0, 1), cent=(0, 0, 0),
                   steps=96, angle=2 * math.pi, use_merge=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
base = new_mesh('Base', build_base, parent=ROOT, smooth=True)
mat(base, 'Brass')

# decorative waist ring
def build_ring(bm):
    bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=0.335, radius2=0.335, depth=0.022)
waist = new_mesh('BaseWaistRing', build_ring, parent=ROOT, smooth=True)
waist.location = (0, 0, 0.168)
mat(waist, 'Brass')

# =============================== Plinth (brass floor inside globe) ===============================
def build_plinth(bm):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=0.355, radius2=0.352, depth=0.11)
plinth = new_mesh('Plinth', build_plinth, parent=ROOT, smooth=True)
plinth.location = (0, 0, 0.352)
mat(plinth, 'Brass')

# =============================== Glass globe ===============================
def build_glass(bm):
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=0.5)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.66))
glass = new_mesh('GlassGlobe', build_glass, parent=ROOT, smooth=True)
mat(glass, 'FrostedGlass')
glass.visible_shadow = False
glass.visible_diffuse = False

# =============================== Atmosphere volume ===============================
def build_atmos(bm):
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=0.478)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.70))
atmos = new_mesh('Atmosphere', build_atmos, parent=ROOT, smooth=True)
mat(atmos, 'AtmosMat')
try:
    atmos.visible_volume_only = True
except AttributeError:
    atmos.visible_shadow = False
    atmos.visible_diffuse = False
    atmos.visible_glossy = False

# =============================== Plaque + engraved text ===============================
def build_plaque(bm):
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.15, 0.055, 0.006), verts=bm.verts)
plaque = new_mesh('Plaque', build_plaque, parent=ROOT)
mat(plaque, 'Brass')
plaque.location = (0.268, -0.268, 0.062)
yaw = Euler((0, 0, radians(-45)), 'XYZ').to_quaternion()
tilt = Euler((radians(12), 0, 0), 'XYZ').to_quaternion()
plaque.rotation_quaternion = yaw @ tilt

try:
    tc = bpy.data.curves.new('PlaqueText', type='FONT')
    tc.body = 'ARCTIC STATION'
    tc.size = 0.026
    tc.align_x = 'CENTER'
    tc.align_y = 'CENTER'
    tc.extrude = 0.0016
    txt = bpy.data.objects.new('PlaqueText', tc)
    link(txt, ROOT)
    mat(txt, 'BrassDark')
    txt.location = plaque.location + Vector((0.012, -0.012, 0.006))
    txt.rotation_quaternion = plaque.rotation_quaternion
    text_ok = True
except Exception as e:
    text_ok = str(e)

result = {
    'ok': True,
    'objects': [o.name for o in COL.objects],
    'text_ok': text_ok,
}
