import bpy, time, sys
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 480
sc.render.resolution_y = 270
sc.render.resolution_percentage = 100
bpy.ops.mesh.primitive_cube_add(size=2, location=(0,0,0))
bpy.ops.object.light_add(type='AREA', location=(0,-4,5))
bpy.context.object.data.energy = 800
bpy.context.object.data.size = 5
bpy.ops.object.camera_add(location=(0,-9,3))
cam = bpy.context.object
cam.rotation_euler = (1.2, 0, 0)
sc.camera = cam
sc.world.color = (0.02,0.02,0.04)
t=time.time()
sc.render.filepath = '/tmp/blender_mcp_eevee_test.png'
bpy.ops.render.render(write_still=True)
print('RENDER_TIME', round(time.time()-t,2))
