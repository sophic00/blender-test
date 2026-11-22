import bpy, os, time
SC = bpy.context.scene
BASE = '/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi'
OUTDIR = os.path.join(BASE, 'preview')
SC.render.resolution_x = 1280
SC.render.resolution_y = 720
SC.cycles.samples = 48
SC.cycles.use_denoising = True
report = []
for f in (264, 480, 1, 220):
    SC.frame_set(f)
    t0 = time.time()
    SC.render.filepath = os.path.join(OUTDIR, f'fix_{f:04d}.png')
    bpy.ops.render.render(write_still=True)
    report.append((f, round(time.time()-t0,1)))
print('BENCH2_DONE', report)
