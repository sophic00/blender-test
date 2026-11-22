# Force GPU (OptiX, CUDA fallback) rendering before CLI animation render.
import bpy

try:
    SC = bpy.context.scene
    SC.render.engine = 'CYCLES'
    SC.cycles.device = 'GPU'

    p = bpy.context.preferences.addons['cycles'].preferences
    chosen = None
    for dt in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
        try:
            p.compute_device_type = dt
            p.get_devices()
            gpus = [d for d in p.devices if d.type == dt]
            if gpus:
                for d in p.devices:
                    d.use = d in gpus
                chosen = dt
                break
        except Exception:
            continue

    vl = SC.view_layers[0]
    try:
        vl.cycles.use_denoising = True
        if chosen == 'OPTIX':
            vl.cycles.denoiser = 'OPTIX'
    except Exception:
        pass

    print('GPU_SETUP_OK compute=%s devices=%s' % (
        chosen, [d.name for d in p.devices if d.use]))
except Exception as e:
    print('GPU_SETUP_FAIL', e)
