"""Seperti outfit_src.py, untuk fbx/glb/blend campuran. argumen: id path regexGarmen regexBadan. -> work/fit_<id>.npz/.json + work/fittex/"""
import bpy,sys,os,json,re,numpy as np
i,path,gar,bod=sys.argv[-4:]; R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work'))+'/'; e=path.lower().rsplit('.',1)[1]
if e=='blend': bpy.ops.wm.open_mainfile(filepath=path,load_ui=False,use_scripts=False)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); (bpy.ops.import_scene.fbx if e=='fbx' else bpy.ops.import_scene.gltf)(filepath=path)
if e=='blend':
    for a in bpy.data.armatures: a.pose_position='REST'
for o in bpy.context.scene.objects:
    for m in getattr(o,'modifiers',[]):
        if m.type=='SUBSURF': m.show_viewport=False
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); D={}; J={}
def chan(m):
    e={}; pb=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m.use_nodes else None
    def up(sock,d=0):
        if d>6: return None
        for l in sock.links:
            n=l.from_node
            if n.type=='TEX_IMAGE' and n.image: return n.image
            for s in n.inputs:
                r=up(s,d+1)
                if r: return r
    if pb:
        for ch,s in(('color','Base Color'),('normal','Normal'),('alpha','Alpha')):
            im=up(pb.inputs[s]); 
            if im: e[ch]=im
        if 'alpha' in e and e.get('color')==e['alpha']: e['alpha_in_color']=True; del e['alpha']
        c=pb.inputs['Base Color'].default_value; e['rgb']=[round(float(x),4) for x in c[:3]]
    else: e['rgb']=[round(float(x),4) for x in m.diffuse_color[:3]]
    if 'color' not in e and m.use_nodes:
        c=[n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and not re.search('norm|rough|metal|spec|alpha|opac|ao|height',n.image.name,re.I)]
        if c: e['color']=c[0]
    return e
for o in bpy.context.scene.objects:
    if o.type!='MESH' or len(o.data.vertices)<60 or not(re.search(gar,o.name,re.I) or re.search(bod,o.name,re.I)): continue
    ob=o.evaluated_get(dg); me=ob.to_mesh(); n=re.sub('[^a-z0-9_]','_',o.name.strip().lower()); c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); M=np.array(o.matrix_world); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t); lt=np.empty(len(t),int); me.loop_triangles.foreach_get('loops',lt)
    D[n+'|co']=c.astype('f4'); D[n+'|tri']=t.reshape(-1,3).astype('i4'); D[n+'|mi']=np.array([x.material_index for x in me.loop_triangles],'i2'); u=np.zeros(len(me.loops)*2)
    if me.uv_layers: me.uv_layers.active.data.foreach_get('uv',u)
    D[n+'|uv']=u.reshape(-1,2)[lt].astype('f4'); mats=[]
    for sl in o.material_slots:
        m=sl.material; x={}
        if m:
            for ch,im in chan(m).items():
                if ch in('rgb','alpha_in_color'): x[ch]=im; continue
                f=f'{i}__{re.sub("[^A-Za-z0-9]","_",m.name)}__{ch}'
                try:
                    p=bpy.path.abspath(im.filepath); d=im.packed_file.data if im.packed_file else open(p,'rb').read()
                    open(R+'fittex/'+f+'.bin','wb').write(d); x[ch]=f+'.bin'
                except Exception as q: x.setdefault('hilang',[]).append(im.name)
            x['mat']=m.name
        mats.append(x)
    J[n]=dict(v=len(c),t=len(t)//3,mats=mats); ob.to_mesh_clear()
np.savez(R+f'fit_{i}.npz',**D); json.dump(J,open(R+f'fit_{i}.json','w')); print('FIT',i,{k:(v['t'],[{a:(b if a!='rgb' else b) for a,b in m.items() if a in('rgb','hilang','mat')}|{'ch':[a for a in m if a in('color','normal','alpha')]} for m in v['mats']]) for k,v in J.items()})
