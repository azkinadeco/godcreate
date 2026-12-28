"""Data isi aset karakter (READ-ONLY) -> work/survei/<id>.json + .png. argumen: id path"""
import bpy,sys,os,json,re,math
from mathutils import Vector
i,p=sys.argv[-2:]; O=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work/survei'))+'/'
e=p.lower().rsplit('.',1)[1]
if e=='blend': bpy.ops.wm.open_mainfile(filepath=p,load_ui=False,use_scripts=False)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if e=='fbx': bpy.ops.import_scene.fbx(filepath=p)
    elif e=='obj': bpy.ops.wm.obj_import(filepath=p)
    else: bpy.ops.import_scene.gltf(filepath=p)
for a in bpy.data.armatures: a.pose_position='REST'
bpy.context.view_layer.update(); S=bpy.context.scene; L=[]; A=[]
for o in S.objects:
    if o.type!='MESH' or not o.data.polygons: continue
    me=o.data; bb=[o.matrix_world@Vector(c) for c in o.bound_box]; lo=[min(b[k] for b in bb) for k in range(3)]; hi=[max(b[k] for b in bb) for k in range(3)]
    im=sorted({n.image.name for m in me.materials if m and m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image})
    L.append(dict(n=o.name,f=len(me.polygons),hide=o.hide_render,lo=[round(x,2) for x in lo],hi=[round(x,2) for x in hi],mats=[m.name if m else None for m in me.materials],img=im[:8],uv=len(me.uv_layers)))
    if not o.hide_render and not re.search('wgt|^cs_|plane|floor|ground',o.name,re.I): A.append((lo,hi))
json.dump(L,open(O+i+'.json','w'))
if A:
    lo=[min(a[0][k] for a in A) for k in range(3)]; hi=[max(a[1][k] for a in A) for k in range(3)]; c=[(x+y)/2 for x,y in zip(lo,hi)]; H=max(hi[2]-lo[2],(hi[0]-lo[0]))
    cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=H*1.05; cd.clip_end=1e5; cam=bpy.data.objects.new('c',cd); S.collection.objects.link(cam); cam.location=(c[0]-H*.6,c[1]-H*3,c[2]+H*.2); cam.rotation_euler=(Vector(c)-cam.location).to_track_quat('-Z','Y').to_euler(); S.camera=cam
    S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='STUDIO'; S.display.shading.color_type='TEXTURE'; S.render.resolution_x=S.render.resolution_y=420; S.render.resolution_percentage=100; S.render.film_transparent=False; S.render.use_compositing=False; S.render.use_sequencer=False; S.render.image_settings.file_format='PNG'; S.render.filepath=O+i+'.png'; bpy.ops.render.render(write_still=True)
print('SURVEI',i,len(L))
