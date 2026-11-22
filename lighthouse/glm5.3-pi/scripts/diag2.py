import bpy, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image

SC = bpy.context.scene
OUTDIR = '/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi/preview'
SC.render.resolution_x = 640; SC.render.resolution_y = 360
SC.cycles.samples = 16; SC.cycles.use_denoising = False
bpy.data.objects['GlassGlobe'].hide_render = True
em = bpy.data.objects['SnowEmitter']
psmod = next(m for m in em.modifiers if m.type == 'PARTICLE_SYSTEM')

pts = {'terrain_center': (0, 0.05, 0.42), 'terrain_front': (0.15, -0.10, 0.42),
       'terrain_left': (-0.15, 0.10, 0.43), 'harbor_ice': (0.14, -0.16, 0.417)}

def sample(path):
    im = Image.open(path).convert('RGB')
    out = {}
    for name, xyz in pts.items():
        co = world_to_camera_view(SC, SC.camera, Vector(xyz))
        px = (int(co.x * im.width), int((1.0 - co.y) * im.height))
        out[name] = im.getpixel(px)
    return out

SC.frame_set(480)
res = {}
for state in (True, False):
    psmod.show_render = state
    p = os.path.join(OUTDIR, f'ab_{int(state)}.png')
    SC.render.filepath = p
    bpy.ops.render.render(write_still=True)
    res['particles_on' if state else 'particles_off'] = sample(p)
print('AB_RESULT', res)
bpy.data.objects['GlassGlobe'].hide_render = False
