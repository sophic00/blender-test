import bpy, os
SC = bpy.context.scene
OUTDIR = '/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi/preview'
SC.render.resolution_x = 1280; SC.render.resolution_y = 720
SC.cycles.samples = 48; SC.cycles.use_denoising = True
for f in (1, 96, 150, 200, 225, 245, 264, 480):
    SC.frame_set(f)
    SC.render.filepath = os.path.join(OUTDIR, f'v9_{f:04d}.png')
    bpy.ops.render.render(write_still=True)
print('BENCH11_DONE')
