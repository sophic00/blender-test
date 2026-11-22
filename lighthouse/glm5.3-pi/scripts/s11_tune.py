import bpy
from mathutils import Vector

SC = bpy.context.scene

def boost(mat_name, strength, node_type='EMISSION'):
    m = bpy.data.materials[mat_name]
    em = next(n for n in m.node_tree.nodes if n.type == node_type)
    em.inputs['Strength'].default_value = strength

# ---------------- glass: subtle vintage frost (roughness drives transmission blur in 5.2) ----------------
g = bpy.data.materials['FrostedGlass']
pb = next(n for n in g.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
pb.inputs['Roughness'].default_value = 0.09

# ---------------- global exposure & moon/fills ----------------
SC.cycles.film_exposure = 1.28
bpy.data.objects['Moonlight'].data.energy = 3.4
bpy.data.objects['ArcticFill'].data.energy = 15.0
bpy.data.objects['FrontFill'].data.energy = 6.5

# ---------------- warm sources ----------------
bpy.data.objects['DeskLampLight'].data.energy = 30.0
for ob in bpy.data.objects:
    if ob.name.startswith('Hut') and ob.name.endswith('_Light'):
        ob.data.energy = 3.0
boost('WindowGlow', 8.5)
boost('LampGlow', 6.0)

# ---------------- beam prominence ----------------
bpy.data.objects['BeamSpot'].data.energy = 90.0
bm = bpy.data.materials['BeamMat']
mr = next(n for n in bm.node_tree.nodes if n.type == 'MAP_RANGE')
mr.inputs['To Min'].default_value = 3.2
vol = next(n for n in bm.node_tree.nodes if n.type == 'PRINCIPLED_VOLUME')
vol.inputs['Emission Strength'].default_value = 1.5

# ---------------- lantern closeup: pull back a touch so the lantern reads in context ----------------
cam = SC.camera
for f, loc in ((264, (-0.06, -0.30, 0.825)), (288, (-0.07, -0.305, 0.83))):
    cam.location = loc
    cam.keyframe_insert(data_path='location', frame=f)

# ---------------- wide reveal: tilt down slightly for more desk ----------------
target = bpy.data.objects['CamTarget']
for f, loc in ((456, (0, 0, 0.42)), (480, (0, 0, 0.36))):
    target.location = loc
    target.keyframe_insert(data_path='location', frame=f)

# ---------------- snow flakes slightly bigger for readability ----------------
for p in bpy.data.particles:
    if p.name.startswith('Snowfall'):
        p.particle_size = 0.011

# ---------------- hide the interior atmosphere volume (big render-time save) ----------------
bpy.data.objects['Atmosphere'].hide_render = True

bpy.ops.wm.save_as_mainfile(filepath='/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi/arctic_outpost_globe.blend')

result = {
    'ok': True,
    'exposure': SC.cycles.film_exposure,
    'atmos_hidden': bpy.data.objects['Atmosphere'].hide_render,
    'glass_rough': pb.inputs['Roughness'].default_value,
}
