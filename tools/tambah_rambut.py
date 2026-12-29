"""Rambut dari karakter tambahan: work/rb_<id>.npz (tools/rambut_baca.sh) -> work/rambut2.npz (kunci sama dengan faces.npz: hair|, hairtri|, hairuv|, hairmi|).
Kepala sumber disamakan dengan kepala kita (mata + ICP, atau lebar tengkorak untuk gaya anime), helai yang terlalu banyak dijarangkan per helai, lalu didorong keluar kulit. argumen: id..."""
import numpy as np,json,os,sys
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
W=np.load('work/wild.npz'); base=np.load('work/build.npz')['geo|wild:CC_Base_Body'].astype(float); tri=W['CC_Base_Body|tri']; LM={k:np.array(v) for k,v in json.load(open('work/landmarks.json'))['landmarks'].items()}; eL=LM['eye']; mid=eL*[0,1,1]
def normals(co,t):
    f=np.cross(co[t[:,1]]-co[t[:,0]],co[t[:,2]]-co[t[:,0]]); n=np.zeros_like(co); [np.add.at(n,t[:,i],f) for i in range(3)]; return n/np.maximum(1e-12,np.linalg.norm(n,axis=1))[:,None]
bn=normals(base,tri); bt=cKDTree(base)
MATA='asianf fox nier nami rosemary tasha bunny warrior'.split(); CCT=['rh10','rh13']
KEP={'kawaii':1.67,'sketch':20.7,'catgirl':1.5,'angel':4.7,'twintail':1.67,'girl02':14,'ghost':2.02}  # tinggi badan sumber, satuan aslinya
MAKS=60000
def fit(a,b,w):
    w=w/w.sum(); ca,cb=w@a,w@b; H=((a-ca)*w[:,None]).T@(b-cb); U,S,V=np.linalg.svd(H); D=np.diag([1,1,np.sign(np.linalg.det(V.T@U.T))]); R=V.T@D@U.T; s=(S*np.diag(D)).sum()/(w@((a-ca)**2).sum(1)); return s,R,cb-s*R@ca
def tengkorak(K,S,top=None):
    t=K[:,2].max() if top is None else top; s=K[(K[:,2]<t-.04*S)&(K[:,2]>t-.06*S)&(np.abs(K[:,0]-np.median(K[K[:,2]>t-.05*S][:,0]))<.13*S)]; return np.array([(s[:,0].min()+s[:,0].max())/2,s[:,1].min(),t]),np.ptp(s[:,0])
o0,w0=tengkorak(base,1.75); out=dict(np.load('work/rambut2.npz')) if sys.argv[1:] and os.path.exists('work/rambut2.npz') else {}; 
# permukaan depan/belakang badan per (x,z), untuk menggeser helai panjang keluar dari badan sumber yang lebih tipis
CE=.006; _q=np.array([(a,b,1-a-b) for a in(0,.25,.5,.75,1) for b in(0,.25,.5,.75,1) if a+b<=1]); _p=(_q@base[tri]).reshape(-1,3); _k=np.floor(_p[:,[0,2]]/CE).astype(int); _u,_i=np.unique(_k,axis=0,return_inverse=True); _i=_i.ravel(); YB=np.full(len(_u),-9.); np.maximum.at(YB,_i,_p[:,1]); YF=np.full(len(_u),9.); np.minimum.at(YF,_i,_p[:,1]); GT=cKDTree((_u+.5)*CE)
def keluar(h,t,belakang=False):
    _,wl=np.unique(h.round(5),axis=0,return_inverse=True); wl=wl.ravel(); asli=h; h=np.stack([np.bincount(wl,h[:,a])/np.bincount(wl) for a in range(3)],1); t=wl[t]; n=len(h); A=coo_matrix((np.ones(6*len(t)),(np.r_[t[:,0],t[:,1],t[:,2],t[:,1],t[:,2],t[:,0]],np.r_[t[:,1],t[:,2],t[:,0],t[:,0],t[:,1],t[:,2]])),(n,n)).tocsr(); A.data[:]=1; dg=np.maximum(1,np.asarray(A.sum(1)).ravel()); _,l=connected_components(A,directed=False)
    dq,ii=GT.query(h[:,[0,2]],k=4); yb=YB[ii].mean(1); yf=YF[ii].mean(1); mid=(yb+yf)/2; low=(h[:,2]<1.5)&(dq[:,0]<.012); nl=np.maximum(1,np.bincount(l,low)); side=np.bincount(l,np.where(low,h[:,1]-mid,0))/nl; lo=np.full(l.max()+1,9.); np.minimum.at(lo,l,np.where(low,h[:,1]-mid,9)); hi=np.full(l.max()+1,-9.); np.maximum.at(hi,l,np.where(low,h[:,1]-mid,-9)); campur=(hi-lo)[l]>.16
    sg=np.where(np.where(campur,h[:,1]-mid,side[l])>=0,1,-1)*(0 if belakang else 1)+(1 if belakang else 0); need=np.where(sg>0,yb+.012-h[:,1],h[:,1]-yf+.012); v=np.where(low,np.clip(need,0,.16),0)*np.clip((1.5-h[:,2])/.05,0,1); v0=v.copy()
    for _ in range(12): v=np.maximum(v*.92,A@v/dg)
    h=asli.copy(); h[:,1]+=(sg*v)[wl]; return h,(v0>.02).sum()
