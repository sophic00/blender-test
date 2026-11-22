import bpy

SC = bpy.context.scene

# ---------------- output ----------------
SC.render.resolution_x = 1280
SC.render.resolution_y = 720
SC.render.resolution_percentage = 100
SC.render.image_settings.file_format = 'PNG'
SC.render.image_settings.color_mode = 'RGB'
SC.render.fps = 24
SC.frame_start, SC.frame_end = 1, 480

import os
BASE = '/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi'
SC.render.filepath = os.path.join(BASE, 'render', 'frame_####')

# ---------------- Cycles ----------------
cy = SC.cycles
cy.samples = 96
cy.use_denoising = True
try:
    cy.denoiser = 'OPTIX'
except Exception:
    try:
        cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
cy.max_bounces = 8
cy.diffuse_bounces = 3
cy.glossy_bounces = 4
cy.transmission_bounces = 4
cy.transparent_max_bounces = 8
cy.volume_bounces = 2
cy.volume_max_steps = 512
try:
    cy.use_persistent_data = True
except Exception:
    pass

# ---------------- GPU ----------------
cp = bpy.context.preferences.addons['cycles'].preferences
dev_report = {'methods': [a for a in dir(cp) if 'device' in a.lower()]}
try:
    cp.compute_device_type = 'OPTIX'
    dev_report['type'] = 'OPTIX'
except Exception as e:
    dev_report['type_err'] = str(e)
try:
    cp.get_devices()
except Exception as e:
    dev_report['get_devices'] = str(e)
devs = getattr(cp, 'devices', None)
enabled = []
if devs:
    for d in devs:
        try:
            d.use = (d.type == 'OPTIX')
            if d.use:
                enabled.append((d.type, d.name))
        except Exception:
            pass
dev_report['enabled'] = enabled
try:
    SC.cycles.device = 'GPU'
except Exception as e:
    dev_report['scene_device_err'] = str(e)

# ---------------- cleanup & save ----------------
try:
    bpy.data.orphans_purge(do_recursive=True, do_local_ids=True, do_linked_ids=False)
except Exception:
    pass

OUT = os.path.join(BASE, 'arctic_outpost_globe.blend')
bpy.ops.wm.save_as_mainfile(filepath=OUT)

result = {
    'ok': True,
    'saved': OUT,
    'devices': dev_report,
    'denoiser': cy.denoiser,
    'samples': cy.samples,
    'filepath': SC.render.filepath,
    'objects': len(bpy.data.objects),
}
