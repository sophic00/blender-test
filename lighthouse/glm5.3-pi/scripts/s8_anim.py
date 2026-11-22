import bpy, math
from math import radians
from mathutils import Vector

COL = bpy.data.collections['Outpost']
ROOT = bpy.data.objects['GlobeRoot']
SC = bpy.context.scene

# idempotent rebuild: purge leftovers
for o in [o for o in list(bpy.data.objects) if o.name.startswith(('Moonlight', 'ArcticFill', 'Cam', 'CamTarget'))]:
    bpy.data.objects.remove(o, do_unlink=True)

def link(ob, parent=None):
    COL.objects.link(ob)
    if parent:
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob

# smooth, non-overshooting default for every new key
prefs = bpy.context.preferences
prefs.edit.keyframe_new_handle_type = 'AUTO_CLAMPED'
prefs.edit.keyframe_new_interpolation_type = 'BEZIER'

def key_loc(ob, frame, loc):
    ob.location = loc
    ob.keyframe_insert(data_path='location', frame=frame)

# =============================== moonlight (cold teal) ===============================
ml = bpy.data.lights.new('Moonlight', type='SUN')
ml.energy = 2.3
ml.color = (0.38, 0.62, 0.92)
ml.angle = radians(1.6)
mob = bpy.data.objects.new('Moonlight', ml)
d = Vector((0.52, -0.35, -0.78)).normalized()
mob.rotation_quaternion = d.to_track_quat('-Z', 'Y')
link(mob)

# soft arctic fill from above-left (scattered moonlight)
fl = bpy.data.lights.new('ArcticFill', type='AREA')
fl.energy = 5.0
fl.color = (0.33, 0.52, 0.80)
fl.size = 0.65
fob = bpy.data.objects.new('ArcticFill', fl)
fob.location = (0.85, -0.85, 1.65)
fd = (Vector((0, 0, 0.45)) - fob.location).normalized()
fob.rotation_quaternion = fd.to_track_quat('-Z', 'Y')
link(fob)

# =============================== camera ===============================
cam_data = bpy.data.cameras.new('Cam')
cam_data.lens = 42
cam_data.sensor_width = 36
cam_data.clip_start = 0.01
cam_data.dof.use_dof = True
cam_data.dof.aperture_fstop = 2.8
cam_data.dof.aperture_blades = 8
cam = bpy.data.objects.new('Cam', cam_data)
link(cam)

target = bpy.data.objects.new('CamTarget', None)
target.empty_display_size = 0.05
link(target)
cam_data.dof.focus_object = target

con = cam.constraints.new('TRACK_TO')
con.target = target
con.track_axis = 'TRACK_NEGATIVE_Z'
con.up_axis = 'UP_Y'
SC.camera = cam

# --- camera dive path: outside -> through the flurry -> lantern -> wide reveal ---
key_loc(cam, 1,   (1.30, -1.30, 0.62))
key_loc(cam, 96,  (1.10, -1.10, 0.56))
key_loc(cam, 170, (0.559, -0.713, 0.672))
key_loc(cam, 220, (0.19, -0.447, 0.745))
key_loc(cam, 264, (-0.13, -0.22, 0.806))
key_loc(cam, 288, (-0.125, -0.235, 0.815))
key_loc(cam, 456, (1.44, -1.30, 0.88))
key_loc(cam, 480, (1.52, -1.37, 0.94))

key_loc(target, 1,   (0, 0, 0.70))
key_loc(target, 96,  (0, 0, 0.68))
key_loc(target, 264, (-0.24, -0.13, 0.800))
key_loc(target, 288, (-0.235, -0.125, 0.800))
key_loc(target, 456, (0, 0, 0.55))
key_loc(target, 480, (0, 0, 0.52))

# =============================== globe shake (f1..f68, decaying wobble) ===============================
SHX = [(1, 0.0), (6, 0.045), (12, -0.040), (18, 0.033), (24, -0.026),
       (31, 0.019), (38, -0.013), (46, 0.007), (54, -0.003), (62, 0.0)]
SHY = [(1, 0.0), (6, -0.018), (12, 0.016), (18, -0.013), (24, 0.010),
       (31, -0.007), (38, 0.005), (46, -0.003), (54, 0.001), (62, 0.0)]
SHZ = [(1, 0.0), (6, 0.055), (14, -0.048), (22, 0.038), (30, -0.028),
       (40, 0.018), (50, -0.010), (60, 0.004), (68, 0.0)]
for idx, seq in ((0, SHX), (1, SHY), (2, SHZ)):
    for f, v in seq:
        ROOT.rotation_euler[idx] = v
        ROOT.keyframe_insert(data_path='rotation_euler', index=idx, frame=f)

# =============================== snow force-field animation ===============================
vortex = bpy.data.objects['SnowVortex']
for f, v in [(1, 10.0), (8, 16.0), (16, 9.0), (26, 5.5), (40, 3.0), (56, 1.5), (72, 0.6), (96, 0.0)]:
    vortex.field.strength = v
    vortex.keyframe_insert(data_path='field.strength', frame=f)

turb = bpy.data.objects['SnowTurb']
for f, v in [(1, 1.8), (96, 0.9), (200, 0.3), (480, 0.3)]:
    turb.field.strength = v
    turb.keyframe_insert(data_path='field.strength', frame=f)

# =============================== lighthouse beam sweep (4 revolutions, linear) ===============================
pivot = bpy.data.objects['BeamPivot']
prefs.edit.keyframe_new_interpolation_type = 'LINEAR'
pivot.rotation_euler[2] = 0.0
pivot.keyframe_insert(data_path='rotation_euler', index=2, frame=1)
pivot.rotation_euler[2] = 4.0 * 2.0 * math.pi
pivot.keyframe_insert(data_path='rotation_euler', index=2, frame=480)
prefs.edit.keyframe_new_interpolation_type = 'BEZIER'

# =============================== radio-mast beacon blink ===============================
blink = bpy.data.materials['BlinkRed']
nt = blink.node_tree
em = next(n for n in nt.nodes if n.type == 'EMISSION')
dp = f'nodes["{em.name}"].inputs[1].default_value'
for f in range(48, 481, 48):
    em.inputs['Strength'].default_value = 0.0
    nt.keyframe_insert(data_path=dp, frame=f - 2)
    em.inputs['Strength'].default_value = 16.0
    nt.keyframe_insert(data_path=dp, frame=f)
    em.inputs['Strength'].default_value = 0.0
    nt.keyframe_insert(data_path=dp, frame=f + 4)

SC.frame_set(1)

result = {
    'ok': True,
    'camera': cam.name,
    'shake_keys': len(SHX) + len(SHY) + len(SHZ),
    'beam_rev': 4,
    'blink_count': len([f for f in range(48, 481, 48)]),
}
