import bpy, os, time

SC = bpy.context.scene
BASE = '/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi'
OUTDIR = os.path.join(BASE, 'preview')
os.makedirs(OUTDIR, exist_ok=True)

SC.render.resolution_x = 960
SC.render.resolution_y = 540
SC.cycles.samples = 40
SC.cycles.use_denoising = True

FRAMES = [1, 60, 150, 220, 264, 480]
report = []
for f in FRAMES:
    SC.frame_set(f)
    t0 = time.time()
    SC.render.filepath = os.path.join(OUTDIR, f'prev_{f:04d}.png')
    bpy.ops.render.render(write_still=True)
    report.append((f, round(time.time() - t0, 1)))

print('PREVIEW_DONE', report)
