"""Baca rambut + kepala karakter lain (HANYA BACA) -> work/rb_<id>.npz (meter dunia) + tekstur work/hairtex/<id>__q<n>__{color,alpha}.bin. argumen: id berkas regexObjekRambut regexBahanRambut regexKepala"""
import bpy,sys,os,json,re,numpy as np
i,path,ro,rm,rk=sys.argv[-5:]; R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work'))+'/'; e=path.lower().rsplit('.',1)[1]
if e=='blend': bpy.ops.wm.open_mainfile(filepath=path,load_ui=False,use_scripts=False)
else: bpy.ops.wm.read_factory_settings(use_empty=True); (bpy.ops.import_scene.fbx if e=='fbx' else bpy.ops.import_scene.gltf)(filepath=path)
for a in bpy.data.armatures: a.pose_position='REST'
for o in bpy.context.scene.objects:
    for m in getattr(o,'modifiers',[]):
        if m.type=='SUBSURF': m.show_viewport=False
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); H=[];K=[];E=[];mats=[]
def up(s,d=0):
    if d>8: return None
    for l in s.links:
        n=l.from_node
        if n.type=='TEX_IMAGE' and n.image: return n.image
        for x in n.inputs:
            r=up(x,d+1)
            if r: return r
for o in bpy.context.scene.objects:
    if o.type!='MESH' or 'pussy' in o.name.lower(): continue
    if re.search(r'(^|_)eyes?$',o.name.strip(),re.I):
        me=o.evaluated_get(dg).to_mesh(); c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); M=np.array(o.matrix_world); E.append(c.reshape(-1,3)@M[:3,:3].T+M[:3,3])
    h=bool(re.search(ro,o.name,re.I)); k=bool(re.search(rk,o.name,re.I))
    if not h and not k: continue
    me=o.evaluated_get(dg).to_mesh(); c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); M=np.array(o.matrix_world); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]; me.calc_loop_triangles(); T=me.loop_triangles; t=np.empty(len(T)*3,int); T.foreach_get('vertices',t); t=t.reshape(-1,3); lt=np.empty(len(T)*3,int); T.foreach_get('loops',lt); mi=np.array([x.material_index for x in T]); u=np.zeros(len(me.loops)*2)
    if me.uv_layers: me.uv_layers.active.data.foreach_get('uv',u)
    u=u.reshape(-1,2)[lt].reshape(-1,3,2); nm=[s.material.name if s.material else '' for s in o.material_slots] or ['']
    for q,n in enumerate(nm):
        s=mi==q
        if not s.any(): continue
        if h and re.search(rm,n,re.I):
            im={}; m=o.material_slots[q].material if o.material_slots else None
            if m and m.use_nodes:
                pb=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
                if pb: im={'color':up(pb.inputs['Base Color']),'alpha':up(pb.inputs['Alpha'])}
                L=[x.image for x in m.node_tree.nodes if x.type=='TEX_IMAGE' and x.image]
                im['color']=im.get('color') or next((x for x in L if re.search('diff|color|_d\\b|base|albedo',x.name,re.I)),None) or next((x for x in L if not re.search('norm|nml|rough|spec|matcap',x.name,re.I)),None); im['alpha']=im.get('alpha') or next((x for x in L if re.search('alpha|opac',x.name,re.I)),None)
            z=len(mats); d={}
            for ch,x in im.items():
                if not x: continue
                f=f'{i}__q{z}__{ch}.bin'; p=bpy.path.abspath(x.filepath)
                try: b=x.packed_file.data if x.packed_file else open(p,'rb').read(); open(R+'hairtex/'+f,'wb').write(b); d[ch]=f
                except Exception as er: print('TEXHILANG',x.name,p[-60:])
            mats.append(dict(m=n,o=o.name,**d)); H.append((c,t[s],u[s],z))
        elif k: K.append((c,t[s]))
def gab(L):
    C=[];Tt=[];o=0
    for c,t in L: a=np.unique(t); mp=np.full(len(c),-1); mp[a]=np.arange(len(a)); C.append(c[a]); Tt.append(mp[t]+o); o+=len(a)
    return np.vstack(C),np.vstack(Tt)
D={}; D['h|co'],D['h|tri']=gab([(c,t) for c,t,_,_ in H]); D['h|uv']=np.vstack([u for _,_,u,_ in H]).reshape(-1,2).astype('f4'); D['h|mi']=np.concatenate([np.full(len(t),z,'i2') for _,t,_,z in H])
if K: D['k|co'],D['k|tri']=gab(K)
if E: D['e|co']=np.vstack(E)
np.savez(R+f'rb_{i}.npz',**D); json.dump(mats,open(R+f'rb_{i}.json','w')); print('RAMBUT',i,len(D['h|tri']),D['h|co'].min(0).round(2),D['h|co'].max(0).round(2),'kepala',(len(D['k|co']),D['k|co'].min(0).round(2),D['k|co'].max(0).round(2)) if K else None,mats)
