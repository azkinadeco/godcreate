"""GLB hasil ekspor game -> .blend (tekstur dikemas di dalam file). argumen: masuk.glb keluar.blend"""
import bpy,sys
i,o=sys.argv[-2:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=i)
for a in bpy.data.objects:
    if a.type=='ARMATURE': a.name='Rangka'; a.show_in_front=True
for x in list(bpy.data.objects):
    if x.type=='MESH' and not x.vertex_groups and x.name.startswith('Icosphere'): bpy.data.objects.remove(x)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=o,compress=True); print('BLEND',len(bpy.data.objects))
