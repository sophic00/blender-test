import bpy, bmesh, math
from math import radians
from mathutils import Vector

COL = bpy.data.collections['Outpost']
ROOT = bpy.data.objects['GlobeRoot']
SC = bpy.context.scene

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

# idempotent rebuild: purge leftovers
for o in [o for o in list(bpy.data.objects) if o.name.startswith(('SnowFlake', 'SnowEmitter', 'SnowVortex', 'SnowTurb', 'SnowWind'))]:
    bpy.data.objects.remove(o, do_unlink=True)
for p in [p for p in list(bpy.data.particles) if p.name.startswith('Snowfall')]:
    bpy.data.particles.remove(p)

# dreamy miniature gravity so the flurry settles over ~5 seconds
SC.gravity = (0.0, 0.0, -0.12)

# ---------------- snowflake instanced geometry ----------------
def build_flake(bm):
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.0034)
flake = new_mesh('SnowFlake', build_flake, smooth=True)
flake.location = (0, 0, 0.20)          # hidden inside the brass base
flake.data.materials.append(bpy.data.materials['Snow'])

# ---------------- emitter ----------------
def build_em(bm):
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=0.38)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.78))
emitter = new_mesh('SnowEmitter', build_em, parent=ROOT, smooth=True)

ps = bpy.data.particles.new('Snowfall')
ps.count = 2400
ps.frame_start = 1
ps.frame_end = 1
ps.lifetime = 900
ps.emit_from = 'VOLUME'
ps.physics_type = 'NEWTON'
ps.integrator = 'MIDPOINT'
ps.particle_size = 0.008
ps.size_random = 0.55
ps.factor_random = 0.2
ps.render_type = 'OBJECT'
ps.instance_object = flake
emitter.visible_camera = False
emitter.visible_shadow = False
emitter.visible_diffuse = False
emitter.visible_glossy = False
ps.effector_weights.gravity = 1.0

mod = emitter.modifiers.new('Snowfall', 'PARTICLE_SYSTEM')
mod.particle_system.settings = ps

# ---------------- force fields ----------------
def add_field(name, ftype, loc):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.object.effector_add(type=ftype, radius=0.2, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    COL.objects.link(ob)
    ob.parent = ROOT
    ob.matrix_parent_inverse = ROOT.matrix_world.inverted()
    return ob

vortex = add_field('SnowVortex', 'VORTEX', (0, 0, 0.74))
vortex.field.strength = 10.0
vortex.field.size = 0.0
vortex.field.falloff_power = 1.2
vortex.field.use_max_distance = True
vortex.field.distance_max = 1.0

turb = add_field('SnowTurb', 'TURBULENCE', (0, 0, 0.74))
turb.field.strength = 1.2
turb.field.size = 0.38

wind = add_field('SnowWind', 'WIND', (0.5, 0.0, 0.5))
wind.field.strength = 0.05
wind.rotation_quaternion = Vector((1, 0, 0)).to_track_quat('-Z', 'Y')

# ---------------- collisions ----------------
def add_collision(ob, damping, friction, stick):
    if 'Collision' not in [m.name for m in ob.modifiers]:
        ob.modifiers.new('Collision', 'COLLISION')
    cs = ob.collision
    cs.damping = damping
    cs.friction_factor = friction
    cs.stickiness = stick
    return ob

add_collision(bpy.data.objects['Terrain'], 0.35, 1.0, 0.9)
add_collision(bpy.data.objects['IceSheet'], 0.35, 1.0, 0.9)
add_collision(bpy.data.objects['Plinth'], 0.35, 1.0, 0.9)
add_collision(bpy.data.objects['GlassGlobe'], 0.9, 0.5, 4.0)
for n in ('HutLodge_Roof', 'HutCabin_Roof', 'HutShed_Roof', 'HutLodge', 'HutCabin', 'HutShed'):
    ob = bpy.data.objects.get(n)
    if ob:
        add_collision(ob, 0.4, 1.0, 0.9)
add_collision(bpy.data.objects['LighthouseDeck'], 0.4, 1.0, 0.9)
add_collision(bpy.data.objects['LanternRoof'], 0.4, 1.0, 0.9)
add_collision(bpy.data.objects['LighthouseRock'], 0.4, 1.0, 0.9)

SC.frame_set(1)
SC.frame_set(96)

result = {
    'ok': True,
    'gravity': tuple(SC.gravity),
    'particles': ps.name,
    'count': ps.count,
    'colliders': sum(1 for o in COL.objects if 'Collision' in [m.type for m in o.modifiers]),
}
