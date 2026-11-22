import bpy

SC = bpy.context.scene
cam = SC.camera
target = bpy.data.objects['CamTarget']
dof = cam.data.dof

# --- hold readable framing, then a fast dive through the glass ---
for f, loc in (
    (150, (1.02, -1.02, 0.50)),
    (200, (0.88, -0.88, 0.62)),
    (225, (0.30, -0.50, 0.72)),
):
    cam.location = loc
    cam.keyframe_insert(data_path='location', frame=f)

for f, loc in (
    (150, (-0.12, -0.08, 0.73)),
    (200, (-0.18, -0.10, 0.76)),
    (225, (-0.24, -0.13, 0.79)),
):
    target.location = loc
    target.keyframe_insert(data_path='location', frame=f)

# --- rack focus matching the new path ---
for f, d in (
    (96, 1.50),
    (150, 1.05),
    (200, 0.95),
    (225, 0.62),
    (264, 0.247),
    (288, 0.247),
    (456, 2.30),
    (480, 2.53),
):
    dof.focus_distance = d
    cam.data.keyframe_insert(data_path='dof.focus_distance', frame=f)

dof.aperture_fstop = 2.8

# --- gentle exposure trim ---
SC.cycles.film_exposure = 1.15
bpy.data.objects['Moonlight'].data.energy = 3.2
bpy.data.objects['ArcticFill'].data.energy = 13.5

bpy.ops.wm.save_as_mainfile(filepath='/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi/arctic_outpost_globe.blend')

result = {'ok': True, 'exposure': SC.cycles.film_exposure}
