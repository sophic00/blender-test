import bpy, os, time

SC = bpy.context.scene
BASE = '/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi'
OUTDIR = os.path.join(BASE, 'preview')
os.makedirs(OUTDIR, exist_ok=True)

SC.render.resolution_x = 1280
SC.render.resolution_y = 720
SC.cycles.samples = 48
SC.cycles.use_denoising = True

atmos = bpy.data.objects['Atmosphere']
cam = SC.camera

CONFIGS = [
    ('full',        dict(atmos=True,  dof=True)),
    ('noatmos',     dict(atmos=False, dof=True)),
    ('noatmos_nodof', dict(atmos=False, dof=False)),
    ('tuned',       dict(atmos=False, dof=True, tune=True)),
]

report = []
for name, cfg in CONFIGS:
    atmos.hide_render = not cfg['atmos']
    cam.data.dof.use_dof = cfg['dof']
    if cfg.get('tune'):
        SC.cycles.volume_step_rate = 1.5
        SC.cycles.volume_max_steps = 256
        SC.cycles.transparent_max_bounces = 6
    else:
        SC.cycles.volume_step_rate = 1.0
        SC.cycles.volume_max_steps = 512
        SC.cycles.transparent_max_bounces = 8
    for f in (264, 480):
        SC.frame_set(f)
        t0 = time.time()
        SC.render.filepath = os.path.join(OUTDIR, f'bench_{name}_{f}.png')
        bpy.ops.render.render(write_still=True)
        report.append((name, f, round(time.time() - t0, 1)))

# restore
atmos.hide_render = False
cam.data.dof.use_dof = True
print('BENCH_DONE', report)
