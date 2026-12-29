"""Penjahit: rapatkan garmen hasil fit_outfits.py ke badan. work/outfits_fit.npz -> work/outfits_rapat.npz
Jarak kain-kulit h dipetakan jadi CM + r*(h-CM). Pergeserannya diratakan di atas kain (medan harmonik, panjang ELL), jadi lipatan & urutan lapisan tetap.
Acuan bukan kulit mentah, tapi manekin: kulit yang lekuknya diisi (bawah dada, belahan), supaya kain membentang, bukan membungkus tiap lekuk.
ATUR: item -> (r sisa kelonggaran, isi lekuk, z bebas). Di bawah z bebas kain menggantung, hanya ikut geseran di atasnya. Baju baru tanpa baris di ATUR memakai AWAL."""
import numpy as np, json, os, sys
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import cg
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
KETAT,KAUS,LONGGAR=(.10,6,0),(.22,45,0),(.42,45,0)
AWAL=(.25,20,0)
ATUR={**{k:KETAT for k in('bh_polos','cd_polos','cd_dua','legs_tasha','top_strap','top_tali','bottom_lowrise','legs_sheer','legs_lace','legs_casual','legs_kimono','legs_stripe','legs_blue','bottom_rainy','bottom_ranger','bottom_skinny','top_corset','set_cycling','bottom_hot')},
 **{k:KAUS for k in('top_tasha','top_tee','top_raglan','top_long','top_shirt','top_ranger','bottom_dungaree','bottom_jeanshorts','set_bunny')},**{k:LONGGAR for k in('top_stripe','top_rainy','top_sweater')},
 'set_renang':(.12,24,0),'set_pesta':(.16,30,.97),'bottom_lipit':(.12,20,.97),
 'top_bra':(.12,34,0),'top_sport':(.10,24,0),'top_tachy':(.25,20,0),'bottom_mini':(.12,20,.93),'bottom_blueskirt':(.12,20,.93),'bottom_drape':(.22,20,.90),'bottom_maxi':(.15,20,.95),'set_freya':(.12,12,0),'set_button':(.18,30,.97),'set_puff':(.22,30,0),'set_sweater':(.35,45,0),
 'set_tachy':(.28,20,0),'set_nier':(.30,20,0),'set_seori':(.35,20,0),'skirt_seori':(.40,20,.95),'skirt_ranger':(.40,45,.98),'set_warrior':(.45,20,0),'set_ayane':(.40,20,0)}
# bagian set yang punya aturan sendiri: (item, awalan bagian)
BAGIAN={('set_freya','skirt'):(.12,20,.93),('set_sweater','stock'):KETAT,('set_bunny','sock'):KETAT,('set_tachy','dress'):(.35,20,.97),('set_nier','skirt'):(.35,20,1.02),('set_nier','feather'):(.6,20,1.02),('set_nier','boot'):KETAT,('set_seori','coat'):(.40,20,.95),('set_seori','pant'):(.2,20,0)}
PAKSA={('set_bunny','shirt','dress'):0,('set_bunny','dress','shirt'):0,('set_bunny','shirtpart','shirt'):1,('set_bunny','shirt','shirtpart'):0}  # mesh aslinya sudah saling tembus: 1 = yang pertama di luar
BUANG={'set_bunny':('dress','shirt')}
CM=.0055; ELL=.016
W=np.load('work/wild.npz'); base=np.load('work/build.npz')['geo|wild:CC_Base_Body'].astype(float); tri=W['CC_Base_Body|tri']
def edges(t): e=np.sort(np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); return np.unique(e,axis=0)
def adj(e,n): A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); A.data[:]=1; return A
def normals(co,t):
    f=np.cross(co[t[:,1]]-co[t[:,0]],co[t[:,2]]-co[t[:,0]]); n=np.zeros_like(co)
    for i in range(3): np.add.at(n,t[:,i],f)
    return n/np.maximum(1e-12,np.linalg.norm(n,axis=1))[:,None]
A0=adj(edges(tri),len(base)); L0=diags(1/np.maximum(1,np.asarray(A0.sum(1)).ravel()))@A0
badan=(np.abs(base[:,0])<.19)&(base[:,2]>.98)&(base[:,2]<1.44)
halus=badan.astype(float)
for _ in range(12): halus=L0@halus
def manekin(it):
    c=base.copy()
    for _ in range(it): n=normals(c,tri); d=((L0@c-c)*n).sum(1); c+=n*(np.maximum(0,d)*halus*.9)[:,None]
    n=normals(c,tri); m=c[tri].mean(1); nm=n[tri].mean(1); e=edges(tri)
    p=np.vstack([c,m,(c[e[:,0]]+c[e[:,1]])/2]); q=np.vstack([n,nm,(n[e[:,0]]+n[e[:,1]])/2]); return p,q/np.maximum(1e-9,np.linalg.norm(q,axis=1))[:,None]
