"""Bungkus bentuk wajah karakter lain ke topologi base + pindahkan rambutnya. Keluaran: work/faces.npz
Langkah: samakan mata -> ICP similarity -> registrasi non-rigid kasar ke halus. Hasil = morph head_<id>."""
import numpy as np, os, json
from scipy.spatial import cKDTree
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import importlib.util
W=np.load('work/wild.npz'); Z=np.load('work/build.npz'); tri=W['CC_Base_Body|tri']; base=Z['geo|wild:CC_Base_Body'].astype(float); eye=Z['geo|wild:CC_Base_Eye'].astype(float); N=len(base)
from scipy.sparse import coo_matrix, diags
e=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]); e=np.vstack([e,e[:,::-1]]); A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(N,N)).tocsr(); A.data[:]=1; L=diags(1/np.maximum(1,np.asarray(A.sum(1)).ravel()))@A
def smooth(x,n,k=.6):
    for _ in range(n): x=(1-k)*x+k*(L@x)
    return x
def normals(co,t):
    f=np.cross(co[t[:,1]]-co[t[:,0]],co[t[:,2]]-co[t[:,0]]); n=np.zeros_like(co); [np.add.at(n,t[:,i],f) for i in range(3)]; return n/np.maximum(1e-12,np.linalg.norm(n,axis=1))[:,None]
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def fit(a,b,w):
    w=w/w.sum(); ca,cb=w@a,w@b; H=((a-ca)*w[:,None]).T@(b-cb); U,S,V=np.linalg.svd(H); D=np.diag([1,1,np.sign(np.linalg.det(V.T@U.T))]); R=V.T@D@U.T; s=(S*np.diag(D)).sum()/(w@((a-ca)**2).sum(1)); return s,R,cb-s*R@ca
