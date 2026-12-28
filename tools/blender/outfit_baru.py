"""Pakaian dari character/3d/outfit (tanpa rangka) -> work/fit_<id>.npz/.json, satuan meter. argumen: id"""
import bpy,bmesh,sys,os,json,glob,numpy as np
i=sys.argv[-1]; R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work'))+'/'; O='/Users/apple/Documents/character/3d/outfit/'; X=R+'baru/'
G=lambda p:(sorted(glob.glob(p)) or [''])[0]; K=lambda p,s:{c:G(p+f) for c,f in s.items()}
s3={'color':'uniformDiffuse.png','normal':'uniformNormal.png'}; bukan=('female','lambert')
cas=lambda k,f:dict(obj=k,tex={'color':X+f'casual/Casual outfit/{f}/lp_{f}_BaseColor.png','normal':X+f'casual/Casual outfit/{f}/lp_{f}_Normal.png'})
# file, skala, bagian{nama:dict(obj=awalan objek, bukan=bahan yang dibuang, z=(min,max) pusat komponen, tex, rgb, dx=normal DirectX)}
C={'bra':(O+'Basic Bra Top/*.blend',1,{'g':dict(obj='Pattern',rgb=[.92,.92,.92])}),
'raglan':(O+'Basic Raglan T-shirt/*.blend',1,{'g':dict(obj='Pattern',rgb=[.92,.92,.92])}),
'lyq':(X+'lyq/*.obj',.001,{'g':dict(bukan=bukan,tex=K(X+'lyq/',s3))}),
'dress99':(X+'dress99/*.obj',.001,{'g':dict(bukan=bukan,tex=K(X+'dress99/',s3))}),
'cycling':(O+'Black Tank*/*.obj',.001,{'g':dict(tex=K(O+'Black Tank*/',s3))}),
'wskirt':(O+'W-Skirt*/*.obj',.01,{'g':dict(tex=K(O+'W-Skirt*/',s3))}),
'bodysuit':(O+'Bodysuit*/Bodysuit.obj',.01,{'g':dict(tex=K(X+'bodysuit/Textures/',{'color':'Bodysuit_M_Mixed_AO.png','normal':'Bodysuit_M_Normal*'}),dx=1)}),
'bskirt':(O+'Bodysuit*/Skirt.obj',.01,{'g':dict(tex=K(X+'bodysuit/Textures/',{'color':'Skirt_M_Mixed_AO.png','normal':'Skirt_M_Normal*'}),dx=1)}),
'toplong':(O+'Top & Pants/Top.obj',.01,{'g':dict(tex=K(O+'Top & Pants/Textures/',{'color':'Top_M_Mixed_AO.png','normal':'Top_M_Normal*'}),dx=1)}),
'skinny':(O+'Top & Pants/Pants.obj',.01,{'g':dict(tex=K(O+'Top & Pants/Textures/',{'color':'Pants_M_Mixed_AO.png','normal':'Pants_M_Normal*'}),dx=1)}),
'casual':(O+'Casual Outfit/outfit.obj',1,{'jaket':cas('jacket','jacket'),'atas':cas('top','top'),'celana':cas('pants','pants'),'leg':cas('leggins','leggins'),'boots':cas('boots','boots')}),
'baked':(O+'Dress (Baked)/*.fbx',1,{'g':dict(tex=K(X+'baked/dress_tmaterialbaker_textures/',{'color':'*Diffuse.png','normal':'*Normal.png'}))}),
'dungaree':(O+'Dungaree/*.blend',1,{'overall':dict(obj='dungaree.001',rgb=[.20,.30,.48]),'kemeja':dict(obj='dungaree',pas=1,rgb=[.92,.92,.92])}),
'uniform':(O+'Skirt with Uniform/*.fbx',1,{'g':dict(rgb=[.9,.9,.9])}),
'hoodie':(O+'Woman Basic Hoodie/*.obj',1,{'g':dict(rgb=[.9,.9,.9])}),
'kimono':(O+'Kimono Ling*/*.obj',1,{'g':dict(tex=K(O+'Kimono Ling*/textures/',{'color':'HOSE TOP DIFF.png','normal':'HOSE TOP NORMAL.png'}))}),
'jinx':(O+'Boots/Boots.glb',1,{'g':dict(glb=1)})}
f,sk,P=C[i]; f=G(f); e=f.rsplit('.',1)[1].lower()
if e=='blend': bpy.ops.wm.open_mainfile(filepath=f,load_ui=False,use_scripts=False)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); {'obj':bpy.ops.wm.obj_import,'fbx':bpy.ops.import_scene.fbx,'glb':bpy.ops.import_scene.gltf}[e](filepath=f)
D={}; J={}
for nm,p in P.items():
    bm=bmesh.new(); mt=[]
    for o in list(bpy.context.scene.objects):
        if o.type!='MESH' or not(o.name==p['obj'] if p.get('pas') or i=='casual' else o.name.startswith(p.get('obj',''))): continue
        me=o.data.copy(); me.transform(o.matrix_world); b=bmesh.new(); b.from_mesh(me)
        buang=[k for k,m in enumerate(o.data.materials) if m and any(q in m.name.lower() for q in p.get('bukan',()))]
        if buang: bmesh.ops.delete(b,geom=[x for x in b.faces if x.material_index in buang],context='FACES')
        if len(b.faces)<3: continue
        u=b.loops.layers.uv.active or b.loops.layers.uv.new('u'); mt+=[m.name if m else '' for m in o.data.materials]
        q=bmesh.new() if 0 else b; tmp=bpy.data.meshes.new('t'); q.to_mesh(tmp); [tmp.uv_layers.remove(l) for l in list(tmp.uv_layers) if l.name!=u.name]
        if tmp.uv_layers: tmp.uv_layers[0].name='UVMap'
        bm.from_mesh(tmp)
    bmesh.ops.scale(bm,vec=(sk,)*3,verts=bm.verts); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004)
    if 'z' in p:
        bm.verts.ensure_lookup_table(); seen=set(); hapus=[]
        for v in bm.verts:
            if v in seen: continue
            st=[v]; seen.add(v); c=[]
            while st:
                a=st.pop(); c.append(a)
                for ed in a.link_edges:
                    w=ed.other_vert(a)
                    if w not in seen: seen.add(w); st.append(w)
            z=(min(a.co.z for a in c)+max(a.co.z for a in c))/2
            if not p['z'][0]<=z<p['z'][1]: hapus+=c
        bmesh.ops.delete(bm,geom=hapus,context='VERTS')
    bmesh.ops.triangulate(bm,faces=bm.faces); me=bpy.data.meshes.new(nm); bm.to_mesh(me); o=bpy.data.objects.new('g_'+nm,me); bpy.context.scene.collection.objects.link(o)
    mx=130000 if i=='hoodie' else 36000
    if len(me.polygons)>mx: m=o.modifiers.new('d','DECIMATE'); m.ratio=mx/len(me.polygons)
    dg=bpy.context.evaluated_depsgraph_get(); me=o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); T=me.loop_triangles
    c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); t=np.empty(len(T)*3,int); T.foreach_get('vertices',t); lt=np.empty(len(T)*3,int); T.foreach_get('loops',lt); u=np.zeros(len(me.loops)*2)
    if me.uv_layers: me.uv_layers[0].data.foreach_get('uv',u)
    D[nm+'|co']=c.astype('f4'); D[nm+'|tri']=t.reshape(-1,3).astype('i4'); D[nm+'|uv']=u.reshape(-1,2)[lt].astype('f4')*(1 if 'tex' in p or 'glb' in p else 0); D[nm+'|mi']=np.zeros(len(T),'i2'); x=dict(mat=nm,rgb=p.get('rgb',[.8,.8,.8]))
    for ch,src in p.get('tex',{}).items():
        if src: x[ch]=f'{i}__{nm}__{ch}.bin'; open(R+'fittex/'+x[ch],'wb').write(open(src,'rb').read())
        else: x.setdefault('hilang',[]).append(ch)
    if p.get('dx'): x['dx']=1
    if p.get('glb'):
        for m in bpy.data.images:
            px=np.array(m.pixels[:400000]).reshape(-1,4).mean(0) if 0 else np.array(m.pixels).reshape(-1,4)[::997].mean(0); ch='normal' if px[2]>.85 and abs(px[0]-.5)<.08 else None if px[0]<.02 or px[0]>.97 else 'color' if 'color' not in x else None; print(px.round(2)); print('GAMBAR',m.name,m.size[:],ch)
            if ch and m.packed_file: x[ch]=f'{i}__{nm}__{ch}.bin'; open(R+'fittex/'+x[ch],'wb').write(m.packed_file.data)
    J[nm]=dict(v=len(c),t=len(T),mats=[x]); print('FIT',i,nm,len(T),c.min(0).round(2),c.max(0).round(2),'uv',u.min().round(2),u.max().round(2),[k for k in x if k in('color','normal','hilang')])
np.savez(R+f'fit_{i}.npz',**D); json.dump(J,open(R+f'fit_{i}.json','w'))
