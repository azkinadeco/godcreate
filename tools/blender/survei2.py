"""Lihat isi satu aset: objek, ukuran, segitiga, bahan -> gambar depan+samping+belakang. argumen: file keluar.jpg"""
import bpy,sys,math
from mathutils import Vector
f,o=sys.argv[-2:]; e=f.lower().rsplit('.',1)[1]
if e=='blend': bpy.ops.wm.open_mainfile(filepath=f,load_ui=False,use_scripts=False)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if e=='obj': bpy.ops.wm.obj_import(filepath=f)
    elif e=='fbx': bpy.ops.import_scene.fbx(filepath=f)
    else: bpy.ops.import_scene.gltf(filepath=f)
S=bpy.context.scene; M=[x for x in S.objects if x.type=='MESH' and len(x.data.vertices)>3]
for x in S.objects:
    if x not in M: x.hide_render=True
    for m in x.modifiers:
        if m.type=='SUBSURF': m.show_render=False
B=[]
for x in M:
    b=[x.matrix_world@Vector(c) for c in x.bound_box]; B+=b; lo=[min(q[k] for q in b) for k in range(3)]; hi=[max(q[k] for q in b) for k in range(3)]
    print('OBJ',x.name[:40],'v',len(x.data.vertices),'f',len(x.data.polygons),[round(v,2) for v in lo+hi],[m.name[:24] if m else None for m in x.data.materials][:12],'arm' if x.find_armature() else '')
lo=Vector([min(q[k] for q in B) for k in range(3)]); hi=Vector([max(q[k] for q in B) for k in range(3)]); c=(lo+hi)/2; r=max(hi-lo)
S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='STUDIO'; S.display.shading.color_type='TEXTURE'; S.display.shading.show_cavity=True; S.render.film_transparent=False
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=r*1.08; cd.clip_end=r*50; cd.clip_start=r*.01; C=bpy.data.objects.new('c',cd); S.collection.objects.link(C); S.camera=C; S.render.resolution_x=S.render.resolution_y=360; S.render.resolution_percentage=100; S.render.image_settings.file_format='JPEG'
for i,(d,rt) in enumerate((((0,-1,0),(math.pi/2,0,0)),((1,0,0),(math.pi/2,0,math.pi/2)),((0,1,0),(math.pi/2,0,math.pi)))):
    C.location=c+Vector(d)*r*3; C.rotation_euler=rt; S.render.filepath=o+f'_{i}.jpg'; bpy.ops.render.render(write_still=True)