_mk={}
def acuan(it):
    if it not in _mk:
        p,n=manekin(it); g=[(k,p[k],n[k],cKDTree(p[k])) for k in(p[:,0]>-.002,p[:,0]<.002)]; _mk[it]=(p,n,cKDTree(p),g)
    return _mk[it]
def sisi(P,t):
    """+1/-1 = kaki kiri/kanan, dibaca dari potongan kain yang tersambung (bukan titik per titik, supaya paha dalam tidak tertukar). 0 = bukan daerah kaki"""
    lo=P[:,2]<.80; e=edges(t); e=e[lo[e].all(1)]; k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(P),)*2),directed=False); n=np.bincount(l,minlength=k); m=np.bincount(l,P[:,0],k)/np.maximum(1,n); s=np.where(np.abs(m[l])>.03,np.sign(m[l]),np.where(P[:,0]>=0,1,-1)); return np.where(lo,s,0)
def tinggi(P,it,S=None):
    p,n,T,g=acuan(it)
    def q(X,T,p,n):
        d,i=T.query(X,k=6); w=1/(d+.002)**2; w/=w.sum(1)[:,None]; c=(p[i]*w[:,:,None]).sum(1); N=(n[i]*w[:,:,None]).sum(1); N/=np.maximum(1e-9,np.linalg.norm(N,axis=1))[:,None]; v=X-c; h=(v*N).sum(1); l=np.linalg.norm(v,axis=1)
        far=(h>.015)[:,None]; D=np.where(far,v/np.maximum(1e-9,l)[:,None],N); return np.where(far[:,0],l,h),D
    h,D=q(P,T,p,n)
    if S is not None:  # celana/stoking: tiap kaki hanya mengacu ke kakinya sendiri
        for (k,a,b,t),m in zip(g,(S>0,S<0)):
            if m.any(): h[m],D[m]=q(P[m],t,a,b)
    return h,D
def jahit(P,t,atur,sepatu):
    r,isi,zb=atur; e=edges(t); d,i=cKDTree(P).query(P,k=5); kn=np.stack([np.repeat(np.arange(len(P)),4),i[:,1:].ravel()],1)[(d[:,1:]<.012).ravel()]; S=None if zb else sisi(P,t)
    if S is not None: kn=kn[S[kn[:,0]]*S[kn[:,1]]>=0]
    A=adj(np.vstack([e,kn]),len(P)); deg=np.asarray(A.sum(1)).ravel(); Lp=diags(deg)-A; ed=np.median(np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1)); lam=max(1,(ELL/max(ed,.001))**2)/6
    z=P[:,2]; w0=np.ones(len(P))
    if zb: w0=np.clip((z-zb+.04)/.05,0,1)
    if sepatu: w0*=np.clip((z-.13)/.05,0,1)  # telapak & sol tetap; hanya batangnya dirapatkan
    d0=np.zeros_like(P)
    for rd in range(7):
        h,D=tinggi(P,isi,S); g=np.where(h>CM,CM+(h-CM)*(r**(1/4) if rd<4 else 1),np.maximum(h,CM*.75)); s=(g-h)*np.where(h>.25,0,1)
        w=np.where(h<CM*.75,2.,w0)*np.where(P[:,2]<.10,0 if sepatu else 1,1)+1e-6
        M=lam*Lp+diags(w); J=diags(1/M.diagonal()); dx=np.stack([cg(M,w*s*D[:,k],x0=d0[:,k]*0,M=J,maxiter=120,tol=1e-3)[0] for k in range(3)],1); P=P+dx
    return P
