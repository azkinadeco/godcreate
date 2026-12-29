"""Tahap 3 (Blender): work/build.npz + work/{wild,grace}.blend -> public/assets/{base,item_*}.glb, morphs.bin/json, work/tex/*.png
Setiap mesh membawa atribut _vid = indeks vertex asli, supaya runtime bisa menerapkan morph."""
import bpy, bmesh, json, os, struct, numpy as np
from mathutils import Vector, kdtree
P=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/'; OUT=P+'public/assets/'
Z0=np.load(P+'work/build.npz'); Z1=dict(np.load(P+'work/faces.npz')); Z1.update(np.load(P+'work/pria.npz')); Z1.update(np.load(P+'work/rambut2.npz'))
class _Z:
    files=Z0.files+list(Z1)
    def __getitem__(s,k): return Z0[k] if k in Z0.files else Z1[k]
Z=_Z(); B='CC_Base_Body'
bpy.ops.wm.open_mainfile(filepath=P+'work/wild.blend',load_ui=False)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); arm.name='Rig'; arm.data.pose_position='REST'; arm.animation_data_clear()
grace=['CC_Base_Hair','CC_Base_Cloth','CC_Base_Shoes_Left','CC_Base_Shoes_Right']
O={'wild:'+o.name:o for o in bpy.data.objects if o.type=='MESH'}
with bpy.data.libraries.load(P+'work/grace.blend') as (a,b): b.objects=list(grace)
for n,o in zip(grace,b.objects): bpy.context.scene.collection.objects.link(o); O['grace:'+n]=o
sel=lambda *os_:([x.select_set(False) for x in bpy.data.objects],[x.select_set(True) for x in os_],setattr(bpy.context.view_layer,'objects',setattr) if 0 else None,setattr(bpy.context.view_layer.objects,'active',os_[0]))
sel(arm); arm.data.pose_position='POSE'; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
for pb in arm.pose.bones: pb.matrix_basis.identity()
def rig(o):
    o.parent=None; o.modifiers.clear(); o.matrix_world.identity(); o.location=(0,0,0); o.rotation_euler=(0,0,0); o.scale=(1,1,1); o.delta_scale=(1,1,1)
    o.parent=arm; o.matrix_parent_inverse.identity(); m=o.modifiers.new('Armature','ARMATURE'); m.object=arm
def setco(o,co):
    if o.data.shape_keys: o.shape_key_clear()
    o.data.vertices.foreach_set('co',np.asarray(co,'f4').ravel())
def vid(o):
    a=o.data.attributes.new('_vid','FLOAT','POINT'); a.data.foreach_set('value',np.arange(len(o.data.vertices),dtype='f4'))
keep={}
for k,o in O.items():
    if 'geo|'+k not in Z.files: bpy.data.objects.remove(o); continue
    setco(o,Z['geo|'+k]); rig(o); o.data.use_auto_smooth=False; o.data.free_normals_split() if hasattr(o.data,'free_normals_split') else None
    for p in o.data.polygons: p.use_smooth=True
    o.name=k.replace(':','_'); o.data.name=o.name; vid(o); keep[k]=o
