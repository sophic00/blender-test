import bpy, os
from PIL import Image
SC = bpy.context.scene
OUTDIR = '/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi/preview'
SC.render.resolution_x = 640; SC.render.resolution_y = 360
SC.cycles.samples = 24; SC.cycles.use_denoising = False
SC.frame_set(180)

def mean_of(path):
    im = Image.open(path).convert('L')
    px = list(im.resize((80, 45)).getdata())
    return round(sum(px) / len(px), 1), round(100 * sum(1 for p in px if p > 200) / len(px), 1)

beam = bpy.data.objects['BeamCone']
spot = bpy.data.objects['BeamSpot']
glass = bpy.data.objects['GlassGlobe']

cfgs = {
    'base':        (False, False, False),
    'nospot':      (False, True,  False),
    'nobeam':      (True,  False, False),
    'noglass':     (False, False, True),
    'noglass_spot':(False, True,  True),
}
for name, (hb, hs, hg) in cfgs.items():
    beam.hide_render = hb; spot.hide_render = hs; glass.hide_render = hg
    p = os.path.join(OUTDIR, f'iso_{name}.png')
    SC.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print('ISO', name, mean_of(p))
beam.hide_render = False; spot.hide_render = False; glass.hide_render = False
