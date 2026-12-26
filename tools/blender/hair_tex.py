"""Simpan tekstur rambut karakter statis (READ-ONLY) -> work/hairtex/<id>__<gambar>.png. argumen: id path"""
import bpy, sys, os
i,path=sys.argv[-2:]; W=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work/hairtex'))
bpy.ops.wm.open_mainfile(filepath=path,load_ui=False,use_scripts=False)
for m in {m for o in bpy.data.objects if o.type=='MESH' and 'hair' in o.name.lower() and 'pussy' not in o.name for m in o.data.materials if m and m.use_nodes}:
    for x in m.node_tree.nodes:
        if x.type!='TEX_IMAGE' or not x.image or 'ormal' in x.image.name or 'rough' in x.image.name.lower(): continue
        im=x.image; n=im.name.replace(' ','_').replace('/','_'); f=f'{W}/{i}__{m.name}__{n}.bin'
        p=bpy.path.abspath(im.filepath)
        d=im.packed_file.data if im.packed_file else (open(p,'rb').read() if os.path.exists(p) else None)
        if d: open(f,'wb').write(d)
        print('TEX',i,m.name,im.name,im.size[:],'OK' if d else 'HILANG '+p,[l.to_socket.name for l in x.outputs[0].links]+[l.to_socket.name for l in x.outputs[1].links])
