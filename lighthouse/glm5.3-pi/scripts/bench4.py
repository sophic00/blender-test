import bpy, os
SC = bpy.context.scene
OUTDIR = '/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi/preview'
SC.render.resolution_x = 1280; SC.render.resolution_y = 720
SC.cycles.samples = 48; SC.cycles.use_denoising = True
glass = bpy.data.objects['GlassGlobe']
for f in (1, 480):
    SC.frame_set(f)
    glass.hide_render = True
    SC.render.filepath = os.path.join(OUTDIR, f'noglass_{f:04d}.png')
    bpy.ops.render.render(write_still=True)
    glass.hide_render = False
print('BENCH4_DONE')
