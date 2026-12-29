"""Buka proyek Style3D (.sproj) tanpa aplikasinya -> work/sproj/<id>.json (potongan kain: titik 3D, pola 2D, segitiga, bahan). Titik 3D = Draco base64, dibuka tools/sproj_draco.mjs.
argumen: id file.sproj"""
import zipfile,json,sys,subprocess,struct,os,re,numpy as np
i,f=sys.argv[1:3]; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); O='work/sproj/'; os.makedirs(O+i,exist_ok=True)
z=zipfile.ZipFile(f); J=json.loads(z.read('project.json')); D=subprocess.run(['zstd','-dc'],input=z.read('sbin0'),capture_output=True,check=True).stdout
I={o['_id']:o for a in J['_objectsArrays'] for o in a}; buf=lambda d:D[d['offset']:d['offset']+d['size']]
P=[]; K=[]
def tex(o,seen,d=0,jalur=''):
    r=[]
    if d>7 or id(o) in seen: return r
    seen.add(id(o))
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,str) and re.search(r'\.(png|jpg|jpeg)$',v,re.I): r.append((jalur+'.'+k,v))
            elif isinstance(v,int) and v in I and k not in('_id','_class','cloudInfo') and v>1000: r+=tex(I[v],seen,d+1,jalur+'.'+k)
            elif isinstance(v,(dict,list)): r+=tex(v,seen,d+1,jalur+'.'+k)
    elif isinstance(o,list):
        for v in o[:40]: r+=tex(I[v] if isinstance(v,int) and v in I and v>1000 else v,seen,d+1,jalur)
    return r
for p in [o for o in I.values() if 'mesh3D' in o]:
    a=buf(I[p['mesh3D']]['positions']['pointCloud']); g=buf(I[p['mesh2D']]['geoMesh']['geoMeshData']); sy=p.get('symmetryClothPiece')
    x=dict(id=p['_id'],nama=p['_name'],sym=sy,tipe=p['symmetryType'],fabric=p['fabric'],kosong=len(a)<9)
    if not x['kosong']:
        n=struct.unpack('<Q',g[:8])[0]; uv=np.frombuffer(g[8:8+n*12],'<f4').reshape(-1,3)[:,:2]; x['sisa']=[int(v) for v in np.frombuffer(g[8+n*12:8+n*12+40],'<u4')]; o=8+n*12
        # blok berikutnya: [jumlah u64][data]; segitiga = blok u32 berkelipatan 3 yang semua indeksnya < n
        tr=None; bl=[]
        while o+8<=len(g):
            m=struct.unpack('<Q',g[o:o+8])[0]; bl.append(m); o+=8
            if m==0: continue
            rest=len(g)-o
            if m*12<=rest:
                t=np.frombuffer(g[o:o+m*12],'<u4')
                if t.max()<n: tr=t.reshape(-1,3); 
                o+=m*12
            elif m*4<=rest: o+=m*4
            else: break
        x['blok']=bl; x['uv']=uv.round(3).tolist(); x['tri']=tr.tolist() if tr is not None else None; x['tf']=I[I[p['mesh3D']]['transform']]['matrix']; x['ftf']=I[p['fabricTransform']]['matrix']; x['b64']=a[8:].decode()
    P.append(x)
for q in {p['fabric'] for p in P}: K.append(dict(id=q,nama=I[q]['_name'],tex=tex(I[I[q]['materialFront']],set()),mat={k:v for k,v in I[I[q]['materialFront']].items() if not isinstance(v,(list,dict))}))
json.dump(dict(p=P,k=K),open(O+i+'.json','w'))
for n in z.namelist():
    if re.search(r'\.(png|jpg|jpeg)$',n,re.I): open(O+i+'/'+os.path.basename(n),'wb').write(z.read(n))
for x in P: print(x['nama'],x['kosong'],'sym',x['sym'],x['tipe'],'fab',x['fabric'],'v',len(x.get('uv',[])),'tri',len(x['tri']) if x.get('tri') else None,x.get('blok'))
for k in K: print('BAHAN',k['id'],k['nama'],k['tex'][:14],k['mat'])
