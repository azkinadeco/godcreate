"""Ekstrak garmen, tubuh, tulang, dan tekstur dari karakter statis (READ-ONLY) -> work/outfit_<id>.npz/json + work/tex/"""
import bpy, sys, os, json, re, shutil, numpy as np

R = '/Users/apple/Documents/character/3d/'
SRC = {
    'rainy':   (R + 'blender/Rainy/Rainny 4.0.blend', ['body', 'L_eyes', 'R_eyes', 'lashes', 'shirt', 'pant']),
    'fallout': (R + 'new 3D/Fallout ranger/fallout ranger4.0+.blend', ['body', 'eyes', 'eyelashes', 'Overcoat', 'jean']),
    'seori':   (R + 'blender/mage girl/seori blender 4.0+ .blend', ['head', 'eyes', 'eyelashes', 'coat', 'coatout']),
    'tachy':   (R + 'blender/Tachy/Tachy 4.0+.blend', ['body', 'eyes', 'eyelashes', 'dress', 'shirt']),
}
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../work')) + '/'
os.makedirs(W + 'tex', exist_ok=True)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(SRC.keys())
for cid in args:
    path, keep_names = SRC[cid]
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False, use_scripts=False)
    for a in bpy.data.armatures:
        a.pose_position = 'REST'
    bpy.context.view_layer.update()

    D = {}
    info = {'objects': {}, 'bones': {}, 'tex': {}}
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name not in keep_names:
            continue
        me = o.data
        n = len(me.vertices)
        M = np.array(o.matrix_world)
        c = np.empty(n * 3)
        me.vertices.foreach_get('co', c)
        c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        me.calc_loop_triangles()
        t = np.empty(len(me.loop_triangles) * 3, int)
        me.loop_triangles.foreach_get('vertices', t)
        lt = np.empty(len(t), int)
        me.loop_triangles.foreach_get('loops', lt)
        key = o.name.strip().lower()
        D[key + '|co'] = c.astype('f4')
        D[key + '|tri'] = t.reshape(-1, 3)
        D[key + '|mi'] = np.array([x.material_index for x in me.loop_triangles], 'i2')
        if me.uv_layers:
            u = np.empty(len(me.loops) * 2)
            me.uv_layers[0].data.foreach_get('uv', u)
            D[key + '|uv'] = u.reshape(-1, 2)[lt].astype('f4')
        names = [g.name for g in o.vertex_groups]
        if names:
            w = np.zeros((n, len(names)), 'f4')
            for v in me.vertices:
                for g in v.groups:
                    if g.group < len(names):
                        w[v.index, g.group] = g.weight
            D[key + '|w'] = w
        mats = [m.name if m else None for m in me.materials]
        info['objects'][key] = dict(n=n, tris=len(me.loop_triangles), vg=names, mats=mats)

        # Ekspor tekstur warna & normal untuk garmen
        if key not in ('body', 'head', 'eyes', 'l_eyes', 'r_eyes', 'lashes', 'eyelashes'):
            for m in me.materials:
                if not (m and m.use_nodes):
                    continue
                mn = re.sub(r'[^A-Za-z0-9_]', '_', m.name)
                best = {}
                for x in m.node_tree.nodes:
                    if x.type == 'TEX_IMAGE' and x.image and x.image.size[0] and x.outputs[0].links:
                        sk = x.outputs[0].links[0].to_socket.name
                        ch = {'Base Color': 'color', 'Alpha': 'alpha', 'Color': 'normal'}.get(sk)
                        if not ch:
                            continue
                        if ch == 'normal' and ('detail' in x.image.name.lower() or 'normal' not in x.image.name.lower() or x.image.size[0] < 512):
                            continue
                        if ch not in best or x.image.size[0] > best[ch].size[0]:
                            best[ch] = x.image
                for ch, im in best.items():
                    out_name = f'outfit_{cid}__{mn}__{ch}'
                    if im.packed_file:
                        open(W + f'tex/{out_name}.bin', 'wb').write(im.packed_file.data)
                    else:
                        src_p = bpy.path.abspath(im.filepath)
                        if os.path.exists(src_p) and src_p.lower().endswith('.png'):
                            shutil.copy2(src_p, W + f'tex/{out_name}.png')
                        else:
                            im.file_format = 'PNG'
                            im.save(filepath=W + f'tex/{out_name}.png')
                    info['tex'].setdefault(mn, []).append(ch)

    for a in bpy.data.objects:
        if a.type == 'ARMATURE':
            for b in a.data.bones:
                info['bones'][b.name] = [
                    list(a.matrix_world @ b.head_local),
                    list(a.matrix_world @ b.tail_local),
                    b.parent.name if b.parent else None,
                ]
            break

    np.savez(W + f'outfit_{cid}.npz', **D)
    json.dump(info, open(W + f'outfit_{cid}.json', 'w'))
    print('OUTFIT_EXTRACT', cid, 'objs', list(info['objects'].keys()), 'bones', len(info['bones']), 'tex', info['tex'])
