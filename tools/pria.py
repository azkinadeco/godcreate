"""Dua sampel pria (tools/blender/pria_baca.py) -> work/src_pria{1,2}.npz (untuk wrap_faces.py), lalu work/pria.npz (morph male_body) + work/outfits_pria.npz/.json.
python3 tools/pria.py kepala ; python3 tools/wrap_faces.py pria1 pria2 ; python3 tools/pria.py
Baju dipasang ke badan PRIA (base+male_body), lalu digeser balik ke ruang base memakai peta ikut-kulit yang sama dengan runtime (fi/fw). Jadi pada badan pria hasilnya persis."""
import numpy as np, json, os, sys, glob, shutil
from scipy.spatial import cKDTree
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); sys.path.insert(0,'tools')
P1=np.load('work/pria_1.npz'); P2=np.load('work/pria_2.npz'); GES=np.array([.0155,0,0])  # Boy2 tidak persis di tengah
img=np.asarray(Image.open('work/pria/2/Boy_02_basecolor.jpg').convert('RGB')).astype(int); H=img.shape[0]
def warna(uv):  # rata-rata warna per segitiga
    u=uv.reshape(-1,3,2); m=u.mean(1,keepdims=True); s=np.concatenate([m,(u+m)/2],1); return img[np.clip(((1-s[:,:,1]%1)*H).astype(int),0,H-1),np.clip((s[:,:,0]%1*H).astype(int),0,H-1)].mean(1)
def pecah(k):
    c=P2[k+'|co'].astype(float)+GES; t=P2[k+'|tri']; C=warna(P2[k+'|uv']); m=c[t].mean(1); lum=C.mean(1); r=np.hypot(m[:,0],m[:,1]+.02)
    kulit=(m[:,2]>1.47)&(lum>70)&(C[:,0]>C[:,2]+8)&(r<.13)&~((m[:,2]<1.60)&(r>.085)); kulit|=(m[:,2]>1.55)&(m[:,2]<1.612)&(m[:,1]<-.055)&(np.abs(m[:,0])<.06); rambut=(m[:,2]>1.612)&~kulit; return c,t,P2[k+'|uv'].reshape(-1,3,2),C,kulit,rambut
def potong(c,t,uv,ok,kecil=0):
    if kecil:
        from rapat_outfit import komponen
        i=np.where(ok)[0]; l=komponen(c,t[i])[t[i,0]]; ok=ok.copy(); ok[i[np.bincount(l)[l]<kecil]]=False
    use=np.unique(t[ok]); mp=np.full(len(c),-1); mp[use]=np.arange(len(use)); return c[use],mp[t[ok]],uv[ok].reshape(-1,2)
if sys.argv[1:]==['kepala']:
    os.makedirs('work/hairtex',exist_ok=True); D={}
    for a,b in(('head','head'),('eyes','eye'),('eyelashs','eyelashs'),('hair','hair'),('topi','cape.001'),('masker','mask')):
        for x in('co','tri','uv'): D[f'{a}|{x}']=P1[f'{b}|{x}']
        D[a+'|mi']=np.zeros(len(D[a+'|tri']),'i2')
    np.savez('work/src_pria1.npz',**D); shutil.copy('work/pria/1/Male Outfit DL/Hair_D (1).jpg','work/hairtex/pria1__m__hair_color.bin')
    c,t,uv,C,ku,ra=pecah('boy2'); D={}; D['head|co'],D['head|tri'],_=potong(c,t,uv,ku&(c[t][:,:,2].min(1)>1.5))
    e=[]; g=np.random.default_rng(1)
    for x in(-.0315,.0315): v=g.normal(size=(60,3)); v/=np.linalg.norm(v,axis=1)[:,None]; e.append(v*.011+[x,-.094,1.666])
    D['eyes|co']=np.vstack(e); D['eyelashs|co']=np.vstack(e)*[1,0,1]+[0,-.108,0]
    c,t,uv,C,ku,ra=pecah('ringan'); D['hair|co'],D['hair|tri'],D['hair|uv']=potong(c,t,uv,ra,40); D['hair|mi']=np.zeros(len(D['hair|tri']),'i2'); np.savez('work/src_pria2.npz',**D)
    # tekstur rambut: terang-gelap relatif saja, bagian atlas selain rambut diisi rata-rata
    from PIL import ImageDraw,ImageFilter
    m=Image.new('L',(1024,1024)); d=ImageDraw.Draw(m); [d.polygon([(x*1024,(1-y)*1024) for x,y in q],fill=255) for q in uv[ra]]; m=np.asarray(m.filter(ImageFilter.MaxFilter(5)))>0
    g=np.asarray(Image.fromarray(img.astype('u1')).resize((1024,1024),Image.LANCZOS)).astype(float).mean(2); mu=g[m].mean(); g=np.where(m,np.clip(.42*(g/mu)**.6,.1,.95),.42); Image.fromarray((np.stack([g]*3,2)*255).astype('u1')).save('work/hairtex/pria2__m__hair_color.bin','PNG'); print('KEPALA',len(D['head|tri']),'rambut',ra.sum(),'lum',mu); sys.exit()
