import bpy, math, random
from mathutils import Vector, noise

SC = bpy.context.scene
COL = bpy.data.collections['Outpost']
ROOT = bpy.data.objects['GlobeRoot']

# ------------------------------------------------------------------
# Scripted, deterministic snowfall: swirl -> settle -> land -> rest
# ------------------------------------------------------------------

# clean out the failed physics approach
for n in ('SnowEmitter', 'SnowVortex', 'SnowTurb', 'SnowWind', 'SnowDrag', 'SnowWell', 'SnowFlake'):
    ob = bpy.data.objects.get(n)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)
for p in [p for p in list(bpy.data.particles) if p.name.startswith('Snowfall')]:
    bpy.data.particles.remove(p)
for m in [m for m in list(bpy.data.meshes) if m.name.startswith(('SnowFlake', 'SnowEmitter'))]:
    bpy.data.meshes.remove(m)
SC.gravity = (0.0, 0.0, -0.075)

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

# flake prototype mesh (shared by all: each object links its own copy? no - share one mesh)
proto = bpy.data.meshes.new('FlakeMesh')
import bmesh
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.0036)
bm.to_mesh(proto)
bm.free()
snowmat = bpy.data.materials['Snow']

rng = random.Random(4217)
N = 700
KEYSTEP = 5
FRAMES = 480

def make_flake(i):
    ob = bpy.data.objects.new(f'Flake{i:03d}', proto)
    COL.objects.link(ob)
    ob.parent = ROOT                     # ROOT at origin with identity transform
    ob.matrix_parent_inverse.identity()
    ob.data.materials.append(snowmat)
    ob.visible_shadow = False
    ob.scale = (rng.uniform(0.6, 1.8),) * 3
    return ob

count_made = 0
for i in range(N):
    r0 = 0.40 * math.sqrt(rng.random())
    th0 = rng.uniform(0.0, 2.0 * math.pi)
    z0 = rng.uniform(0.47, 1.12)
    om_mul = rng.uniform(0.6, 1.5)
    phase = rng.uniform(0.0, 2.0 * math.pi)
    fall_mul = rng.uniform(0.55, 1.35)
    late = rng.random() < 0.12
    r, th, z = r0, th0, z0
    ob = make_flake(i)
    count_made += 1
    landed_f = None
    land_pos = None
    for f in range(1, FRAMES + 1, KEYSTEP):
        if landed_f is None:
            # swirl: strong during the shake, decaying
            om = (0.055 * math.exp(-f / 42.0) + 0.004) * om_mul
            th += om * KEYSTEP
            # vertical churn during the shake, then gentle fall
            if f < 100:
                z += (0.0009 * math.sin(f * 0.33 + phase) - 0.0005) * KEYSTEP * fall_mul
            else:
                vfall = 0.0028 * (fall_mul * (0.55 if late else 1.0))
                z -= vfall * KEYSTEP
            # slight radial breathing, contained well inside the glass
            r += 0.0012 * math.sin(f * 0.09 + phase) * math.exp(-f / 90.0) * KEYSTEP
            r = max(0.02, min(0.435, r))
            x = r * math.cos(th)
            y = r * math.sin(th)
            floor = terrain_z(x, y) + 0.004 + (i % 7) * 0.0006
            if z <= floor and f > 60:
                z = floor
                landed_f = f
                land_pos = (x, y, z)
        else:
            x, y, z = land_pos
        ob.location = (x, y, z)
        ob.keyframe_insert(data_path='location', frame=f)
        if landed_f is not None:
            break
    if landed_f is None:
        # never landed: hold last position to the end
        ob.location = (r * math.cos(th), r * math.sin(th), z)
        ob.keyframe_insert(data_path='location', frame=FRAMES)

SC.frame_set(1)

# verify the arc numerically from the evaluated animation
dg = bpy.context.evaluated_depsgraph_get()
probe = {}
for f in (1, 30, 96, 160, 240, 320, 480):
    SC.frame_set(f)
    airborne = 0
    rmax = 0.0
    zmin, zmax = 9.9, -9.9
    for j in range(N):
        ob = bpy.data.objects[f'Flake{j:03d}'].evaluated_get(dg)
        loc = ob.matrix_world.translation
        if loc.z > 0.47:
            airborne += 1
        rmax = max(rmax, math.hypot(loc.x, loc.y))
        zmin = min(zmin, loc.z)
        zmax = max(zmax, loc.z)
    probe[f] = (airborne, round(rmax, 3), round(zmin, 3), round(zmax, 3))
SC.frame_set(1)

result = {
    'ok': True,
    'flakes': count_made,
    'probe': probe,
}
