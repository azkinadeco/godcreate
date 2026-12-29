"""work/sproj/<id>.json -> work/fit_<id>.npz/.json (format yang sama dengan outfit_baru.py) + atlas work/fittex/<id>__g__{color,normal}.bin. python3 tools/sproj_rakit.py [id...]
Renda dipanggang di atas furing polos (tidak tembus pandang), hanya tepi bermotif yang dilubangi."""
import json,sys,os,zipfile,glob,numpy as np
from PIL import Image,ImageDraw,ImageFilter
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); O='/Users/apple/Documents/character/3d/outfit/'
# buang: bahan yang tidak dipakai (furing tak terlihat, tali simulasi). kotak: potongan di luar tubuh dibuang. warna: per bahan bila teksturnya tidak ada. furing: warna di balik renda
SET={'skc3':dict(f='*skc-03/*',buang=[4185],warna={4195:(.62,.60,.60)},furing=(.46,.44,.45)),
 'skc2':dict(f='*skc-02/*',buang=[2974,2983,2985,2711],warna={2976:(.85,.84,.84),2986:(.85,.84,.84),2982:(.9,.9,.9)},furing=(.52,.50,.51)),
 'halter':dict(f='Colorful*/*',warna={}),'swim2':dict(f='W-Swim*/*',warna={},putih=(.93,.93,.94)),'sporty':dict(f='Colorblock*/*',warna={},putih=(.93,.93,.94))}
BAG={'skc2':[('bh',lambda z:z>1.10),('cd',lambda z:z<=1.10)],'sporty':[('jaket',None),('celana',None)]}
N=2048
def tex(I,m,ch,i):
    x=I[m[ch]]; n=x.get('textureName'); f=f'work/sproj/{i}/{n}' if n else ''
    if not n or not os.path.exists(f): return None
    try: im=Image.open(f).convert('RGBA')
    except Exception: print('  gambar tidak terbaca',f); return None
    return np.asarray(im).astype(float)/255,max(1,x['width']),max(1,x['height']),x['offset'],x['angle']
def ambil(T,U):
    im,w,h,o,a=T; H,W=im.shape[:2]; c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); x=U[...,0]-o[0]; y=U[...,1]-o[1]; u=(c*x+s*y)/w; v=(-s*x+c*y)/h; return im[np.clip(((1-v%1)*H).astype(int),0,H-1),np.clip((u%1*W).astype(int),0,W-1)]