import rapat_outfit as R
from rapat_outfit import W,tri,normals,edges,adj,L0
from scipy.sparse import diags
base=R.base.copy(); wi=json.load(open('work/wild.json')); vg=wi['CC_Base_Body']['vg']; bw=W['CC_Base_Body|w']; bb={k[8:]:np.array(v[0]) for k,v in wi['bones'].items() if k.startswith('CC_Base_')}
def lapn(t,n): A=adj(edges(t),n); s=np.asarray(A.sum(1)).ravel(); return diags(1/np.maximum(1,s))@A+diags((s==0)*1.)
def smooth(L,x,n,k=.6):
    for _ in range(n): x=(1-k)*x+k*(L@x)
    return x
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def pusat(P,x,z,r): q=P[(np.abs(P[:,0]-x)<r)&(np.abs(P[:,2]-z)<r*.7)]; return (np.percentile(q[:,1],4)+np.percentile(q[:,1],96))/2
BJ=dict(sh=bb['L_UpperarmTwist01'],el=bb['L_ForearmTwist01'],wr=bb['L_Hand'],uj=np.array(wi['bones']['CC_Base_L_Hand'][1]),hi=bb['L_Thigh'],kn=bb['L_Calf'],an=bb['L_Foot'],ba=bb['L_ToeBase'],ne=bb['NeckTwist01']); BJ={k:v.copy() for k,v in BJ.items()}
for k in('sh','el','wr','hi','kn','ne'): BJ[k][1]=pusat(base,BJ[k][0],BJ[k][2],.05)
def rot(u,v): u=u/np.linalg.norm(u);v=v/np.linalg.norm(v);c=np.cross(u,v);K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]); return np.eye(3)+K+K@K/(1+u@v)
def sd(P,a,b): t=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1)[:,None]; return np.linalg.norm(P-a-t*(b-a),axis=1)
def warp(P,L,S,ban=()):
    s=(BJ['sh'][2]-BJ['an'][2])/(S['sh'][2]-S['an'][2]); Hh=1.8; z=P[:,2]; zt=np.interp(z,[S['hi'][2],S['sh'][2],S['ne'][2]],[BJ['hi'][2],BJ['sh'][2],BJ['ne'][2]]); lo=z<S['hi'][2]; zt[lo]=BJ['hi'][2]+(z[lo]-S['hi'][2])*s; hi=z>S['ne'][2]; zt[hi]=BJ['ne'][2]+(z[hi]-S['ne'][2])*s
    u=np.clip((z-S['hi'][2])/(S['sh'][2]-S['hi'][2]),0,1); fx=s*(1-.12*ss(u,.78,1)); ys=(1-u)*S['hi'][1]+u*S['ne'][1]; yb=(1-u)*BJ['hi'][1]+u*BJ['ne'][1]
    Q=[np.stack([P[:,0]*fx,(P[:,1]-ys)*s+yb,zt],1)]; xc=np.clip(P[:,0],-S['hi'][0]*1.2,S['hi'][0]*1.2); zc=np.clip(z,S['hi'][2],S['ne'][2]); D=[np.maximum(0,np.linalg.norm(P-np.stack([xc,ys,zc],1),axis=1)-.035*Hh)]
    for q in(1,-1):
        m=np.array([q,1,1])
        for a,b,r in(('sh','el',.012),('el','wr',.008),('wr','uj',.004),('hi','kn',.02),('kn','an',.01),('an','ba',0)):
            A,B_,C,E=S[a]*m,S[b]*m,BJ[a]*m,BJ[b]*m; Rm=rot(B_-A,E-C); ax=(B_-A)/np.linalg.norm(B_-A); k=np.linalg.norm(E-C)/np.linalg.norm(B_-A) if a not in('an','wr') else s
            Q.append(((P-A)@(np.eye(3)*s+(k-s)*np.outer(ax,ax)))@Rm.T+C); D.append(np.maximum(0,sd(P,A,B_)-r*Hh)+np.where(P[:,0]*q<-.02*Hh,9,0)+(9 if b in ban else 0))
    D=np.stack(D,1)/Hh; w=np.exp(-((D-D.min(1)[:,None])/.016)); w/=w.sum(1)[:,None]; w=smooth(L,w,12); w/=w.sum(1)[:,None]; return np.einsum('ni,nij->nj',w,np.stack(Q,1))
