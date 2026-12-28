"""Baca dua sampel pria (READ-ONLY) -> work/pria_<1|2>.npz, meter, Z atas, wajah ke -Y. argumen: 1|2"""
import bpy, sys, os, numpy as np
i=sys.argv[-1]; S='/Users/apple/Documents/character/3d/'; R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work'))+'/'
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=S+('outfit 1/cgtrader_optimized_Male_outfit.fbx' if i=='1' else 'outfit 2/Boy2.fbx'))
for a in bpy.data.armatures: a.pose_position='REST'
bpy.context.view_layer.update(); D={}
for o in bpy.context.scene.objects:
    if o.type=='ARMATURE':
        for b in o.data.bones: D['tulang|'+b.name]=np.array([o.matrix_world@b.head_local,o.matrix_world@b.tail_local],'f4')
    if o.type!='MESH': continue
    me=o.data; n=o.name.strip().lower().replace(' ','_'); c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); M=np.array(o.matrix_world); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    if i=='2': c=np.stack([c[:,1],-c[:,0],c[:,2]],1)*1.8
    me.calc_loop_triangles(); T=me.loop_triangles; t=np.empty(len(T)*3,int); T.foreach_get('vertices',t); lt=np.empty(len(T)*3,int); T.foreach_get('loops',lt); u=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',u)
    D[n+'|co']=c.astype('f4'); D[n+'|tri']=t.reshape(-1,3).astype('i4'); D[n+'|uv']=u.reshape(-1,2)[lt].astype('f4'); print('PRIA',n,c.shape,len(T),c.min(0).round(3),c.max(0).round(3))
if i=='2':  # versi ringan untuk baju & rambut
    m=o.modifiers.new('d','DECIMATE'); m.ratio=.055; m.delimit={'UV'}; me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); T=me.loop_triangles; c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]; c=np.stack([c[:,1],-c[:,0],c[:,2]],1)*1.8
    t=np.empty(len(T)*3,int); T.foreach_get('vertices',t); lt=np.empty(len(T)*3,int); T.foreach_get('loops',lt); u=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',u); D['ringan|co']=c.astype('f4'); D['ringan|tri']=t.reshape(-1,3).astype('i4'); D['ringan|uv']=u.reshape(-1,2)[lt].astype('f4'); print('PRIA ringan',len(T))
np.savez(R+f'pria_{i}.npz',**D)
