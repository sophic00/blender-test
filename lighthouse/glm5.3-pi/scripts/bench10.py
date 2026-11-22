import bpy, os
SC = bpy.context.scene
OUTDIR = '/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi/preview'
SC.render.resolution_x = 1280; SC.render.resolution_y = 720
SC.cycles.samples = 48; SC.cycles.use_denoising = True
for f in (120, 150, 180, 200, 220, 264):
    SC.frame_set(f)
    SC.render.filepath = os.path.join(OUTDIR, f'v8_{f:04d}.png')
    bpy.ops.render.render(write_still=True)
print('BENCH10_DONE')