pit=lambda D:np.arctan2(D['an'][2]-D['ba'][2],D['an'][1]-D['ba'][1]); telapak=lambda S:float(np.clip(pit(BJ)-pit(S),0,.75))
b1=P1['body|co'].astype(float); T_=lambda n,j=0:P1['tulang|'+n][j].astype(float)
S1=dict(sh=T_('arm_stretch.l'),el=T_('forearm_stretch.l'),wr=T_('hand.l'),uj=b1[b1[:,0].argmax()].astype(float),hi=np.array([.08,-.01,1.112]),kn=T_('leg_stretch.l'),an=T_('foot.l'),ba=T_('toes_01.l'),ne=np.array([0,.02,1.655]))
for k in('sh','el','wr','hi','kn'): S1[k][1]=pusat(b1,S1[k][0],S1[k][2],.05)
S1['wr']=np.array([.505,pusat(b1,.505,1.255,.03),1.255])
# ---------- morph tubuh pria
mw=warp(b1,lapn(P1['body|tri'],len(b1)),S1); mt=P1['body|tri']; mn=normals(mw,mt); s0=np.vstack([mw,mw[mt].mean(1)]); sn=np.vstack([mn,mn[mt].mean(1)]); sn/=np.maximum(1e-9,np.linalg.norm(sn,axis=1))[:,None]; kt=cKDTree(s0)
wsum=lambda pred:bw[:,[i for i,n in enumerate(vg) if pred(n)]].sum(1); hw=np.clip(wsum(lambda n:any(s in n for s in('Head','Eye','Jaw','Teeth','Tongue','Facial'))),0,1); nk=wsum(lambda n:'Neck' in n)
tk=smooth(L0,wsum(lambda n:any(s in n for s in('Hand','Finger','Thumb','Index','Mid','Ring','Pinky','Toe','Foot'))),4); mask=((1-ss(smooth(L0,hw+.35*nk,6),.10,.95))*(1-np.clip(tk,0,1)))[:,None]; mi=cKDTree(base).query(base*[-1,1,1])[1]; dl=np.zeros_like(base)
for n in(40,30,20,12,8,6,5,4):
    cur=base+dl; cn=normals(cur,tri); dd,ii=kt.query(cur,k=16); w=1/(dd+.003)**2*np.clip((sn[ii]*cn[:,None]).sum(2),0,1)**2+1e-9; st=(s0[ii]*w[:,:,None]).sum(1)/w.sum(1)[:,None]-cur; st*=(np.exp(-(np.linalg.norm(st,axis=1)/.09)**2)*np.clip(w.sum(1)*1e-3,0,1))[:,None]; dl+=smooth(L0,st*mask,n)
dl=.5*(dl+dl[mi]*[-1,1,1]); dl=smooth(L0,dl,4)*mask
# sisa lekuk bawah dada: ratakan POSISI (bukan selisih) di dada, lalu tempel lagi ke permukaan sampel
dada=smooth(L0,((np.abs(base[:,0])<.17)&(base[:,2]>1.13)&(base[:,2]<1.42)&(base[:,1]<.03)).astype(float),5)[:,None]
for _ in range(6):
    for _ in range(14): dl+=dada*.6*((L0@(base+dl))-(base+dl))
    cur=base+dl; dd,ii=kt.query(cur,k=16); w=1/(dd+.006)**2; dl+=dada*smooth(L0,((s0[ii]*w[:,:,None]).sum(1)/w.sum(1)[:,None]-cur)*dada,3)
