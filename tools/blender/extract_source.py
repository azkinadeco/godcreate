"""Tahap 1: baca aset sumber (READ-ONLY) -> work/<nama>.npz + work/<nama>.blend
Jalankan: Blender -b --factory-startup --disable-autoexec -P extract_source.py -- grace|wild|diana"""
import bpy, sys, os, json, numpy as np
R='/Users/apple/Documents/character/3d/'
SRC={'grace':R+'new 3D/new blendeer/Fbx/Grace.fbx','wild':R+'new 3D/wild/Wild Wink Blender.Fbx','diana':R+'blender/Diana.blend','rh10':os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work/rh/10/RH010.Fbx'),'rh13':os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work/rh/13/RH013.Fbx')}
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work/')
who=sys.argv[-1]
# Hanya bentuk tubuh umum. Morph anatomi eksplisit sengaja tidak diekstrak.
BODY='FBMHeavy FBMThin FBMEmaciated FBMVoluptuous FBMPearFigure FBMBodyTone FBMFitnessSize FBMBodybuilderSize PBMBreastsSize PBMBreastsSmall PBMBreastsGone PBMBreastsNatural CTRLBreastsNatural PBMBreastsDiameter PBMBreastsCleavage PBMWaistWidth PBMHipSize PBMGlutesSize PBMThighsSize PBMCalvesSize PBMShouldersSize PBMNeckSize PBMUpperArmsSize PBMForearmsSize PBMStomachDepth PBMLoveHandles PBMRibcageSize PBMHandsThickness'.split()
if who=='diana': bpy.ops.wm.open_mainfile(filepath=SRC[who],load_ui=False,use_scripts=False)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=SRC[who],use_anim=False)
for a in bpy.data.armatures: a.pose_position='REST'
bpy.context.view_layer.update()
D={}; info={}
for o in bpy.data.objects:
    if o.type!='MESH' or (who=='diana' and o.name!='Body'): continue
    me=o.data; n=len(me.vertices); M=np.array(o.matrix_world)
    kb=me.shape_keys.key_blocks if me.shape_keys else None
    co=np.empty(n*3); (kb[0].data if kb else me.vertices).foreach_get('co',co); co=co.reshape(-1,3)
    D[o.name+'|co']=(co@M[:3,:3].T+M[:3,3]).astype('f4')
    me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t); D[o.name+'|tri']=t.reshape(-1,3)
    names=[g.name for g in o.vertex_groups]; w=np.zeros((n,max(1,len(names))),'f4')
    for v in me.vertices:
        for g in v.groups:
            if g.group<len(names): w[v.index,g.group]=g.weight
    D[o.name+'|w']=w
    info[o.name]=dict(n=n,vg=names,mats=[m.name if m else None for m in me.materials],scale=list(o.scale))
    for k in (kb[1:] if kb else []):
        if who=='diana' and k.name not in BODY: continue
        a=np.empty(n*3); k.data.foreach_get('co',a); D[o.name+'|k|'+k.name]=((a.reshape(-1,3)-co)@M[:3,:3].T).astype('f4')
bones={}
for a in bpy.data.objects:
    if a.type=='ARMATURE' and (who!='diana' or a.name=='Diana Rig'):
        info['arm_scale']=list(a.matrix_world.to_scale())
        for b in a.data.bones: bones[b.name]=[list(a.matrix_world@b.head_local),list(a.matrix_world@b.tail_local),b.parent.name if b.parent else None]
info['bones']=bones
info['images']=[[i.name,list(i.size),bpy.path.abspath(i.filepath),bool(i.packed_file)] for i in bpy.data.images if i.source=='FILE']
info['mattex']={m.name:[[n.image.name,[l.to_socket.name for l in n.outputs[0].links]] for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] for m in bpy.data.materials if m.use_nodes}
np.savez(W+who+'.npz',**D); json.dump(info,open(W+who+'.json','w'))
if who!='diana': bpy.ops.wm.save_as_mainfile(filepath=W+who+'.blend')
print('EXTRACT',who,len(D),'bones',len(bones))
