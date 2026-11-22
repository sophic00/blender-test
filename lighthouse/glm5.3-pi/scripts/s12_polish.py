import bpy
from mathutils import Vector

SC = bpy.context.scene

# ---------------- 1) BeamMat: fade density near the glass (world-space mask) ----------------
bm = bpy.data.materials['BeamMat']
nt = bm.node_tree
nodes = {n.type: n for n in nt.nodes}
rmp = next(n for n in nt.nodes if n.type == 'VALTORGB')
geo = nt.nodes.new('ShaderNodeNewGeometry')
geo.location = (-800, -300)
vsub = nt.nodes.new('ShaderNodeVectorMath')
vsub.operation = 'SUBTRACT'
vsub.inputs[1].default_value = (0.0, 0.0, 0.66)      # globe center
nt.links.new(geo.outputs['Position'], vsub.inputs[0])
vlen = nt.nodes.new('ShaderNodeVectorMath')
vlen.operation = 'LENGTH'
nt.links.new(vsub.outputs[0], vlen.inputs[0])
mrm = nt.nodes.new('ShaderNodeMapRange')
mrm.location = (-600, -300)
mrm.inputs['From Min'].default_value = 0.42
mrm.inputs['From Max'].default_value = 0.485
mrm.inputs['To Min'].default_value = 1.0
mrm.inputs['To Max'].default_value = 0.0
nt.links.new(vlen.outputs[1], mrm.inputs['Value'])
mmul = nt.nodes.new('ShaderNodeMath')
mmul.operation = 'MULTIPLY'
mmul.location = (-400, -100)
nt.links.new(rmp.outputs['Color'], mmul.inputs[0])
nt.links.new(mrm.outputs['Result Color'] if 'Result Color' in mrm.outputs else mrm.outputs[0], mmul.inputs[1])
vol = next(n for n in nt.nodes if n.type == 'PRINCIPLED_VOLUME')
nt.links.new(mmul.outputs[0], vol.inputs['Density'])
vol.inputs['Emission Strength'].default_value = 1.8
mr = next(n for n in nt.nodes if n.type == 'MAP_RANGE')
mr.inputs['To Min'].default_value = 3.5

# ---------------- 2) dive target: keep the lighthouse in frame during approach ----------------
target = bpy.data.objects['CamTarget']
for f, loc in ((150, (-0.15, -0.08, 0.75)), (220, (-0.24, -0.13, 0.79))):
    target.location = loc
    target.keyframe_insert(data_path='location', frame=f)

# ---------------- 3) chunkier, dreamier flakes ----------------
for p in bpy.data.particles:
    if p.name.startswith('Snowfall'):
        p.particle_size = 0.010
        p.size_random = 0.6

# ---------------- 4) stripe contrast ----------------
for mname, col in (('WhitePaint', (0.92, 0.93, 0.95, 1.0)), ('RedPaint', (0.34, 0.012, 0.015, 1.0))):
    m = bpy.data.materials[mname]
    pb = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    pb.inputs['Base Color'].default_value = col

# ---------------- 5) desk lamp glow reads warmer ----------------
m = bpy.data.materials['ShadeGlow']
em = next(n for n in m.node_tree.nodes if n.type == 'EMISSION')
em.inputs['Strength'].default_value = 14.0

# ---------------- 6) sampling plan for the final render ----------------
cy = SC.cycles
cy.samples = 64
try:
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.02
except Exception:
    pass

bpy.ops.wm.save_as_mainfile(filepath='/home/vaibhav/work/blender-test/lighthouse/glm5.3-pi/arctic_outpost_globe.blend')

result = {
    'ok': True,
    'samples': cy.samples,
    'beam_masked': True,
}