body=keep['wild:'+B]; co=np.array(Z['geo|wild:'+B],float)
# ---------- pakaian dalam dasar (selalu dipakai)
kd=kdtree.KDTree(len(co)); [kd.insert(c,i) for i,c in enumerate(co)]; kd.balance()
armg={g.index for g in body.vertex_groups if any(s in g.name for s in('Upperarm','Forearm','Hand','Finger','Thumb','Index','Mid','Ring','Pinky','Clavicle'))}
follow={}
def under(name,cuts,color):
    o=body.copy(); o.data=body.data.copy(); o.name=name; o.data.name=name; bpy.context.scene.collection.objects.link(o)
    bm=bmesh.new(); bm.from_mesh(o.data); dl=bm.verts.layers.deform.active
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if sum(w for g,w in v[dl].items() if g in armg)>.55 or v.co.z>1.6 or v.co.z<.6],context='VERTS')
    for c,n in cuts: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=c,plane_no=n,clear_outer=True)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0003); bm.normal_update()
    for _ in range(14):  # tepi ketiak hasil potongan bobot lengan bergerigi: haluskan sepanjang tepinya
        nb={v:[e.other_vert(v).co.copy() for e in v.link_edges if e.is_boundary] for v in bm.verts if v.is_boundary}
        for v,c in nb.items():
            if len(c)==2: v.co=v.co*.5+(c[0]+c[1])*.25
    inner=[v for v in bm.verts if not v.is_boundary]
    for _ in range(6): bmesh.ops.smooth_vert(bm,verts=inner,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.normal_update()
    base=[v.co.copy() for v in bm.verts]
    for v,c in zip(bm.verts,base):
        q,i,d=kd.find(c); n=body.data.vertices[i].normal; h=(c-q).dot(n); v.co=c+n*(max(0,-h)+.0028)
    bm.to_mesh(o.data); bm.free()
    m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=color
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index=0; p.use_smooth=True
    a=o.data.attributes['_vid']; a.data.foreach_set('value',np.arange(len(o.data.vertices),dtype='f4'))
    ii=[];ww=[]
    for v in o.data.vertices:
        r=kd.find_n(v.co,8); w=np.array([1/(x[2]+.004)**2 for x in r]); ii.append([x[1] for x in r]); ww.append(w/w.sum())
    follow[name]=(np.array(ii),np.array(ww)); return o
body.data.update()
top=under('under_top',[((0,0,1.218),(0,0,-1)),((0,0,1.415),(0,0,1)),((.118,0,1.40),(1,0,.35)),((-.118,0,1.40),(-1,0,.35))],(.05,.05,.06,1))
sh=under('under_short',[((0,0,.915),(0,0,-1)),((0,0,1.10),(0,0,1))],(.05,.05,.06,1))
suit=under('under_suit',[((0,0,.925),(0,0,-1)),((0,0,1.415),(0,0,1)),((.118,0,1.40),(1,0,.35)),((-.118,0,1.40),(-1,0,.35)),((.10,0,.985),(1,0,-1)),((-.10,0,.985),(-1,0,-1))],(.05,.05,.06,1))
print('UNDER',len(top.data.vertices),len(sh.data.vertices))
# ---------- ekspresi (GPU morph)
body.shape_key_add(name='Basis')
for k in Z.files:
    if k.startswith('expr|'): s=body.shape_key_add(name=k[5:],from_mix=False); s.data.foreach_set('co',(co+Z[k]).astype('f4').ravel())
# ---------- tekstur
os.makedirs(P+'work/tex',exist_ok=True)
def dump(im,name):
    if im.size[0]: open(P+f'work/tex/{name}.bin','wb').write(im.packed_file.data) if im.packed_file else im.save(filepath=P+f'work/tex/{name}.png')
used={}
for k,o in keep.items():
    src=k.split(':')[0]
    for m in o.data.materials:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and n.outputs[0].links:
                sk=n.outputs[0].links[0].to_socket.name; ch={'Base Color':'color','Alpha':'alpha','Color':'normal'}.get(sk)
                if ch: dump(n.image,f'{src}__{m.name.replace(":","_")}__{ch}'); used.setdefault(k,{}).setdefault(m.name,[]).append(ch)
with bpy.data.libraries.load(P+'work/grace.blend') as (a,b): b.materials=[m for m in a.materials if m.startswith(('Std_Skin','Std_Eye','Std_Nails'))]
for m in b.materials:
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE' and n.image and n.outputs[0].links and n.outputs[0].links[0].to_socket.name=='Base Color': dump(n.image,f'grace__{m.name.split(".")[0]}__color')
for m in bpy.data.materials:
    if m.use_nodes:
        for n in list(m.node_tree.nodes):
            if n.type in('TEX_IMAGE','NORMAL_MAP'): m.node_tree.nodes.remove(n)
        m.name=m.name.replace(':','_')
# ---------- ekspor
def exp(name,objs,morph=False):
    for x in bpy.data.objects: x.hide_set(False); x.hide_viewport=False
    sel(arm,*objs); bpy.ops.export_scene.gltf(filepath=OUT+name+'.glb',export_format='GLB',use_selection=True,export_yup=True,export_skins=True,export_animations=False,export_morph=morph,export_morph_normal=False,export_attributes=True,export_apply=False,export_colors=False,export_normals=True,export_tangents=False)
g=lambda *n:[keep[x] for x in n]
exp('base',g(*['wild:'+x for x in(B,'CC_Base_Eye','CC_Base_EyeOcclusion','CC_Base_TearLine','CC_Base_Teeth','CC_Base_Tongue')])+[top,sh,suit],True)
ITEMS={'hair_bun':['wild:Hair_Base','wild:Real_Hair','wild:Bun'],'hair_bang':['wild:Bang'],'hair_braid':['grace:CC_Base_Hair'],'brow_angled':['wild:Female_Angled'],
 'dress_leather':['grace:CC_Base_Cloth'],'top_camisole':['wild:Spaghetti_strap_Top'],'pants':['wild:Pants'],'skirt_wrap':['wild:Dress'],'belt':['wild:Strip'],'boots_thigh':['grace:CC_Base_Shoes_Left','grace:CC_Base_Shoes_Right'],'heels':['wild:High_heels']}
for n,l in ITEMS.items(): exp('item_'+n,g(*l))
# ---------- rambut dari karakter lain: decimate, bobot kepala/dada, peta ikut kulit
from mathutils import Vector as V_
from mathutils.bvhtree import BVHTree
BVH=BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices],[tuple(p.vertices) for p in body.data.polygons])
LIMIT=22500
for k in [k for k in Z.files if k.startswith('hair|')]:
    i=k[5:]; co_=Z[k]; t=Z['hairtri|'+i]; me=bpy.data.meshes.new('hair_'+i); me.from_pydata(co_.tolist(),[],t.tolist())
    uv=me.uv_layers.new(name='UV'); uv.data.foreach_set('uv',Z['hairuv|'+i].reshape(-1,2).ravel()); mi_=Z['hairmi|'+i]
    for q in range(int(mi_.max())+1): me.materials.append(bpy.data.materials.new(f'hair_{i}_{q}'))
    me.polygons.foreach_set('material_index',mi_.astype('i4')); me.polygons.foreach_set('use_smooth',[True]*len(t)); me.update()
    o=bpy.data.objects.new('hair_'+i,me); bpy.context.scene.collection.objects.link(o)
    if len(t)>LIMIT:
        m=o.modifiers.new('d','DECIMATE'); m.ratio=LIMIT/len(t); m.delimit={'UV'}; sel(o); bpy.ops.object.modifier_apply(modifier='d')
    if i=='sigma':  # geser helai depan mata kiri (+X) agar tidak menutup mata
        for v in o.data.vertices:
            if 0.005<v.co.x<0.07 and v.co.y<-0.055 and 1.48<v.co.z<1.71:
                w_=max(0,min(1,(1.71-v.co.z)/.10))*max(0,min(1,(v.co.z-1.48)/.08))*max(0,min(1,(0.07-v.co.x)/.035))
                v.co.x+=0.036*w_
    for v in o.data.vertices:  # rambut di dada/punggung digeser lurus ke depan/belakang supaya lewat di LUAR baju (x,z tetap, jadi helai tidak rusak)
        a=min(1,max(0,(1.47-v.co.z)/.07))
        if a<=0: continue
        f_=BVH.ray_cast(V_((v.co.x,-1,v.co.z)),V_((0,1,0)))[0]; k_=BVH.ray_cast(V_((v.co.x,1,v.co.z)),V_((0,-1,0)))[0]
        if f_ is None or k_ is None: continue
        if v.co.y<f_.y+.75*(k_.y-f_.y): v.co.y+=(min(v.co.y,f_.y-.046)-v.co.y)*a
        else: v.co.y+=(max(v.co.y,k_.y+.030)-v.co.y)*a
    vh,vc=o.vertex_groups.new(name='CC_Base_Head'),o.vertex_groups.new(name='CC_Base_Spine02'); ii=[];ww=[]
    for v in o.data.vertices:
        a=min(1,max(0,(v.co.z-1.38)/.14)); a=a*a*(3-2*a); vh.add([v.index],a,'REPLACE') if a>0 else None; vc.add([v.index],1-a,'REPLACE') if a<1 else None
        r=kd.find_n(v.co,10); w=np.array([1/(x[2]+.006)**2 for x in r]); ii.append([x[1] for x in r]); ww.append(w/w.sum())
    follow['hair_'+i]=(np.array(ii),np.array(ww)); rig(o); vid(o); exp('item_hair_'+i,[o]); print('UNDER rambut',i,len(o.data.polygons))