dl=.5*(dl+dl[mi]*[-1,1,1]); sel=smooth(L0,((np.abs(base[:,0])<.07)&(base[:,2]>.86)&(base[:,2]<.97)).astype(float),4)[:,None]
for _ in range(60): dl+=sel*.6*(L0@dl-dl)  # selangkangan: selisih dihaluskan supaya celana dalam ikut rapi
M=base+dl; bd=mask[:,0]>.6; print('BADAN PRIA maks %.0f mm, sisa median %.1f mm p95 %.1f mm'%(1e3*np.linalg.norm(dl,axis=1).max(),1e3*np.median(kt.query(M[bd])[0]),1e3*np.percentile(kt.query(M[bd])[0],95)))
np.savez('work/pria.npz',**{'cus|male_body|CC_Base_Body':dl.astype('f4')})
# ---------- baju
hd=np.load('work/faces.npz')['cus|head_pria1|CC_Base_Body']; Mh=M+hd; R.base=M; R._mk.clear(); Mn=normals(M,tri); MT=cKDTree(M); out={}; meta={}; F1='work/pria/1/Male Outfit DL/textures/'; os.makedirs('work/fittex',exist_ok=True)
lengan=np.array([any(s in n for s in('Upperarm','Forearm','Hand','Thumb','Index','Mid','Ring','Pinky','Elbow')) for n in vg])[bw.argmax(1)]; BD=np.where(~lengan)[0]; MT2=cKDTree(M[BD])
def simpan(item,parts,foot=None,kaku=False):
    mt=[]
    for nm,p,t,uv,tex,badan in parts:
        n=f'{item}-{nm}'; T2,ix=(MT2,BD) if badan else (MT,np.arange(len(M)))
        if kaku: R.base=Mh; R._mk.clear(); p=R.jahit(p,t,(1,0,0),False); R.base=M; R._mk.clear()  # topi & masker dipasang ke kepala pria 1
        q,ii=T2.query(p,k=40); ii=ix[ii[:,::4]]; w=1/(q[:,::4]+.006)**2; w/=w.sum(1)[:,None]; x=p-((dl+hd if kaku else dl)[ii]*w[:,:,None]).sum(1)
        if kaku: bi=np.zeros((len(p),4),'i2'); bi[:,0]=vg.index('CC_Base_Head'); bW=np.tile([1.,0,0,0],(len(p),1))
        else:
            q,i2=T2.query(p,k=48); a=ix[i2[:,::4]]; v=1/(q[:,::4]+.006)**2; v/=v.sum(1)[:,None]; sw=smooth(lapn(t,len(p)),(bw[a]*v[:,:,None]).sum(1),10); bi=np.argsort(-sw,1)[:,:4]; bW=np.take_along_axis(sw,bi,1); bW/=np.maximum(1e-6,bW.sum(1))[:,None]
        for k,v in dict(co=x.astype('f4'),tri=t.astype('i4'),uv=uv,mi=np.zeros(len(t),'i2'),bi=bi.astype('i2'),bw=bW.astype('f4'),fi=ii.astype('i4'),fw=w.astype('f4')).items(): out[n+'|'+k]=v
        mats={}
        for ch,f in tex.items(): g=f'{nm}__{ch}.bin'; shutil.copy(f,'work/fittex/'+g); mats[ch]=g
        h=R.tinggi(p,0)[0]; print(f'{n:32s} tri {len(t):6d} jarak {1e3*np.median(h):4.0f} mm tembus {100*(h<0).mean():.1f}%'); mt.append(dict(name=n,mats=[mats]))
    meta[item]=dict(parts=mt,foot=foot,**({'rigid':True} if kaku else {}))
def baju1(k,atur,sep=False):
    c=P1[k+'|co'].astype(float); t=P1[k+'|tri']; p=warp(c,lapn(t,len(c)),S1,('el','wr','uj') if k in('teshert','pants') else ('an','ba') if k=='sneakers' and 0 else ())
    if sep: p=R.ukuran_sepatu(p,(.112,.232))
    if k in('sneakers','necklace'): return R.jahit(p,t,atur,sep),t,P1[k+'|uv']
    # las titik kembar supaya kain tidak terbuka di jahitan UV
    return R.jahit(p,t,atur,sep),t,P1[k+'|uv']
