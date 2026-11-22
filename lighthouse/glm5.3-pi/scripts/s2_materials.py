import bpy

# ---------------------------------------------------------------
# Materials: frosted glass, brushed brass, wet wood, snow, ice...
# Blender 5.2 Principled socket names are resolved dynamically.
# ---------------------------------------------------------------

def make_mat(name, clear=True):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    if clear:
        nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (900, 300)
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.location = (500, 300)
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return m, nt, out, bsdf

def set_in(bsdf, cands, value):
    for c in cands:
        s = bsdf.inputs.get(c)
        if s is not None:
            try:
                s.default_value = value
                return c
            except Exception:
                pass
    return None

def add_bump(nt, bsdf, scale=(4, 4, 4), strength=0.15, noise_scale=5.0, detail=4.0, rough=0.0):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = noise_scale
    nz.inputs['Detail'].default_value = detail
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    bmp = nt.nodes.new('ShaderNodeBump')
    bmp.inputs['Strength'].default_value = strength
    nt.links.new(nz.outputs['Fac'], bmp.inputs['Height'])
    nt.links.new(bmp.outputs['Normal'], bsdf.inputs['Normal'])
    return nz

def make_emission(name, color, strength):
    m, nt, out, _ = make_mat(name)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = (*color, 1.0)
    em.inputs[1].default_value = strength
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m

# socket-name report for sanity check
_probe, _pnt, _po, _pbsdf = make_mat('__probe__')
SOCKETS = [i.name for i in _pbsdf.inputs]
bpy.data.materials.remove(_probe)

# ---------------- frosted vintage glass ----------------
m, nt, out, b = make_mat('FrostedGlass')
set_in(b, ['Base Color'], (0.86, 0.94, 0.98, 1.0))
set_in(b, ['Roughness'], 0.08)
set_in(b, ['Transmission Weight', 'Transmission'], 1.0)
set_in(b, ['Transmission Roughness'], 0.16)
set_in(b, ['IOR'], 1.45)
set_in(b, ['Specular IOR Level', 'Specular'], 0.6)

# ---------------- brushed brass ----------------
m, nt, out, b = make_mat('Brass')
set_in(b, ['Base Color'], (0.78, 0.52, 0.22, 1.0))
set_in(b, ['Metallic'], 1.0)
set_in(b, ['Roughness'], 0.33)
set_in(b, ['Anisotropic'], 0.55)
set_in(b, ['Coat Weight', 'Clearcoat'], 0.25)
set_in(b, ['Coat Roughness', 'Clearcoat Roughness'], 0.2)
add_bump(nt, b, scale=(55, 55, 55), strength=0.10, noise_scale=1.0, detail=2.0)

# darker, patinated brass for the plaque
m, nt, out, b = make_mat('BrassDark')
set_in(b, ['Base Color'], (0.52, 0.35, 0.15, 1.0))
set_in(b, ['Metallic'], 1.0)
set_in(b, ['Roughness'], 0.45)
set_in(b, ['Coat Weight', 'Clearcoat'], 0.1)

# ---------------- wet dark wood (desk) ----------------
m, nt, out, b = make_mat('WetWood')
set_in(b, ['Base Color'], (0.045, 0.027, 0.016, 1.0))
set_in(b, ['Roughness'], 0.35)
set_in(b, ['Coat Weight', 'Clearcoat'], 1.0)          # wet sheen
set_in(b, ['Coat Roughness', 'Clearcoat Roughness'], 0.09)
nz = add_bump(nt, b, scale=(2.0, 26.0, 26.0), strength=0.35, noise_scale=1.4, detail=5.0)
# subtle plank-line darkening
rmp = nt.nodes.new('ShaderNodeValToRGB')
rmp.color_ramp.elements[0].position = 0.42
rmp.color_ramp.elements[0].color = (0, 0, 0, 1)
rmp.color_ramp.elements[1].position = 0.56
rmp.color_ramp.elements[1].color = (1, 1, 1, 1)
nt.links.new(nz.outputs['Fac'], rmp.inputs['Fac'])
mix = nt.nodes.new('ShaderNodeMix')
mix.data_type = 'RGBA'
mix.inputs['Factor'].default_value = 0.25
mix.inputs['A'].default_value = (0, 0, 0, 1)
nt.links.new(rmp.outputs['Color'], mix.inputs['B'])
base_socket = set_in(b, ['Base Color'], (0.045, 0.027, 0.016, 1.0))
nt.links.new(mix.outputs['Result_Color'] if 'Result_Color' in mix.outputs else mix.outputs[2], b.inputs[base_socket])

# ---------------- snow ----------------
m, nt, out, b = make_mat('Snow')
set_in(b, ['Base Color'], (0.94, 0.96, 1.0, 1.0))
set_in(b, ['Roughness'], 0.55)
set_in(b, ['Specular IOR Level', 'Specular'], 0.30)
add_bump(nt, b, scale=(7, 7, 7), strength=0.09, noise_scale=9.0, detail=6.0)

# trodden path snow (slightly dirty)
m, nt, out, b = make_mat('PathSnow')
set_in(b, ['Base Color'], (0.62, 0.63, 0.68, 1.0))
set_in(b, ['Roughness'], 0.65)
set_in(b, ['Specular IOR Level', 'Specular'], 0.25)

