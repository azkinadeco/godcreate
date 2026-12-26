"""Baca karakter statis (READ-ONLY) -> work/src_<id>.npz (koordinat dunia, meter) + tekstur rambut. argumen: id path"""
import bpy, sys, os, json, numpy as np
i,path=sys.argv[-2:]; W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work/')
bpy.ops.wm.open_mainfile(filepath=path,load_ui=False,use_scripts=False)
for a in bpy.data.armatures: a.pose_position='REST'
bpy.context.view_layer.update(); D={}; info={}
for o in bpy.context.scene.objects:
    if o.type!='MESH' or len(o.data.vertices)<300 or o.name.startswith(('WGT','cs_','GZM')): continue
    n=o.name.strip().lower(); me=o.data
    if not any(k in n for k in('body','hair','eye','lash','brow','ear','rambut','bang','kulit','face','head')): info[o.name]=[len(me.vertices),'-']; continue
    c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); M=np.array(o.matrix_world); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t); lt=np.empty(len(t),int); me.loop_triangles.foreach_get('loops',lt)
    D[n+'|co']=c.astype('f4'); D[n+'|tri']=t.reshape(-1,3); D[n+'|mi']=np.array([x.material_index for x in me.loop_triangles],'i2')
    if me.uv_layers:
        u=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',u); D[n+'|uv']=u.reshape(-1,2)[lt].astype('f4')
    info[o.name]=[len(me.vertices),len(me.loop_triangles),[m.name for m in me.materials if m]]
    if 'hair' in n or 'bang' in n:
        for m in me.materials:
            if not(m and m.use_nodes): continue
            for x in m.node_tree.nodes:
                if x.type=='TEX_IMAGE' and x.image and x.image.size[0]:
                    f=f'{W}tex/src_{i}__{x.image.name}'.replace(' ','_'); 
                    try:
                        if x.image.packed_file: open(f+'.bin','wb').write(x.image.packed_file.data)
                        info.setdefault('tex',[]).append([o.name,m.name,x.image.name,[l.to_socket.name for l in x.outputs[0].links]])
                    except Exception as e: print('TEXERR',e)
np.savez(W+f'src_{i}.npz',**D); json.dump(info,open(W+f'src_{i}.json','w')); print('SRC',i,json.dumps(info)[:900])