C=lambda f:{'color':F1+f}
if __name__=='__main__':
    ph=np.load('work/pria_kepala.npz'); tank=baju1('teshert',(.35,6,0)); jaket=baju1('jacket',(.8,6,1.0)); jeans=baju1('pants',(.8,6,0)); sep=baju1('sneakers',(.3,0,0),True); kal=baju1('necklace',(.35,6,0)); sar=baju1('glove',(.35,0,0))
    q=tank[0].copy(); h,D=R.tinggi(q,6); tank=(q+D*(.0045*np.clip((.012-h)/.006,0,1))[:,None],)+tank[1:]  # mesh sangat jarang: beri ruang untuk baju dalam
    simpan('top_tank',[('priatank',*tank,{'color':'work/pria/putih.png'},True)]) if Image.new('RGB',(64,64),(226,228,232)).save('work/pria/putih.png') is None else 0
    q=kal[0].copy(); h,D=R.tinggi(q,6); kal=(q+D*(.0075*np.clip((1.50-q[:,2])/.03,0,1))[:,None],)+kal[1:]  # rantai di atas kaus
    simpan('skirt_jaket',[('priajaket',*jaket,C('Jacket_D.png'),False)]); simpan('bottom_street',[('priajeans',*jeans,{'color':'work/pria/1/Male Outfit DL/Pants_D (1).png'},True)]); simpan('shoes_street',[('priasepatu',*sep,C('Shose_D.png'),True)],foot=telapak(S1))
    simpan('neck_kalung',[('priakalung',*kal,C('NECKLACE_D.png'),True)]); simpan('glove_street',[('priasarung',*sar,C('Glove_D.png'),False)])
    for it,k,f in(('hat_street','topi','Cape_D.png'),('mask_street','masker','MASK_D.png')): simpan(it,[('pria'+k,ph['pria1|'+k].astype(float),ph['pria1tri|'+k],ph['pria1uv|'+k],C(f),True)],kaku=True)
    # ---------- sampel 2: satu set mantel bangsawan
    c,t,uv,Cw,ku,ra=pecah('ringan'); m2=c[t].mean(1); c,t,uv=potong(c,t,uv,~ku&~ra&~((m2[:,2]>1.53)&(m2[:,1]<-.05)&(np.abs(m2[:,0])<.05)),60)
    def ten(a,lo,hi): q=c[(np.abs(c[:,0]-a)<.012)&(c[:,2]>lo)&(c[:,2]<hi)]; return np.array([a,(q[:,1].min()+q[:,1].max())/2,(q[:,2].min()+q[:,2].max())/2])
    def kaki(z): q=c[(np.abs(c[:,2]-z)<.012)&(c[:,0]>.02)&(c[:,0]<.19)]; return np.array([(q[:,0].min()+q[:,0].max())/2,(q[:,1].min()+q[:,1].max())/2,z])
    a,b=ten(.30,1.2,1.6),ten(.46,1.1,1.5); mz=(b[2]-a[2])/.16; sh=np.array([.165,a[1],a[2]+mz*(.165-.30)]); ka,kb=kaki(.30),kaki(.12); S=dict(sh=sh,el=ten(.345,1.2,1.6),wr=ten(.545,1.05,1.4),uj=c[c[:,0].argmax()],hi=np.array([.085,0,.985]),kn=np.array([.093,-.005,.52]),an=np.array([kb[0],kb[1]+.01,.115]),ne=np.array([0,.02,1.53])); f=c[(c[:,2]<.09)&(c[:,0]>0)]; S['ba']=np.array([kb[0],f[:,1].min()+.27*np.ptp(f[:,1]),.035])
    p=warp(c,lapn(t,len(c)),S); p=R.jahit(p,t,(.75,6,.97),False); simpan('set_bangsawan',[('priamantel',p,t,uv,{'color':'work/pria/2/Boy_02_basecolor.jpg','normal':'work/pria/2/Boy_02_normal.jpg'},False)],foot=telapak(S))
    np.savez('work/outfits_pria.npz',**out); json.dump(dict(items=meta,vg=vg),open('work/outfits_pria.json','w'))
