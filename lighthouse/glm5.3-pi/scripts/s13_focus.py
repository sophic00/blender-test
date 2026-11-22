import bpy

SC = bpy.context.scene
cam = SC.camera
dof = cam.data.dof

# rack-focus dive: animate focus distance instead of tracking a target
dof.focus_object = None
dof.aperture_fstop = 3.4

FD = [
    (1,   1.86),   # opening: globe sharp
    (96,  1.86),
    (150, 0.77),   # hover: frosted glass surface in focus (frost macro)
    (200, 0.58),   # passing through the glass
    (230, 0.30),   # emerging inside
    (264, 0.247),  # lantern window
    (288, 0.247),
    (456, 2.30),   # pull back
    (480, 2.53),   # wide reveal
]
for f, d in FD:
    dof.focus_distance = d
    cam.data.keyframe_insert(data_path='dof.focus_distance', frame=f)

bpy.ops.wm.save_as_mainfile(filepath='/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi/arctic_outpost_globe.blend')

result = {
    'ok': True,
    'fstop': dof.aperture_fstop,
    'keys': FD,
}
