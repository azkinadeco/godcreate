"""Pisahkan data ikut-badan tiap item dari morphs.bin -> public/assets/ikut/<mesh>.bin (dimuat saat item dipakai). Jalankan setelah assemble.py. Aman diulang."""
import json,os,struct
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public','assets')+os.sep
J=json.load(open(P+'morphs.json')); B=open(P+'morphs.bin','rb').read(); g=open(P+'base.glb','rb').read(); dasar={n.get('name') for n in json.loads(g[20:20+struct.unpack('<I',g[12:16])[0]])['nodes']}
F=J['follow']
if any(f.get('sendiri') for f in F.values()): raise SystemExit('sudah dipisah')
os.makedirs(P+'ikut',exist_ok=True); [os.remove(P+'ikut/'+x) for x in os.listdir(P+'ikut') if x.endswith('.bin')]
out=bytearray()
def put(b):
    while len(out)%4: out.append(0)
    o=len(out); out.extend(b); return o
for k in J['keys'].values():
    for e in k.values(): i,d=e['idx'],e['d']; e['idx']=put(B[i:i+e['n']*2]); e['d']=put(B[d:d+e['n']*6])
for n,f in F.items():
    z=f['n']*f['k']*2; a,b=B[f['idx']:f['idx']+z],B[f['w']:f['w']+z]
    if n in dasar: f['idx']=put(a); f['w']=put(b)
    else: open(P+f'ikut/{n}.bin','wb').write(a+b); f.update(idx=0,w=z,sendiri=1)
open(P+'morphs.bin','wb').write(out); json.dump(J,open(P+'morphs.json','w')); print('morphs.bin',round(len(B)/1e6,1),'->',round(len(out)/1e6,1),'MB; item',sum('sendiri' in f for f in F.values()),'dasar',[n for n in F if n in dasar])