# ---------- outfit hasil tools/fit_outfits.py (jangan kembali ke cara nearest-point: mesh robek)
ZO=dict(np.load(P+'work/outfits_rapat.npz')); OM=json.load(open(P+'work/outfits_fit.json')); ZO.update(np.load(P+'work/outfits_pria.npz')); OM['items'].update(json.load(open(P+'work/outfits_pria.json'))['items']); FIT={}; FMETA={}
for it,mt in OM['items'].items():
    objs=[]; tot=sum(len(ZO[p['name']+'|tri']) for p in mt['parts']); lim=6000 if it[:3] in('bh_','cd_') else 9000 if it=='bottom_lipit' else 16000 if it in('set_renang','set_pesta','set_button','set_puff','set_cycling','set_elegan','set_uniform') else 25000 if it=='set_freya' else 27000 if it.startswith('set_') else 18000 if it in('shoes_ranger','shoes_sneaker','shoes_rainy','shoes_jinx') else 5000 if it[:4] in('legs','hat_','acc_') else 9000
    for p in mt['parts']:
        n=p['name']; nm=n.replace('-','_'); t=ZO[n+'|tri']; mi_=ZO[n+'|mi']; me=bpy.data.meshes.new(nm); me.from_pydata(ZO[n+'|co'].tolist(),[],t.tolist())
        uv=me.uv_layers.new(name='UV'); uv.data.foreach_set('uv',ZO[n+'|uv'].reshape(-1,2).ravel())
        for q,e in enumerate(p['mats'] or [{}]): me.materials.append(bpy.data.materials.new(f'{nm}_m{q}')); FIT[f'{nm}_m{q}']=e
        me.polygons.foreach_set('material_index',np.minimum(mi_,len(me.materials)-1).astype('i4')); me.polygons.foreach_set('use_smooth',[True]*len(t)); me.update()
        o=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(o); gs=[o.vertex_groups.new(name=x) for x in OM['vg']]
        for v,(bi,bw_) in enumerate(zip(ZO[n+'|bi'].tolist(),ZO[n+'|bw'].tolist())):
            for x,y in zip(bi,bw_):
                if y>.004: gs[x].add([v],y,'REPLACE')
        pas=n+'|fi' in ZO  # item pria: peta ikut-kulit sudah dihitung di tools/pria.py, jangan diubah
        if tot>lim and not pas: m=o.modifiers.new('d','DECIMATE'); m.ratio=lim/tot; m.use_symmetry=False; sel(o); bpy.ops.object.modifier_apply(modifier='d')
        ii=[];ww=[]
        if pas: ii,ww=ZO[n+'|fi'],ZO[n+'|fw']
        else:
         for v in o.data.vertices: r=kd.find_n(v.co,40)[::4]; w=np.array([1/(x[2]+.006)**2 for x in r]); ii.append([x[1] for x in r]); ww.append(w/w.sum())
        follow[nm]=(np.array(ii),np.array(ww)); rig(o); vid(o); objs.append(o)
    exp('item_'+it,objs); FMETA[it]=dict(foot=float(ZO['foot|'+it]) if 'foot|'+it in ZO else mt['foot']); print('OUTFIT',it,sum(len(o.data.polygons) for o in objs))