TILT={'shoes_ranger':.45}  # sepatu bersol datar yang belum dimiringkan mengikuti pose hak base; nilainya jadi rotasi telapak di runtime
def putar(P,a,o=(.058,.178)): c,s=np.cos(a),np.sin(a); y,z=P[:,1]-o[0],P[:,2]-o[1]; return np.stack([P[:,0],c*y-s*z+o[0],s*y+c*z+o[1]],1)
def komponen(P,t): u=np.unique(P.round(5),axis=0,return_inverse=True)[1].ravel(); T=u[t]; k,l=connected_components(coo_matrix((np.ones(2*len(T)),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),(u.max()+1,)*2),directed=False); return l[u]
def ukuran_sepatu(P,muat=(.100,.214),t=None,tilt=0):
    """kecilkan sepatu ke ukuran kaki base (lebar 76 mm, panjang 191 mm + tebal bahan); batang di atas mata kaki tidak ikut"""
    P=P.copy(); kf=putar(base[(base[:,0]>0)&(base[:,2]<.16)],-tilt); c=np.array([(kf[:,0].min()+kf[:,0].max())/2,(kf[:,1].min()+kf[:,1].max())/2,.044+(kf[:,2].min() if tilt else 0)]); L=komponen(P,t) if t is not None else None; sg=np.sign((np.bincount(L,P[:,0])/np.maximum(1,np.bincount(L)))[L]) if L is not None else np.sign(P[:,0]); muat=(muat[0],np.ptp(kf[:,1])+.023) if tilt else muat
    for q in(1,-1):
        m=sg*q>0; X=P[m]*[q,1,1]; b=X[X[:,2]<.17]
        if len(b)<50: continue
        lo,hi=np.percentile(b,3,0),np.percentile(b,97,0); o=(lo+hi)/2; kx=min(1,muat[0]*.94/(hi[0]-lo[0])); ky=min(1,muat[1]*.94/(hi[1]-lo[1])); kx=min(kx,ky*1.05); kz=ky
        w=1-np.clip((X[:,2]-.17)/.07,0,1)[:,None]; Y=(X-[o[0],o[1],.044])*[kx,ky,kz]+c; zatas=X+[c[0]-o[0],0,0]; zatas[:,2]=c[2]+(.17-.044)*kz+(X[:,2]-.17); P[m]=(w*Y+(1-w)*zatas)*[q,1,1]; print('   sepatu skala x %.2f y %.2f'%(kx,ky))
    return putar(P,tilt) if tilt else P
def urutkan(it,nama,F,Q,atur):
    """lapisan dalam satu set: siapa di luar dibaca dari model asli, lalu yang luar dijaga minimal GAP di atas yang dalam"""
    GAP=.0035; src=next((i for i,g in GAR.items() if it in g),None)
    if not src or len(nama)<2: return
    d=np.load(f'work/fit_{src}.npz'); raw=[]
    for n,k in zip(nama,GAR[src][it]): a=d[k+'|co'].astype(float); raw.append(a if len(a)==len(Q[n]) else F[n+'|co'].astype(float))
    rn=_n0; pas=[]
    for i,a in enumerate(nama):
        for j,b in enumerate(nama):
            if i==j: continue
            sc=np.ptp(raw[i][:,2])/max(1e-6,np.ptp(F[a+'|co'][:,2])); q,ik=cKDTree(raw[j]).query(raw[i],k=16); N=rn[BT.query(F[a+'|co'])[1]]; v=raw[i][:,None]-raw[j][ik]; g_=(v*N[:,None]).sum(2); lat=np.linalg.norm(v-g_[:,:,None]*N[:,None],axis=2); ko=(lat<.012*sc)&(np.abs(g_)<.05*sc); g_=np.where(ko,g_,9); pilih=g_.argmin(1); r_=np.arange(len(ik)); ix=ik[r_,pilih]; g=g_[r_,pilih]; ok=ko.any(1)
            if ok.sum()<20: continue
            paksa=PAKSA.get((it,a.split('-')[1],b.split('-')[1]))
            if paksa is not None:
                if paksa and ok.sum()>20: pas.append((a,b,ok,ix))
                continue
            _,nn=cKDTree(raw[i]).query(raw[i],k=14); gg=np.where(ok,g,0)[nn].sum(1)/np.maximum(1,ok[nn].sum(1)); luar=ok&(gg>.0003*sc)
            if luar.sum()>20: pas.append((a,b,luar,ix))
    for rd in range(4):
        tot=0
        for a,b,luar,ix in pas:
            P=Q[a]; ha,D=tinggi(P,atur[a][1]); hb=tinggi(Q[b],atur[a][1])[0]; kur=np.where(luar,np.maximum(0,hb[ix]+GAP-ha),0); kur=np.minimum(kur,.03); tot+=(kur>.0005).sum()
            if not (kur>.0003).any(): continue
            t=F[a+'|tri']; A=adj(edges(t),len(P)); deg=np.asarray(A.sum(1)).ravel(); w=np.where(kur>.0003,4.,.05); M_=1.5*(diags(deg)-A)+diags(w); J=diags(1/M_.diagonal()); s=cg(M_,w*kur,M=J,maxiter=150,tol=1e-3)[0]; Q[a]=P+D*s[:,None]
    print('   urutan',it,'pasangan',len(pas),'sisa langgar',int(tot))
