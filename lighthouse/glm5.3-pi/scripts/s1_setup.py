import bpy

sc = bpy.context.scene

# --- purge default objects ---
for name in ("Cube", "Light", "Camera"):
    ob = bpy.data.objects.get(name)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)

# --- timeline: 20 s at 24 fps ---
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 480

# --- miniature-world gravity: dreamy snowfall ---
sc.gravity = (0.0, 0.0, -1.8)

# --- engine ---
sc.render.engine = 'CYCLES'

# --- dark night world ---
w = sc.world
w.use_nodes = True
nt = w.node_tree
bg = next((n for n in nt.nodes if n.type == 'BACKGROUND'), None)
if bg is None:
    bg = nt.nodes.new('ShaderNodeBackground')
    out = next((n for n in nt.nodes if n.type == 'OUTPUT_WORLD'), None)
    if out is None:
        out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(bg.outputs[0], out.inputs[0])
bg.inputs[0].default_value = (0.004, 0.006, 0.011, 1.0)
bg.inputs[1].default_value = 1.0

# --- color management: AgX with a punchy look ---
vs = sc.view_settings
try:
    vs.view_transform = 'AgX'
except Exception:
    pass
for look in ('AgX - Medium High Contrast', 'AgX - Base'):
    try:
        vs.look = look
        break
    except Exception:
        continue

# --- collections ---
if 'Outpost' not in bpy.data.collections:
    col = bpy.data.collections.new('Outpost')
    sc.collection.children.link(col)

result = {
    'ok': True,
    'objects': [o.name for o in sc.objects],
    'look': vs.look,
    'transform': vs.view_transform,
    'fps': sc.render.fps,
    'gravity': tuple(sc.gravity),
}
