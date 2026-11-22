import bpy

cp = bpy.context.preferences.addons['cycles'].preferences
chosen = None
for dtype in ('OPTIX', 'CUDA'):
    try:
        cp.compute_device_type = dtype
        try:
            cp.get_devices()
        except Exception:
            pass
        devs = getattr(cp, 'devices', [])
        picked = [d for d in devs if d.type == dtype]
        for d in devs:
            try:
                d.use = (d.type == dtype)
            except Exception:
                pass
        if picked:
            chosen = (dtype, [d.name for d in picked])
            break
    except Exception as e:
        print('SETUP_FAIL', dtype, e)

bpy.context.scene.cycles.device = 'GPU'
try:
    bpy.context.scene.cycles.denoiser = 'OPTIX'
except Exception:
    pass
try:
    bpy.ops.wm.save_userpref()
except Exception as e:
    print('save_userpref unavailable in background:', e)

print('GPU_SETUP_CHOSEN', chosen)
print('SCENE_DEVICE', bpy.context.scene.cycles.device)
