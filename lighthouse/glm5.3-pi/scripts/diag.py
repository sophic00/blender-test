import bpy, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image

SC = bpy.context.scene
OUT = '/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi/preview/diag_0480.png'
SC.frame_set(480)
SC.render.resolution_x = 1280; SC.render.resolution_y = 720
SC.cycles.samples = 32; SC.cycles.use_denoising = False
bpy.data.objects['GlassGlobe'].hide_render = True
SC.render.filepath = OUT
bpy.ops.render.render(write_still=True)
bpy.data.objects['GlassGlobe'].hide_render = False

cam = SC.camera
im = Image.open(OUT).convert('RGB')

pts = {
    'terrain_center': (0, 0.05, 0.42),
    'terrain_front':  (0.15, -0.10, 0.42),
    'lodge_wall':     (0.03, 0.13, 0.455),
    'lighthouse_mid': (-0.24, -0.13, 0.60),
    'lamp':           (-0.24, -0.13, 0.80),
    'ice':            (0.14, -0.16, 0.416),
    'deck_wood':      (1.0, -0.9, 0.0),
    'brass_base':     (0.30, -0.30, 0.05),
    'plinth':         (0.33, 0.0, 0.41),
}
for name, xyz in pts.items():
    co = world_to_camera_view(SC, cam, Vector(xyz))
    px = (int(co.x * im.width), int((1.0 - co.y) * im.height))
    if 0 <= px[0] < im.width and 0 <= px[1] < im.height and co.z > 0:
        print(f'{name:16s} uv=({co.x:.2f},{co.y:.2f}) px={px} rgb={im.getpixel(px)}')
    else:
        print(f'{name:16s} uv=({co.x:.2f},{co.y:.2f}) OFFSCREEN')