_n0=normals(base,tri); BT=cKDTree(base)
import re
GAR=eval(re.search(r'^GAR=(\{.*?\n.*?\n.*?\n.*?\})\nTIGHT',open('tools/fit_outfits.py').read(),re.S|re.M).group(1))
if __name__=='__main__':
    F=np.load('work/outfits_fit.npz'); out={k:F[k] for k in F.files}; M=json.load(open('work/outfits_fit.json'))['items']; pilih=sys.argv[1:]
    if pilih and os.path.exists('work/outfits_rapat.npz'): O=np.load('work/outfits_rapat.npz'); out.update({k:O[k] for k in O.files if k in out or k.startswith('foot|')})
    for it,m in M.items():
        if m.get('rigid') or (pilih and it not in pilih): continue
        if it.startswith('shoes_'): atur0=KETAT
        else: atur0=ATUR.get(it,AWAL)
        Q_={}; A_={}
        for p in m['parts']:
            n=p['name']; b=n.split('-')[1]; P=F[n+'|co'].astype(float); P=ukuran_sepatu(P,t=F[n+'|tri'],tilt=TILT.get(it,0)) if it.startswith('shoes_') else P; a=next((v for (i,x),v in BAGIAN.items() if i==it and b.startswith(x)),atur0); sep=(it.startswith('shoes_') or 'boot' in b)
            h0=tinggi(P,a[1])[0]; Q=jahit(P,F[n+'|tri'],a,sep); h1=tinggi(Q,a[1])[0]; Q_[n]=Q; A_[n]=a; print(f'{n:30s} jarak {1e3*np.median(h0):4.0f} -> {1e3*np.median(h1):4.0f} mm  p90 {1e3*np.percentile(h0,90):4.0f} -> {1e3*np.percentile(h1,90):4.0f}  tembus {100*(h1<0).mean():.1f}%',flush=True)
        urutkan(it,[p['name'] for p in m['parts']],F,Q_,A_)
        for n,q in Q_.items(): out[n+'|co']=q.astype('f4')
        if it in TILT: out['foot|'+it]=np.array(TILT[it])
        if it=='shoes_sneaker':  # kancing 1 cm berisi 4608 segitiga: habis jatah segitiga, badan sepatu hancur saat disederhanakan
            for n in Q_: t=F[n+'|tri']; l=komponen(F[n+'|co'],t)[t[:,0]]; ok=np.bincount(l)[l]; ok=~((ok==4608)|(ok==3444)|(ok<30)); out[n+'|tri']=t[ok]; out[n+'|uv']=F[n+'|uv'].reshape(-1,3,2)[ok].reshape(-1,2); out[n+'|mi']=F[n+'|mi'][ok]
        if it=='top_long':  # pita dalam kerah (bagian gelap di atlas) menembus bahu: buang, lapisan luar putihnya utuh
            from PIL import Image
            g=np.asarray(Image.open('work/fittex/toplong__g__color.bin').convert('L')).astype(float); H,Wd=g.shape
            for n,q in Q_.items():
                t=F[n+'|tri']; u=F[n+'|uv'].reshape(-1,3,2); u=np.concatenate([u,u.mean(1,keepdims=True)],1); w=g[np.clip(((1-u[...,1]%1)*H).astype(int),0,H-1),np.clip((u[...,0]%1*Wd).astype(int),0,Wd-1)]; z=q[t][:,:,2].mean(1); ok=~((z>1.38)&(w.min(1)<150)); print('   pita dalam',(~ok).sum(),'dari',(z>1.38).sum()); out[n+'|tri']=t[ok]; out[n+'|uv']=F[n+'|uv'].reshape(-1,3,2)[ok].reshape(-1,2); out[n+'|mi']=F[n+'|mi'][ok]
        if it in('top_raglan','top_bra','top_shirt'):  # lapisan dalam kain dobel di sekitar kerah: buang yang menghadap ke dalam, sisakan bibir kerah
            for n,q in Q_.items():
                t=out[n+'|tri']=F[n+'|tri']; m=q[t].mean(1); N=np.cross(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]]); N/=np.maximum(1e-12,np.linalg.norm(N,axis=1))[:,None]; s=(N*_n0[BT.query(m)[1]]).sum(1); lu=s>.25; dd,ii=cKDTree(m[lu]).query(m)
                ok=~((s<-.2)&(dd<.014)); print('   lapis dalam dibuang',n,(~ok).sum(),'dari',len(t)); out[n+'|tri']=t[ok]; out[n+'|uv']=F[n+'|uv'].reshape(-1,3,2)[ok].reshape(-1,2); out[n+'|mi']=F[n+'|mi'][ok]
        if it in BUANG:  # lapisan dalam yang tertutup penuh dibuang supaya tidak menembus
            a,b=(it+'-'+x for x in BUANG[it]); t=F[a+'|tri']; o=Q_[b][F[b+'|tri']]; T=cKDTree(np.vstack([Q_[b],o.mean(1),(o[:,0]+o[:,1])/2,(o[:,1]+o[:,2])/2,(o[:,2]+o[:,0])/2])); tutup=T.query(Q_[a])[0]<.016; ok=~tutup[t].all(1)
            out[a+'|tri']=t[ok]; out[a+'|uv']=F[a+'|uv'].reshape(-1,3,2)[ok].reshape(-1,2); out[a+'|mi']=F[a+'|mi'][ok]; print('   buang',a,(~ok).sum(),'dari',len(t))
    np.savez('work/outfits_rapat.npz',**out)