json.dump(FIT,open(P+'work/fit_tex.json','w'))
# ---------- morphs.bin (sparse, int16)
buf=bytearray(); J={'fit':{k:{c:'fit_'+v[c][:-4] for c in('color','normal') if c in v}|{'alpha':'alpha' in v or bool(v.get('alpha_in_color')),'rgb':v.get('rgb',[.8,.8,.8])} for k,v in FIT.items()},'fitMeta':FMETA,'keys':{},'follow':{},'items':ITEMS,'materials':{k.replace(':','_'):v for k,v in used.items()}}
def put(a):
    while len(buf)%4: buf.append(0)
    o=len(buf); buf.extend(a.tobytes()); return o
for k in Z.files:
    if k.startswith('cus|'):
        _,key,o=k.split('|'); d=Z[k]; i=np.where(np.abs(d).max(1)>2e-5)[0]
        if not len(i): continue
        s=float(np.abs(d).max())/32767; y=np.stack([d[i,0],d[i,2],-d[i,1]],1)  # Z-up -> Y-up
        J['keys'].setdefault(key,{})['wild_'+o]=dict(n=len(i),idx=put(i.astype('<u2')),d=put(np.round(y/s).astype('<i2')),s=s)
def fol(n,ii,ww): J['follow'][n]=dict(n=ii.shape[0],k=ii.shape[1],idx=put(ii.astype('<u2')),w=put(np.round(ww*65535).astype('<u2')))
for k in Z.files:
    if k.endswith('|fi'): fol(k[:-3].replace(':','_'),Z[k],Z[k[:-3]+'|fw'])
for n,(a,b) in follow.items(): fol(n,a,b)
J['landmarks']=json.load(open(P+'work/landmarks.json'))['landmarks']
open(OUT+'morphs.bin','wb').write(buf); json.dump(J,open(OUT+'morphs.json','w'))
print('ASSEMBLED',len(buf)/1e6,'MB')