for i in sys.argv[1:] or SET:
    S=SET[i]; P=[p for p in json.load(open(f'work/sproj/{i}.json'))['p'] if p.get('co') and p.get('tri') and p['fabric'] not in S.get('buang',[])]
    J=json.loads(zipfile.ZipFile(glob.glob(O+S['f']+'.sproj')[0]).read('project.json')); I={o['_id']:o for a in J['_objectsArrays'] for o in a}; Q=[]
    for p in P:
        M=np.array(p['tf']).reshape(4,4); c=np.array(p['co'],float).reshape(-1,3); c=c@M[:3,:3]+M[3,:3]; c=np.stack([c[:,0],-c[:,2],c[:,1]],1)/1000  # Y atas -> Z atas, meter
        if not(-.1<c[:,2].min() and c[:,2].max()<1.75 and np.abs(c[:,0]).max()<.75 and np.abs(c[:,1]).max()<.4): print('  luar',p['nama'],p['fabric'],c.min(0).round(2),c.max(0).round(2)); continue
        Q.append((p,c,np.array(p['uv']),np.array(p['tri'])))
    # susun pola 2D ke atlas (rak), skala seragam
    B=[(q[2].min(0),np.ptp(q[2],axis=0)+4) for q in Q]; ur=sorted(range(len(Q)),key=lambda k:-B[k][1][1])
    def susun(sk):
        x=y=t=0; pos={}
        for k in ur:
            w,h=B[k][1]*sk
            if w>N: return None
            if x+w>N: x=0;y+=t;t=0
            pos[k]=(x,y); x+=w; t=max(t,h)
        return pos if y+t<=N else None
    lo,hi=.1,20
    for _ in range(30): m=(lo+hi)/2; lo,hi=(m,hi) if susun(m) else (lo,m)
    pos=susun(lo); C=np.ones((N,N,4)); C[...,:3]=.8; C[...,3]=0; NM=np.zeros((N,N,3)); NM[:]=(.5,.5,1); co=[];tr=[];uv=[];pc=[];o=0; ada=False
    for k,(p,c,u,t) in enumerate(Q):
        px,py=pos[k]; q=(u-B[k][0]+2)*lo+[px,py]; w,h=(B[k][1]*lo).astype(int)+1; x0,y0=int(px),int(py); x1,y1=min(N,x0+w),min(N,y0+h)
        g=np.stack(np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5),-1); U=(g-[px,py])/lo+B[k][0]-2; mt=I[I[p['fabric']]['materialFront']]
        d=tex(I,mt,'diffuseTexture',i); a=tex(I,mt,'transparentTexture',i); nr=tex(I,mt,'normalTexture',i); base=np.array(S['warna'].get(p['fabric'],S.get('putih',(.9,.9,.9)))); 
        col=ambil(d,U)[...,:3] if d else np.broadcast_to(base,U.shape[:2]+(3,)); al=np.ones(U.shape[:2])
        if a: A=ambil(a,U); al=A[...,3] if a[0][...,3].min()<.9 else A[...,:3].mean(-1)
        if 'furing' in S:
            lum=col.mean(-1,keepdims=True); motif=np.array(S['warna'].get(p['fabric'],(.86,.85,.85))) if not d or lum.mean()<.35 else np.clip(lum*1.0,.55,1); col=motif*al[...,None]+np.array(S['furing'])*(1-al[...,None]); al=np.ones_like(al)
        C[y0:y1,x0:x1,:3]=col; C[y0:y1,x0:x1,3]=al
        if nr: NM[y0:y1,x0:x1]=ambil(nr,U)[...,:3]; ada=True
        z=c[:,2].mean(); co.append(c); tr.append(t+o); uv.append(q/N); pc.append(np.full(len(t),k)); o+=len(c)
    co=np.vstack(co); tr=np.vstack(tr); uv=np.vstack(uv); pc=np.concatenate(pc); os.makedirs('work/fittex',exist_ok=True)
    Image.fromarray((C[::-1,:,:3].clip(0,1)*255).astype('u1')).resize((1024,1024),Image.BICUBIC).save(f'work/fittex/{i}__g__color.bin','PNG'); Image.fromarray((NM[::-1].clip(0,1)*255).astype('u1')).resize((1024,1024),Image.BICUBIC).save(f'work/fittex/{i}__g__normal.bin','PNG')
    # las jahitan: titik kembar (<1.5 mm) disatukan; uv tetap per sudut segitiga
    from scipy.spatial import cKDTree
    par=np.arange(len(co)); 
    for a_,b_ in cKDTree(co).query_pairs(.0016): 
        ra,rb=par[a_],par[b_]
        while par[ra]!=ra: ra=par[ra]
        while par[rb]!=rb: rb=par[rb]
        par[max(ra,rb)]=min(ra,rb)
    for k in range(len(par)):
        r=k
        while par[r]!=r: r=par[r]
        par[k]=r
    U3=uv[tr]; T=par[tr]; ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]); T=T[ok];U3=U3[ok];pc=pc[ok]
    # samakan arah normal: tiap potongan menghadap keluar dari sumbu badan
    m=co[T].mean(1); n=np.cross(co[T[:,1]]-co[T[:,0]],co[T[:,2]]-co[T[:,0]]); r=m-[0,0,0]; r[:,2]=0; cy=np.median(co[:,1]); r[:,1]-=cy
    for k in np.unique(pc):
        s=pc==k
        if (n[s]*r[s]).sum()<0: T[s]=T[s][:,[0,2,1]]; U3[s]=U3[s][:,[0,2,1]]
    D={}; Js={}
    zb=[np.median(co[T[pc==k]][:,:,2]) for k in range(len(Q))]
    grup={'g':np.ones(len(T),bool)} if i not in BAG else {n_:np.isin(pc,[k for k in range(len(Q)) if f(zb[k])]) for n_,f in BAG[i] if f}
    if i=='sporty':  # celana = potongan yang puncaknya di bawah pinggang jaket
        zt=[Q[k][1][:,2].max() for k in range(len(Q))]; print('  ',[(k,Q[k][0]['fabric'],round(float(Q[k][1][:,2].min()),2),round(float(zt[k]),2),len(Q[k][3])) for k in range(len(Q))]); cl=np.isin(pc,[k for k in range(len(Q)) if zt[k]<1.06]); grup={'jaket':~cl,'celana':cl}
    for g_,s in grup.items():
        use=np.unique(T[s]); mp=np.full(len(co),-1); mp[use]=np.arange(len(use)); D[g_+'|co']=co[use].astype('f4'); D[g_+'|tri']=mp[T[s]].astype('i4'); D[g_+'|uv']=U3[s].reshape(-1,2).astype('f4'); D[g_+'|mi']=np.zeros(s.sum(),'i2'); Js[g_]=dict(v=len(use),t=int(s.sum()),mats=[dict(mat='g',rgb=[.9,.9,.9],color=f'{i}__g__color.bin',**({'normal':f'{i}__g__normal.bin'} if ada else {}))])
        print('FIT',i,g_,int(s.sum()),co[use].min(0).round(2),co[use].max(0).round(2))
    np.savez(f'work/fit_{i}.npz',**D); json.dump(Js,open(f'work/fit_{i}.json','w'))
