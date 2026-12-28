"""Buka hasil ekspor (glb/blend) di Blender -> gambar. argumen: file png"""
import bpy,sys,os
from mathutils import Vector
f,o=sys.argv[-2:]; bpy.ops.wm.read_factory_settings(use_empty=True)
(bpy.ops.wm.open_mainfile if f.endswith('.blend') else bpy.ops.import_scene.gltf)(filepath=f); S=bpy.context.scene
M=[x for x in S.objects if x.type=='MESH' and x.vertex_groups]; A=[x for x in S.objects if x.type=='ARMATURE']; B=[x.matrix_world@Vector(c) for x in M for c in x.bound_box]; lo=[min(b[k] for b in B) for k in range(3)]; hi=[max(b[k] for b in B) for k in range(3)]
print('CEK',os.path.basename(f),'mesh',len(M),'tulang',len(A[0].data.bones) if A else 0,'segitiga',sum(len(x.data.polygons) for x in M),'lebar %.2f tinggi %.2f lantai %.3f'%(hi[0]-lo[0],hi[2]-lo[2],lo[2]),'tekstur',sum(1 for i in bpy.data.images if i.size[0]),'morph',sum(len(x.data.shape_keys.key_blocks)-1 for x in M if x.data.shape_keys))
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.8,.8,.82,1); W.node_tree.nodes['Background'].inputs[1].default_value=.8
L=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); L.data.energy=2.2; L.rotation_euler=(.9,0,.4); S.collection.objects.link(L); c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=2.1*max(1,(hi[2]-lo[2])/1.9); K=bpy.data.objects.new('c',c); S.collection.objects.link(K); K.location=(0,-6,(lo[2]+hi[2])/2); K.rotation_euler=(1.5708,0,0); S.camera=K
S.render.engine='BLENDER_EEVEE'; S.eevee.taa_render_samples=8; S.render.resolution_x=S.render.resolution_y=640; S.view_settings.view_transform='Standard'; S.render.filepath=o; S.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
