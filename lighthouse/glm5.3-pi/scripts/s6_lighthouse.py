import bpy, bmesh, math
from math import radians
from mathutils import Vector, Matrix

COL = bpy.data.collections['Outpost']
ROOT = bpy.data.objects['GlobeRoot']

LX, LY = -0.24, -0.13          # lighthouse axis (on the rocky point)
Z0 = 0.435                      # tower base
Z1 = 0.752                      # gallery deck
N_SEG = 9
LAMP_Z = 0.800                  # lamp / lantern window height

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

def rad_at(z):
    return 0.041 - (z - Z0) / (Z1 - Z0) * 0.0135

# =============================== tower (stacked striped segments) ===============================
def build_tower(bm):
    seg_h = (Z1 - Z0) / N_SEG
    for i in range(N_SEG):
        za = Z0 + i * seg_h
        zb = za + seg_h
        ra, rb = rad_at(za + 0.001), rad_at(zb - 0.001)
        bmesh.ops.create_cone(bm, cap_ends=False, segments=48,
                              radius1=ra, radius2=rb, depth=seg_h + 0.0015,
                              matrix=Matrix.Translation((LX, LY, (za + zb) / 2)))
    # bottom cap
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=48,
                          radius1=rad_at(Z0), radius2=rad_at(Z0), depth=0.002,
                          matrix=Matrix.Translation((LX, LY, Z0)))

tower = new_mesh('LighthouseTower', build_tower, parent=ROOT, smooth=True)
tower.data.materials.append(bpy.data.materials['RedPaint'])    # 0: even segments
tower.data.materials.append(bpy.data.materials['WhitePaint'])  # 1: odd segments
for f in tower.data.polygons:
    f.material_index = 0
# assign alternating stripes by z bands
seg_h = (Z1 - Z0) / N_SEG
for f in tower.data.polygons:
    cz = f.center.z
    idx = int((cz - Z0) / seg_h + 0.5)
    f.material_index = idx % 2

# tiny door + window slits on the tower
def build_flat(bm, w, h):
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(w, h, 1.0), verts=bm.verts)
door = new_mesh('LighthouseDoor', lambda bm: build_flat(bm, 0.012, 0.018), parent=ROOT)
door.location = (LX + rad_at(Z0 + 0.01) + 0.0005, LY, Z0 + 0.011)
door.rotation_euler[1] = radians(90)
door.data.materials.append(bpy.data.materials['RedPaint'])

# =============================== gallery, lantern, roof ===============================
def build_disc(bm, r, t):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r, radius2=r, depth=t)
deck = new_mesh('LighthouseDeck', lambda bm: build_disc(bm, 0.054, 0.006), parent=ROOT, smooth=True)
deck.location = (LX, LY, Z1 + 0.003)
deck.data.materials.append(bpy.data.materials['RedPaint'])

def build_rail(bm):
    bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.050, radius2=0.050, depth=0.0022)
rail = new_mesh('LighthouseRail', build_rail, parent=ROOT, smooth=True)
rail.location = (LX, LY, Z1 + 0.014)
rail.data.materials.append(bpy.data.materials['Brass'])

# lantern glass
def build_lantern(bm):
    bmesh.ops.create_cone(bm, cap_ends=False, segments=40, radius1=0.030, radius2=0.030, depth=0.056)
lantern = new_mesh('LanternGlass', build_lantern, parent=ROOT, smooth=True)
lantern.location = (LX, LY, Z1 + 0.062)
lantern.data.materials.append(bpy.data.materials['FrostedGlass'])
lantern.visible_shadow = False
lantern.visible_diffuse = False

# lamp (the warm heart)
def build_lamp(bm):
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.013)
lamp = new_mesh('Lamp', build_lamp, parent=ROOT, smooth=True)
lamp.location = (LX, LY, LAMP_Z)
lamp.data.materials.append(bpy.data.materials['LampGlow'])

# red roof cone + brass finial
def build_roof(bm):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.038, radius2=0.001, depth=0.048)
roof = new_mesh('LanternRoof', build_roof, parent=ROOT, smooth=True)
roof.location = (LX, LY, Z1 + 0.116)
roof.data.materials.append(bpy.data.materials['RedPaint'])

def build_fin(bm):
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.006)
fin = new_mesh('Finial', build_fin, parent=ROOT, smooth=True)
fin.location = (LX, LY, Z1 + 0.146)
fin.data.materials.append(bpy.data.materials['Brass'])

# small warm light at the lamp
ld = bpy.data.lights.new('LampLight', type='POINT')
ld.energy = 2.2
ld.color = (1.0, 0.72, 0.42)
ld.shadow_soft_size = 0.008
lob = bpy.data.objects.new('LampLight', ld)
lob.location = (LX, LY, LAMP_Z + 0.008)
link(lob, ROOT)

# =============================== rotating beam ===============================
pivot = bpy.data.objects.new('BeamPivot', None)
pivot.empty_display_size = 0.02
pivot.location = (LX, LY, LAMP_Z)
link(pivot, ROOT)

def build_beam(bm):
    N = 36
    va, vb = [], []
    for j in range(N):
        a = 2 * math.pi * j / N
        va.append(bm.verts.new((0.004, 0.011 * math.cos(a), 0.011 * math.sin(a))))
        vb.append(bm.verts.new((0.34, 0.160 * math.cos(a), 0.160 * math.sin(a))))
    for j in range(N):
        j2 = (j + 1) % N
        bm.faces.new((va[j], va[j2], vb[j2], vb[j]))
    bm.faces.new(va)
    bm.faces.new(list(reversed(vb)))

beam = new_mesh('BeamCone', build_beam, parent=pivot, smooth=True)
beam.location = (0, 0, 0)
beam.data.materials.append(bpy.data.materials['BeamMat'])

sd = bpy.data.lights.new('BeamSpot', type='SPOT')
sd.energy = 55.0
sd.color = (1.0, 0.85, 0.62)
sd.spot_size = radians(26)
sd.spot_blend = 0.55
sd.shadow_soft_size = 0.02
sd.use_shadow = True
sob = bpy.data.objects.new('BeamSpot', sd)
sob.rotation_quaternion = Vector((1, 0, 0)).to_track_quat('-Z', 'Y')
link(sob, pivot)

result = {
    'ok': True,
    'lamp_pos': (LX, LY, LAMP_Z),
    'objects': [o.name for o in COL.objects if 'Lighthouse' in o.name or o.name.startswith(('Lamp', 'Lantern', 'Beam', 'Finial'))],
}
