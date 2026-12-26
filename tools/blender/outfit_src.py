"""Baca SEMUA garmen karakter statis (READ-ONLY) -> work/fit_<id>.npz + tekstur work/fittex/. argumen: id path"""
import bpy, sys, os, json, re, numpy as np
i,path=sys.argv[-2:]; R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work'))+'/'; os.makedirs(R+'fittex',exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=path,load_ui=False,use_scripts=False)
for a in bpy.data.armatures: a.pose_position='REST'
bpy.context.view_layer.update(); D={}; J={}
SKIP=re.compile(r'hair|teeth|tongue|lash|brow|mouth|sword|shield|pussy|suzanne|wgt|^cs_|gzm|plane|weapon|gun|eye',re.I)
for o in bpy.context.scene.objects:
    if o.type!='MESH' or len(o.data.vertices)<150 or SKIP.search(o.name) or o.hide_render: continue
    me=o.data; n=o.name.strip().lower().replace(' ','_'); c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); M=np.array(o.matrix_world); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t); lt=np.empty(len(t),int); me.loop_triangles.foreach_get('loops',lt)
    D[n+'|co']=c.astype('f4'); D[n+'|tri']=t.reshape(-1,3).astype('i4'); D[n+'|mi']=np.array([x.material_index for x in me.loop_triangles],'i2')
    if me.uv_layers: u=np.empty(len(me.loops)*2); me.uv_layers.active.data.foreach_get('uv',u); D[n+'|uv']=u.reshape(-1,2)[lt].astype('f4')
    mats=[]
    for m in me.materials:
        e={}
        if m and m.use_nodes:
            for x in m.node_tree.nodes:
                if x.type!='TEX_IMAGE' or not x.image: continue
                l=x.image.name.lower(); ch='normal' if 'norm' in l else 'alpha' if ('alpha' in l or 'opacity' in l) and 'base' not in l else 'color' if any(s in l for s in('base','diff','color','albedo')) else None
                if not ch: continue
                p=bpy.path.abspath(x.image.filepath); d=x.image.packed_file.data if x.image.packed_file else open(p,'rb').read() if os.path.exists(p) else None
                if d: f=f'{i}__{re.sub("[^A-Za-z0-9]","_",m.name)}__{ch}.bin'; open(R+'fittex/'+f,'wb').write(d); e[ch]=f
        mats.append(e)
    J[n]=dict(v=len(c),t=len(t)//3,mats=mats)
np.savez(R+f'fit_{i}.npz',**D); json.dump(J,open(R+f'fit_{i}.json','w')); print('FIT',i,{k:(v['t'],[list(m) for m in v['mats']]) for k,v in J.items()})