LM={k:np.array(v) for k,v in json.load(open('work/landmarks.json'))['landmarks'].items()}
eL=LM['eye'];eR=eL*[-1,1,1];mid=(eL+eR)/2;ipd=2*eL[0]; bn=normals(base,tri); mi=cKDTree(base).query(base*[-1,1,1])[1]
face=(base[:,2]>LM['chin'][2]-.012)&(base[:,2]<eL[2]+.07)&(base[:,1]<eL[1]+.055)&(np.abs(base[:,0])<.068)
inner=smooth(((base[:,1]>eL[1]+.004)&(np.abs(base[:,0])<.03)&(base[:,2]<eL[2]-.03)&(bn[:,1]>.1)).astype(float),2)  # rongga mulut
SRC='sigma tachy seori ayane rainy asiany asianf fox freya fat'.split() # warrior gagal cocok (sisa 26 mm)
HAIR='sigma tachy seori ayane rainy asiany freya pria1 pria2'.split(); out={}; import sys; kep={}
SRC+=['pria1','pria2']  # dari tools/pria.py kepala
if sys.argv[1:]: out=dict(np.load('work/faces.npz')); SRC=sys.argv[1:]
for i in SRC:
    d=np.load(f'work/src_{i}.npz'); K={k[:-3] for k in d.files if k.endswith('|co')}
    ek=[k for k in K if k in('eyes','l_eyes','r_eyes')]; E=np.vstack([d[k+'|co'] for k in ek]).astype(float); lk=[k for k in K if 'lash' in k][0]; la=d[lk+'|co'].astype(float)
    c=E[[0,((E-E[0])**2).sum(1).argmax()]]
    for _ in range(20): a=((E[:,None]-c)**2).sum(2).argmin(1); c=np.array([(E[a==q].min(0)+E[a==q].max(0))/2 for q in(0,1)])
    m=c.mean(0); fw=la.mean(0)-m; xx=c[1]-c[0]; xx/=np.linalg.norm(xx); fw-=xx*(fw@xx); fw/=np.linalg.norm(fw); up=np.cross(-fw,xx)*-1
    # basis kanan: x kiri-karakter, y = -depan, z atas
    y=-fw; z=np.cross(xx,y)
    if z[2]<0: xx=-xx; z=-z
    s=ipd/np.linalg.norm(c[1]-c[0]); R=np.array([xx,y,z]); T=lambda p,s=s,R=R,m=m:(p-m)@R.T*s+mid
    bk=[k for k in K if 'body' in k or k=='head']; P=np.vstack([d[k+'|co'] for k in bk]).astype(float); o=0; F=[]
    for k in bk: F.append(d[k+'|tri']+o); o+=len(d[k+'|co'])
    F=np.vstack(F); pn=normals(P,F)@R.T; P=T(P); near=np.linalg.norm(P-mid-[0,.05,-.03],axis=1)<.24; P0,n0=P[near],pn[near]
    sr,Rr,tr=1.,np.eye(3),np.zeros(3); fi=np.where(face&(inner<.2))[0]
    for it in range(40):
        Q=sr*P0@Rr.T+tr; nq=n0@Rr.T; dd,ii=cKDTree(Q).query(base[fi]); w=np.exp(-(dd/(.02 if it<15 else .008))**2)*np.clip((nq[ii]*bn[fi]).sum(1),0,1)+1e-9
        a=np.vstack([P0[ii],(np.array([mid,mid]))]); b=np.vstack([base[fi],[mid,mid]]); s1,R1,t1=fit(a,b,np.r_[w,[w.sum()*.1]*2]); sr,Rr,tr=np.clip(s1,.8,1.25),R1,t1
        tr=b.T@(np.r_[w,[w.sum()*.1]*2]/(w.sum()*1.2))-sr*Rr@(a.T@(np.r_[w,[w.sum()*.1]*2]/(w.sum()*1.2)))
    G=lambda p:sr*T(p)@Rr.T+tr; Q=sr*P0@Rr.T+tr; nq=n0@Rr.T; kt=cKDTree(Q)
    dl=np.zeros_like(base); reg=smooth(face.astype(float),14)[:,None]*(1-np.clip(inner,0,1))[:,None]
    ce=G(c); ce=ce[np.argsort(-ce[:,0])]; r=np.minimum(np.linalg.norm((base-eL)/[1.5,2.,1],axis=1),np.linalg.norm((base-eR)/[1.5,2.,1],axis=1)); lid=np.exp(-(r/.017)**4)[:,None]
    for n in(60,40,25,14,8,8):
        cur=base+dl; cn=normals(cur,tri); dd,ii=kt.query(cur,k=6); w=1/(dd+.0015)**2*np.clip((nq[ii]*cn[:,None]).sum(2),0,1)**2+1e-9; t=(Q[ii]*w[:,:,None]).sum(1)/w.sum(1)[:,None]
        st=(t-cur); mag=np.linalg.norm(st,axis=1); st*=(np.exp(-(mag/.02)**2)*(w.sum(1)>1e-3))[:,None]*reg*(1-lid); dl+=smooth(st,n)
    # kelopak: geser mengikuti sekelilingnya supaya kedip tetap menutup
    side=base[:,:1]>=0; sh=np.where(side,ce[0]-eL,ce[1]-eR); sh=.5*(sh+sh[mi]*[-1,1,1]); sh=np.clip(sh,-.006,.006)*[1,.6,1]; dl=dl*(1-lid)+sh*lid
    dl=.5*(dl+dl[mi]*[-1,1,1]); dl=smooth(dl,3)*np.clip(reg*1.4+lid,0,1); md=np.linalg.norm(dl,axis=1)
    res=np.linalg.norm(cKDTree(Q).query(base[fi]+dl[fi])[0][:,None],axis=1); print(f'{i:8s} skala {sr:.2f} maks {1e3*md.max():.1f}mm rata2 wajah {1e3*md[fi].mean():.1f}mm sisa {1e3*np.median(res):.2f}mm')
    out[f'cus|head_{i}|CC_Base_Body']=dl.astype('f4'); e_=np.where(eye[:,:1]>=0,sh[np.argmax((base*[1,0,0]).sum(1)*0+(np.linalg.norm(base-eL,axis=1)<.03))],sh[np.argmax(np.linalg.norm(base-eR,axis=1)<.03)]); out[f'cus|head_{i}|CC_Base_Eye']=e_.astype('f4')
    if i=='pria1':
        for k in('topi','masker'): kep['pria1|'+k]=G(d[k+'|co'].astype(float)); kep['pria1tri|'+k]=d[k+'|tri']; kep['pria1uv|'+k]=d[k+'|uv']
        np.savez('work/pria_kepala.npz',**kep)
    for k in K:
        if i in HAIR and k.startswith('hair'):
            h=G(d[k+'|co'].astype(float)); q,ii=cKDTree(base).query(h,k=40); w=1/(q+.006)**2; w/=w.sum(1)[:,None]; h=h-(dl[ii]*w[:,:,None]).sum(1)
            bt=cKDTree(base); tr_=d[k+'|tri'].astype('i4'); uv_=d[k+'|uv']; mi_=d[k+'|mi']
            if i=='pria2':  # mata/alis yang menyatu di mesh wajah bukan rambut
                m_=h[tr_].mean(1); q,ii=bt.query(m_); hh=((m_-base[ii])*bn[ii]).sum(1); ax=np.abs(m_[:,0]); ok=~((np.abs(hh)<.006)&(m_[:,1]<eL[1]+.03)&((np.abs(ax-eL[0])<.031)&(np.abs(m_[:,2]-eL[2]-.006)<.026)|(ax<.028)&(m_[:,2]<eL[2]+.03))); tr_=tr_[ok]; uv_=uv_.reshape(-1,3,2)[ok].reshape(-1,2); mi_=mi_[ok]
            for _ in range(4):  # rambut tidak boleh masuk kepala/bahu
                q,ii=bt.query(h,k=4); w=1/(q+.002); w/=w.sum(1)[:,None]; nn=(bn[ii]*w[:,:,None]).sum(1); hh=((h-(base[ii]*w[:,:,None]).sum(1))*nn).sum(1); h=h+nn*np.where((hh<.002)&(q[:,0]<.035),.002-hh,0)[:,None]
            out['hair|'+i]=h.astype('f4'); out['hairtri|'+i]=tr_; out['hairuv|'+i]=uv_; out['hairmi|'+i]=mi_; print('   rambut',len(h),'z',h[:,2].min().round(2),h[:,2].max().round(2),'x',np.abs(h[:,0]).max().round(2))
np.savez('work/faces.npz',**out)