fi=np.where((base[:,2]>LM['chin'][2]-.01)&(bn[:,1]*0+1>0))[0]
for i in sys.argv[1:] or MATA+CCT+list(KEP)+['seolhwa','shirley']:
    d=np.load(f'work/rb_{i}.npz'); h=d['h|co'].astype(float); t=d['h|tri']; uv=d['h|uv'].reshape(-1,3,2); mi=d['h|mi'].copy(); K=d['k|co'].astype(float) if 'k|co' in d.files else None; ket=''
    if i=='ghost': h=h*[-1,-1,1]; K=K*[-1,-1,1]  # sumber menghadap ke belakang
    if i=='shirley': K=h[np.unique(t[mi==1])]; s=mi==2; t,uv,mi=t[s],uv[s],mi[s]*0
    if i=='rh10' or i=='rh13':
        A=np.load(f'work/{i}.npz')['CC_Base_Body|co'].astype(float); m=base[:,2]>1.6; s,R,T_=fit(A[m],base[m],np.ones(m.sum())); G=lambda p:s*p@R.T+T_
    elif i in MATA:
        E=d['e|co'].astype(float); E=E[E[:,2]>h[:,2].min()+.35*np.ptp(h[:,2])]; c=E[[0,((E-E[0])**2).sum(1).argmax()]]
        for _ in range(20): a=((E[:,None]-c)**2).sum(2).argmin(1); c=np.array([(E[a==q].min(0)+E[a==q].max(0))/2 for q in(0,1)])
        if np.linalg.norm(c[0]-c[1])<.04*np.ptp(h[:,2]): c=np.array([c.mean(0)*[-1,1,1],c.mean(0)]); ket='satu mata'
        x=c[1]-c[0]; x*=np.sign(x[0]); ipd=np.linalg.norm(x); x/=ipd; z=np.array([0,0,1.])-x[2]*x; z/=np.linalg.norm(z); y=np.cross(z,x); R=np.array([x,y,z]); m=c.mean(0); s=2*eL[0]/ipd; P0=(K-m)@R.T*s+mid; P0=P0[np.linalg.norm(P0-mid-[0,.06,0],axis=1)<.2]
        ss_,RR,TT=1.,np.eye(3),np.zeros(3)
        for it in range(40):
            Q=ss_*P0@RR.T+TT; dd,ii=cKDTree(Q).query(base[fi]); w=np.exp(-(dd/(.03 if it<15 else .012))**2)+1e-9; ss_,RR,TT=fit(P0[ii],base[fi],w); ss_=np.clip(ss_,.8,1.3)
        G=lambda p:ss_*((p-m)@R.T*s+mid)@RR.T+TT; ket+=f' skala {s*ss_:.3f} sisa {1e3*np.median(dd):.1f} mm'
    else:
        S=KEP.get(i,1.68 if i=='seolhwa' else 292/ .985); 
        if i=='seolhwa': o1,w1=np.array([0,-.065,1.668]),.142
        elif i=='shirley': o1,w1=tengkorak(K,290.)
        else: o1,w1=tengkorak(K,S)
        s=w0/w1; G=lambda p:(p-o1)*s+o0; ket=f'skala {s:.3f} lebar {w1:.3f}'
    h=G(h)
    # helai = potongan mesh tersambung; terlalu banyak -> jarangkan acak
    use=np.unique(t); mp=np.full(len(h),-1); mp[use]=np.arange(len(use)); h=h[use]; t=mp[t]; n0=len(t)
    if n0>MAKS: _,wl=np.unique(h.round(5),axis=0,return_inverse=True); wl=wl.ravel(); g=np.stack([np.bincount(wl,h[:,a])/np.bincount(wl) for a in range(3)],1); h=g; t=wl[t]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); t,uv,mi=t[ok],uv[ok],mi[ok]  # hanya mesh berat; mesh dua sisi rusak bila titiknya digabung
    k,l=connected_components(coo_matrix((np.ones(2*len(t)),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(len(h),)*2),directed=False)
    if len(t)>MAKS and k>200:
        cnt=np.bincount(l[t[:,0]],minlength=k); r=np.random.default_rng(3).permutation(k); keep=np.zeros(k,bool); keep[r[np.cumsum(cnt[r])<MAKS]]=True; 
        ok=keep[l[t[:,0]]]; t,uv,mi=t[ok],uv[ok],mi[ok]; use=np.unique(t); mp=np.full(len(h),-1); mp[use]=np.arange(len(use)); h=h[use]; t=mp[t]; ket+=f' helai {k}->{keep.sum()}'
    for _ in range(4):
        q,ii=bt.query(h,k=4); w=1/(q+.002); w/=w.sum(1)[:,None]; nn=(bn[ii]*w[:,:,None]).sum(1); hh=((h-(base[ii]*w[:,:,None]).sum(1))*nn).sum(1); h=h+nn*np.where((hh<.003)&(q[:,0]<.035),.003-hh,0)[:,None]
    h,ng=keluar(h,t,i=='catgirl'); ket+=f' digeser {ng}'
    out['hair|'+i]=h.astype('f4'); out['hairtri|'+i]=t.astype('i4'); out['hairuv|'+i]=uv.reshape(-1,2); out['hairmi|'+i]=mi; print(f'{i:9s} tri {n0}->{len(t)} bahan {mi.max()+1} z {h[:,2].min():.2f}..{h[:,2].max():.2f} x {np.abs(h[:,0]).max():.2f} y {h[:,1].min():.2f}..{h[:,1].max():.2f}',ket)
np.savez('work/rambut2.npz',**out)
