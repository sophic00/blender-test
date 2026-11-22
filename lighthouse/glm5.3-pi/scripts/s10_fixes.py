import bpy
from mathutils import Vector

SC = bpy.context.scene
COL = bpy.data.collections['Outpost']

def link(ob):
    COL.objects.link(ob)
    return ob

# ---------------- 1) wide-shot camera: pull back, raise, show the desk ----------------
cam = SC.camera
for f, loc in ((456, (1.78, -1.58, 1.02)), (480, (1.88, -1.66, 1.10))):
    cam.location = loc
    cam.keyframe_insert(data_path='location', frame=f)
target = bpy.data.objects['CamTarget']
for f, loc in ((456, (0, 0, 0.46)), (480, (0, 0, 0.42))):
    target.location = loc
    target.keyframe_insert(data_path='location', frame=f)

# ---------------- 2) move desk lamp into the reveal frame ----------------
shift = Vector((0.17, -0.16, 0.0))
for n in ('DeskLamp_Base', 'DeskLamp_Stem', 'DeskLamp_Shade', 'DeskLamp_Bulb', 'DeskLampLight'):
    ob = bpy.data.objects[n]
    ob.location += shift

# ---------------- 3) lighting ----------------
bpy.data.objects['DeskLampLight'].data.energy = 24.0
bpy.data.objects['ArcticFill'].data.energy = 10.0

fl = bpy.data.lights.new('FrontFill', type='AREA')
fl.energy = 4.5
fl.color = (0.30, 0.45, 0.70)
fl.size = 0.35
fob = bpy.data.objects.new('FrontFill', fl)
fob.location = (1.4, -1.2, 0.75)
fd = (Vector((0, 0, 0.45)) - fob.location).normalized()
fob.rotation_quaternion = fd.to_track_quat('-Z', 'Y')
link(fob)

bpy.data.objects['Moonlight'].data.energy = 2.8

# hut interior lights
for ob in bpy.data.objects:
    if ob.name.startswith('Hut') and ob.name.endswith('_Light'):
        ob.data.energy = 2.3

# emission material boosts
def boost(mat_name, strength):
    m = bpy.data.materials[mat_name]
    em = next(n for n in m.node_tree.nodes if n.type == 'EMISSION')
    em.inputs['Strength'].default_value = strength

boost('WindowGlow', 7.5)
boost('LampGlow', 12.0)
boost('ShadeGlow', 9.0)

# beam: brighter spot + denser/hotter volume
bpy.data.objects['BeamSpot'].data.energy = 75.0
bm = bpy.data.materials['BeamMat']
mr = next(n for n in bm.node_tree.nodes if n.type == 'MAP_RANGE')
mr.inputs['To Min'].default_value = 2.6
bem = next(n for n in bm.node_tree.nodes if n.type == 'EMISSION')
bem.inputs['Strength'].default_value = 1.1

# ---------------- 4) exposure ----------------
try:
    SC.cycles.film_exposure = 1.12
except Exception:
    pass

# ---------------- save ----------------
import os
bpy.ops.wm.save_as_mainfile(filepath='/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi/arctic_outpost_globe.blend')

result = {
    'ok': True,
    'cam480': tuple(cam.location),
    'lamp_at': tuple(bpy.data.objects['DeskLamp_Base'].location),
    'lights': sorted(o.name for o in bpy.data.objects if o.type == 'LIGHT'),
}
