import bpy

SC = bpy.context.scene
cam = SC.camera
target = bpy.data.objects['CamTarget']

# --- low-angle approach: the glass shows dark room + lantern glow, then a quick crossing ---
for f, loc in (
    (150, (0.92, -0.92, 0.42)),
    (200, (0.45, -0.55, 0.58)),
    (220, (0.12, -0.40, 0.70)),
):
    cam.location = loc
    cam.keyframe_insert(data_path='location', frame=f)

for f, loc in (
    (150, (-0.15, -0.08, 0.75)),
    (200, (-0.18, -0.10, 0.76)),
    (220, (-0.24, -0.13, 0.785)),
):
    target.location = loc
    target.keyframe_insert(data_path='location', frame=f)

# --- matching rack focus ---
dof = cam.data.dof
for f, d in (
    (96, 1.86),
    (150, 1.15),
    (200, 0.70),
    (220, 0.50),
    (230, 0.30),
    (264, 0.247),
    (288, 0.247),
    (456, 2.30),
    (480, 2.53),
):
    dof.focus_distance = d
    cam.data.keyframe_insert(data_path='dof.focus_distance', frame=f)

bpy.ops.wm.save_as_mainfile(filepath='/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi/arctic_outpost_globe.blend')

result = {'ok': True, 'cam150': tuple(cam.location)}