# ---------------- harbor ice (mirror-glossy + cracks) ----------------
m, nt, out, b = make_mat('Ice')
set_in(b, ['Base Color'], (0.62, 0.76, 0.86, 1.0))
set_in(b, ['Roughness'], 0.045)
set_in(b, ['Specular IOR Level', 'Specular'], 0.8)
set_in(b, ['Coat Weight', 'Clearcoat'], 0.6)
set_in(b, ['Coat Roughness', 'Clearcoat Roughness'], 0.05)
tc = nt.nodes.new('ShaderNodeTexCoord')
vo = nt.nodes.new('ShaderNodeTexVoronoi')
vo.inputs['Scale'].default_value = 14.0
nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
rmp = nt.nodes.new('ShaderNodeValToRGB')
rmp.color_ramp.elements[0].position = 0.02
rmp.color_ramp.elements[0].color = (0.1, 0.1, 0.1, 1)
rmp.color_ramp.elements[1].position = 0.16
rmp.color_ramp.elements[1].color = (1, 1, 1, 1)
nt.links.new(vo.outputs['Distance'], rmp.inputs['Fac'])
bmp = nt.nodes.new('ShaderNodeBump')
bmp.inputs['Strength'].default_value = 0.18
nt.links.new(rmp.outputs['Color'], bmp.inputs['Height'])
nt.links.new(bmp.outputs['Normal'], b.inputs['Normal'])

# ---------------- hut planks ----------------
m, nt, out, b = make_mat('Planks')
set_in(b, ['Base Color'], (0.11, 0.065, 0.038, 1.0))
set_in(b, ['Roughness'], 0.7)
add_bump(nt, b, scale=(0.8, 5.0, 5.0), strength=0.25, noise_scale=2.5, detail=4.0)

# ---------------- paints ----------------
m, nt, out, b = make_mat('RedPaint')
set_in(b, ['Base Color'], (0.40, 0.018, 0.02, 1.0))
set_in(b, ['Roughness'], 0.38)
set_in(b, ['Coat Weight', 'Clearcoat'], 0.3)
set_in(b, ['Coat Roughness', 'Clearcoat Roughness'], 0.25)

m, nt, out, b = make_mat('WhitePaint')
set_in(b, ['Base Color'], (0.86, 0.87, 0.90, 1.0))
set_in(b, ['Roughness'], 0.42)

m, nt, out, b = make_mat('Rock')
set_in(b, ['Base Color'], (0.07, 0.068, 0.065, 1.0))
set_in(b, ['Roughness'], 0.9)
add_bump(nt, b, scale=(5, 5, 5), strength=0.35, noise_scale=4.0, detail=7.0)

# ---------------- desk lamp ----------------
m, nt, out, b = make_mat('ShadeGreen')
set_in(b, ['Base Color'], (0.015, 0.09, 0.05, 1.0))
set_in(b, ['Roughness'], 0.28)
set_in(b, ['Coat Weight', 'Clearcoat'], 0.8)
set_in(b, ['Coat Roughness', 'Clearcoat Roughness'], 0.12)

make_emission('WindowGlow', (1.0, 0.55, 0.26), 5.0)
make_emission('LampGlow', (1.0, 0.75, 0.45), 9.0)
make_emission('ShadeGlow', (1.0, 0.60, 0.30), 7.0)
make_emission('BlinkRed', (1.0, 0.08, 0.04), 0.0)

# ---------------- light-beam volume ----------------
m, nt, out, b = make_mat('BeamMat')
surf = nt.nodes.new('ShaderNodeBsdfTransparent')
nt.links.new(surf.outputs[0], out.inputs['Surface'])
tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tc.outputs['Object'], sep.inputs[0])
mr = nt.nodes.new('ShaderNodeMapRange')
mr.inputs['From Min'].default_value = 0.0
mr.inputs['From Max'].default_value = 0.40
mr.inputs['To Min'].default_value = 1.7
mr.inputs['To Max'].default_value = 0.0
nt.links.new(sep.outputs['X'], mr.inputs['Value'])
rmp = nt.nodes.new('ShaderNodeValToRGB')
rmp.color_ramp.interpolation = 'EASE'
rmp.color_ramp.elements[0].position = 0.05
rmp.color_ramp.elements[0].color = (0, 0, 0, 1)
rmp.color_ramp.elements[1].position = 0.85
rmp.color_ramp.elements[1].color = (1, 1, 1, 1)
nt.links.new(mr.outputs['Result Color'] if 'Result Color' in mr.outputs else mr.outputs[0], rmp.inputs['Fac'])
vol = nt.nodes.new('ShaderNodeVolumePrincipled')
vol.inputs['Color'].default_value = (0.95, 0.97, 1.0, 1.0)
vol.inputs['Emission Color'].default_value = (1.0, 0.82, 0.55, 1.0)
set_in(vol, ['Emission Strength'], 0.55)
nt.links.new(rmp.outputs['Color'], vol.inputs['Density'])
nt.links.new(vol.outputs[0], out.inputs['Volume'])

# ---------------- faint arctic atmosphere inside the globe ----------------
m, nt, out, b = make_mat('AtmosMat')
surf = nt.nodes.new('ShaderNodeBsdfTransparent')
nt.links.new(surf.outputs[0], out.inputs['Surface'])
vol = nt.nodes.new('ShaderNodeVolumePrincipled')
vol.inputs['Color'].default_value = (0.72, 0.84, 0.96, 1.0)
set_in(vol, ['Density'], 0.03)
nt.links.new(vol.outputs[0], out.inputs['Volume'])

# ---------------- tiny boat ----------------
m, nt, out, b = make_mat('BoatWood')
set_in(b, ['Base Color'], (0.07, 0.04, 0.022, 1.0))
set_in(b, ['Roughness'], 0.55)
set_in(b, ['Coat Weight', 'Clearcoat'], 0.5)

result = {
    'ok': True,
    'materials': sorted(mm.name for mm in bpy.data.materials if not mm.name.startswith('__')),
    'principled_inputs': SOCKETS,
}
