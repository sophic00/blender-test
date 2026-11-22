import bpy, bmesh, math
from math import radians
from mathutils import Vector
from mathutils import noise

COL = bpy.data.collections['Outpost']
ROOT = bpy.data.objects['GlobeRoot']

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

def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

# ---- diorama ground height (shared formula) ----
def terrain_z(x, y):
    n1 = noise.noise(Vector((x * 4.0, y * 4.0, 1.7)))
    n2 = noise.noise(Vector((x * 11.0, y * 11.0, 4.2)))
    h = 0.020 * n1 + 0.006 * n2 + 0.004
    dx = (x - 0.14) / 0.185
    dy = (y + 0.16) / 0.135
    d = math.sqrt(dx * dx + dy * dy)
    h *= sstep(0.75, 1.35, d)          # flatten under the harbor
    return 0.408 + h

# =============================== Terrain disc ===============================
SEGS, RINGS = 96, 13
RMAX = 0.335

def build_terrain(bm):
    vcenter = bm.verts.new((0, 0, terrain_z(0, 0)))
    rings = []
    for k in range(1, RINGS + 1):
        r = RMAX * k / RINGS
        ring = []
        for j in range(SEGS):
            a = 2 * math.pi * j / SEGS
            x, y = r * math.cos(a), r * math.sin(a)
            ring.append(bm.verts.new((x, y, terrain_z(x, y))))
        rings.append(ring)
    # center fan
    for j in range(SEGS):
        j2 = (j + 1) % SEGS
        bm.faces.new((vcenter, rings[0][j], rings[0][j2]))
    # ring quads
    for k in range(RINGS - 1):
        for j in range(SEGS):
            j2 = (j + 1) % SEGS
            bm.faces.new((rings[k][j], rings[k][j2], rings[k + 1][j2], rings[k + 1][j]))
    # outer rim (slightly lifted lip so snow meets the brass cleanly)
    for j in range(SEGS):
        j2 = (j + 1) % SEGS
        v1, v2 = rings[-1][j], rings[-1][j2]
        a1 = 2 * math.pi * j / SEGS
        a2 = 2 * math.pi * j2 / SEGS
        vo1 = bm.verts.new((0.352 * math.cos(a1), 0.352 * math.sin(a1), v1.co.z + 0.002))
        vo2 = bm.verts.new((0.352 * math.cos(a2), 0.352 * math.sin(a2), v2.co.z + 0.002))
        bm.faces.new((v1, v2, vo2, vo1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

terrain = new_mesh('Terrain', build_terrain, parent=ROOT, smooth=True)
mat(terrain, 'Snow')

# =============================== Harbor ice sheet ===============================
def build_ice(bm):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=0.175, radius2=0.175, depth=0.012)
    bmesh.ops.scale(bm, vec=(1.0, 0.72, 1.0), verts=bm.verts)
ice = new_mesh('IceSheet', build_ice, parent=ROOT, smooth=True)
ice.location = (0.14, -0.16, 0.410)
ice.rotation_euler[2] = radians(15)
mat(ice, 'Ice')

# =============================== Rocks ===============================
ROCKS = [
    (0.02, -0.28, 0.016, 0.7), (0.30, -0.10, 0.013, 0.6),
    (0.26, -0.24, 0.010, 0.8), (0.05, -0.05, 0.008, 0.9),
    (-0.04, -0.27, 0.012, 0.7), (0.19, -0.30, 0.009, 0.8),
    (-0.31, -0.05, 0.011, 0.65), (0.33, 0.02, 0.009, 0.7),
]
def rock_builder(rx, ry, rr, sq):
    def build(bm):
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rr)
        bmesh.ops.scale(bm, vec=(1.0, 1.0, sq), verts=bm.verts)
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Vector((rx, ry, rx)).rotation_difference(Vector((1, 1, 1))).to_matrix().to_4x4())
    return build
for i, (rx, ry, rr, sq) in enumerate(ROCKS):
    ob = new_mesh(f'Rock{i}', rock_builder(rx, ry, rr, sq), parent=ROOT, smooth=True)
    ob.location = (rx, ry, terrain_z(rx, ry) + rr * sq * 0.3)
    mat(ob, 'Rock')

# lighthouse point rock
def build_bigrock(bm):
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.065)
    bmesh.ops.scale(bm, vec=(1.15, 1.0, 0.55), verts=bm.verts)
bigrock = new_mesh('LighthouseRock', build_bigrock, parent=ROOT, smooth=True)
bigrock.location = (-0.24, -0.13, terrain_z(-0.24, -0.13) - 0.010)
mat(bigrock, 'Rock')

# =============================== Boat trapped in ice ===============================
def build_boat(bm):
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.055, 0.016, 0.011), verts=bm.verts)
    for v in bm.verts:
        t = 1.0 - 0.62 * (abs(v.co.x) / 0.055) ** 2.2
        v.co.y *= t
        v.co.z *= t
boat = new_mesh('Boat', build_boat, parent=ROOT)
boat.location = (0.205, -0.215, terrain_z(0.205, -0.215) + 0.008)
boat.rotation_euler[2] = radians(24)
mat(boat, 'BoatWood')

def build_cabin(bm):
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.014, 0.011, 0.010), verts=bm.verts)
bcab = new_mesh('BoatCabin', build_cabin, parent=ROOT)
bcab.location = (0.225, -0.215, terrain_z(0.205, -0.215) + 0.015)
bcab.rotation_euler[2] = radians(24)
mat(bcab, 'WhitePaint')

result = {
    'ok': True,
    'terrain_center_z': terrain_z(0, 0),
    'terrain_edge_z': terrain_z(0.33, 0.0),
    'harbor_z': terrain_z(0.14, -0.16),
    'objects': [o.name for o in COL.objects if o.name.startswith(('Terrain', 'Ice', 'Rock', 'LighthouseRock', 'Boat'))],
}
