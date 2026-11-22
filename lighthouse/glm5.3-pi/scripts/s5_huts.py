import bpy, bmesh, math
from math import radians
from mathutils import Vector
from mathutils import noise

COL = bpy.data.collections['Outpost']
ROOT = bpy.data.objects['GlobeRoot']

def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def terrain_z(x, y):
    n1 = noise.noise(Vector((x * 4.0, y * 4.0, 1.7)))
    n2 = noise.noise(Vector((x * 11.0, y * 11.0, 4.2)))
    h = 0.020 * n1 + 0.006 * n2 + 0.004
    dx = (x - 0.14) / 0.185
    dy = (y + 0.16) / 0.135
    d = math.sqrt(dx * dx + dy * dy)
    h *= sstep(0.75, 1.35, d)
    return 0.408 + h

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

def make_hut(name, x, y, ryaw, w, d, h, rise, windows, door_side):
    """
    Body: 5-sided gable prism, planks; door (red) and glowing windows as proud quads.
    windows: list of (wall, u) wall in {'-Y','+Y','-X','+X'}; u in [-1..1] along the wall.
    door_side: wall for the door.
    """
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    prof = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h), (0.0, h + rise), (-w / 2, h)]
    vA = [bm.verts.new((px, -d / 2, pz)) for px, pz in prof]
    vB = [bm.verts.new((px, d / 2, pz)) for px, pz in prof]
    for i in range(5):
        a0, a1 = vA[i], vA[(i + 1) % 5]
        b0, b1 = vB[i], vB[(i + 1) % 5]
        bm.faces.new((a0, a1, b1, b0))
    bm.faces.new(vA)   # end caps
    bm.faces.new(vB)
    for f in bm.faces:
        f.material_index = 0

    def wall_quad(wall, u, sz_u, sz_v, zoff, midx, out=0.0008):
        # returns face on given wall, proud by `out`
        half = {'-Y': (-d / 2 - out, 'y'), '+Y': (d / 2 + out, 'y'),
                '-X': (-w / 2 - out, 'x'), '+X': (w / 2 + out, 'x')}[wall]
        if wall in ('-Y', '+Y'):
            y = half[0]
            x0, x1 = u * w * 0.5 - sz_u / 2, u * w * 0.5 + sz_u / 2
            z0, z1 = zoff, zoff + sz_v
            vs = [bm.verts.new((x0, y, z0)), bm.verts.new((x1, y, z0)),
                  bm.verts.new((x1, y, z1)), bm.verts.new((x0, y, z1))]
        else:
            x = half[0]
            y0, y1 = u * d * 0.5 - sz_u / 2, u * d * 0.5 + sz_u / 2
            z0, z1 = zoff, zoff + sz_v
            vs = [bm.verts.new((x, y0, z0)), bm.verts.new((x, y1, z0)),
                  bm.verts.new((x, y1, z1)), bm.verts.new((x, y0, z1))]
        f = bm.faces.new(vs)
        f.material_index = midx
        return f

    # glowing windows (material 2)
    for wall, u in windows:
        wall_quad(wall, u, 0.016, 0.013, h * 0.35, 2)
    # red door (material 1)
    wall_quad(door_side, 0.0, 0.014, 0.022, 0.0005, 1)

    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    link(ob, ROOT)
    for mn in ('Planks', 'RedPaint', 'WindowGlow'):
        ob.data.materials.append(bpy.data.materials[mn])
    ob.location = (x, y, terrain_z(x, y) - 0.004)
    ob.rotation_euler[2] = ryaw

    # snowy roof slabs (separate mesh, one object)
    roof = bpy.data.meshes.new(name + '_Roof')
    bm = bmesh.new()
    for s in (-1, 1):
        ang = math.atan2(rise, w / 2)
        ln = math.hypot(w / 2 + 0.010, rise) + 0.008
        cx = s * (w / 4 + 0.002)
        cz = h + rise * 0.5 + 0.003
        base = bm.verts.new
        p0 = base((cx - s * math.cos(ang) * ln / 2, -d / 2 - 0.009, cz - math.sin(ang) * ln / 2))
        p1 = base((cx + s * math.cos(ang) * ln / 2, -d / 2 - 0.009, cz + math.sin(ang) * ln / 2))
        p2 = base((cx + s * math.cos(ang) * ln / 2, d / 2 + 0.009, cz + math.sin(ang) * ln / 2))
        p3 = base((cx - s * math.cos(ang) * ln / 2, d / 2 + 0.009, cz - math.sin(ang) * ln / 2))
        q0 = base((p0.co.x, p0.co.y, p0.co.z + 0.006))
        q1 = base((p1.co.x, p1.co.y, p1.co.z + 0.006))
        q2 = base((p2.co.x, p2.co.y, p2.co.z + 0.006))
        q3 = base((p3.co.x, p3.co.y, p3.co.z + 0.006))
        bm.faces.new((p0, p1, p2, p3))
        bm.faces.new((q3, q2, q1, q0))
        # side caps
        bm.faces.new((p0, p1, q1, q0))
        bm.faces.new((p2, p3, q3, q2))
        bm.faces.new((p1, p2, q2, q1))
        bm.faces.new((p3, p0, q0, q3))
    bm.to_mesh(roof)
    bm.free()
    rob = bpy.data.objects.new(name + '_Roof', roof)
    link(rob, ROOT)
    rob.data.materials.append(bpy.data.materials['Snow'])
    rob.location = (x, y, terrain_z(x, y) - 0.004)
    rob.rotation_euler[2] = ryaw

    # warm interior light
    ld = bpy.data.lights.new(name + '_Light', type='POINT')
    ld.energy = 1.1
    ld.color = (1.0, 0.50, 0.22)
    ld.shadow_soft_size = 0.016
    lob = bpy.data.objects.new(name + '_Light', ld)
    link(lob, ROOT)
    lob.location = (x, y, terrain_z(x, y) + h * 0.55)
    return ob

# ---------------- huts ----------------
make_hut('HutLodge', 0.03, 0.13, radians(12), 0.130, 0.095, 0.046, 0.040,
         windows=[('-Y', -0.45), ('-Y', 0.35), ('+X', 0.0), ('-X', -0.2)],
         door_side='-Y')
make_hut('HutCabin', -0.13, 0.215, radians(-28), 0.095, 0.070, 0.038, 0.033,
         windows=[('-Y', -0.3), ('-Y', 0.45), ('-X', 0.1)],
         door_side='-Y')
make_hut('HutShed', -0.225, 0.05, radians(44), 0.065, 0.050, 0.030, 0.026,
         windows=[('-Y', 0.0)],
         door_side='+X')

# ---------------- radio mast ----------------
def build_pole(bm):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.0035, radius2=0.0025, depth=0.24)
mast = new_mesh('Mast', build_pole, parent=ROOT, smooth=True)
mx, my = -0.02, 0.30
mz = terrain_z(mx, my)
mast.location = (mx, my, mz + 0.12)

def build_bar(bm):
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.028, 0.003, 0.003), verts=bm.verts)
for i, bz in enumerate((0.07, 0.12, 0.17)):
    bar = new_mesh(f'MastBar{i}', build_bar, parent=ROOT)
    bar.location = (mx, my, mz + bz)
    bar.data.materials.append(bpy.data.materials['RedPaint'])

def build_blink(bm):
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.006)
blink = new_mesh('MastBlink', build_blink, parent=ROOT, smooth=True)
blink.location = (mx, my, mz + 0.245)
blink.data.materials.append(bpy.data.materials['BlinkRed'])

# tiny guy-wire anchors
def build_guy(bm):
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.004)
for gx, gy in ((0.03, 0.26), (-0.06, 0.27), (-0.03, 0.335)):
    g = new_mesh('GuyAnchor', build_guy, parent=ROOT)
    g.location = (gx, gy, terrain_z(gx, gy))

result = {
    'ok': True,
    'huts': [o.name for o in COL.objects if o.name.startswith('Hut')],
    'mast_z': mz,
}
