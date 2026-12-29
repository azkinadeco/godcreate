"""Tahap 2 (python3 + numpy + scipy): work/*.npz -> work/build.npz
Basis = 50% Wild (realistis) + 50% Grace (stylized) untuk kepala, tubuh Wild.
Semua koordinat: meter, Z atas, wajah menghadap -Y. Kiri karakter = +X."""
import numpy as np, json, os
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, diags
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
G,W,Di=[np.load(f'work/{n}.npz') for n in('grace','wild','diana')]
gi,wi,di=[json.load(open(f'work/{n}.json')) for n in('grace','wild','diana')]
B='CC_Base_Body'; wb=W[B+'|co'].astype(float); gb=G[B+'|co'].astype(float); tri=W[B+'|tri']; N=len(wb)
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def lap(tri,n):
    e=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]); e=np.vstack([e,e[:,::-1]])
    A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr(); A.data[:]=1
    return diags(1/np.maximum(1,np.asarray(A.sum(1)).ravel()))@A
def normals(co,tri):
    f=np.cross(co[tri[:,1]]-co[tri[:,0]],co[tri[:,2]]-co[tri[:,0]]); n=np.zeros_like(co)
    for i in range(3): np.add.at(n,tri[:,i],f)
    return n/np.maximum(1e-12,np.linalg.norm(n,axis=1))[:,None]
L=lap(tri,N)
def smooth(x,it,k=.6):
    for _ in range(it): x=(1-k)*x+k*(L@x)
    return x
def wsum(d,info,obj,pred): return d[obj+'|w'][:,[i for i,n in enumerate(info[obj]['vg']) if pred(n)]].sum(1)
def fit(a,b,w=None):  # similarity b ~ s R a + t
    w=np.ones(len(a)) if w is None else w; w=w/w.sum(); ca,cb=w@a,w@b; H=((a-ca)*w[:,None]).T@(b-cb)
    U,S,V=np.linalg.svd(H); D=np.diag([1,1,np.sign(np.linalg.det(V.T@U.T))]); R=V.T@D@U.T
    s=(S*np.diag(D)).sum()/(w@((a-ca)**2).sum(1)); return s,R,cb-s*R@ca
# ---------- KEPALA
headbones=lambda n: any(s in n for s in('Head','Eye','Jaw','Teeth','Tongue','Facial'))
hw=np.clip(wsum(W,wi,B,headbones),0,1); neck=wsum(W,wi,B,lambda n:'Neck' in n)
s,R,t=fit(gb,wb,hw+.5*neck); print('grace->wild head scale',s)
g2w=lambda p:(s*(R@p.T)).T+t
mask=smooth(ss(hw,.25,.95),6)[:,None]
styl=(g2w(gb)-wb)*mask; print('stylize max mm',1e3*np.linalg.norm(styl,axis=1).max())
base=wb+.5*styl
parts={}  # nama -> (basis, delta stylize)
for o in('CC_Base_Eye','CC_Base_Teeth','CC_Base_Tongue'):
    a=W[o+'|co'].astype(float); d=g2w(G[o+'|co'].astype(float))-a; parts[o]=(a+.5*d,d)
custom={'face_stylize':{B:.5*styl,**{o:.5*d for o,(a,d) in parts.items()}}}
# ekspresi: rata-rata kedua kepala (linear -> tepat pada Basis)
Kw=lambda k:W[f'{B}|k|{k}'].astype(float)
def Kg(k):
    k=k.replace('Tight-O','Tight_O'); q=f'{B}|k|{k}'; return (s*(R@G[q].astype(float).T)).T if q in G.files else None
expr={}
for new,k in dict(blink_l='Eye_Blink_L',blink_r='Eye_Blink_R',wide_l='Eye_Wide_L',wide_r='Eye_Wide_R',squint_l='Eye_Squint_L',squint_r='Eye_Squint_R',brow_up_l='Brow_Raise_L',brow_up_r='Brow_Raise_R',brow_inner_l='Brow_Raise_Inner_L',brow_inner_r='Brow_Raise_Inner_R',brow_down_l='Brow_Drop_L',brow_down_r='Brow_Drop_R',smile='Mouth_Smile',smile_l='Mouth_Smile_L',frown='Mouth_Frown',cheek_l='Cheek_Raise_L',cheek_r='Cheek_Raise_R',sneer='Nose_Scrunch',pucker='Mouth_Pucker',v_aa='Open',v_oh='Tight-O',v_ee='Wide',v_mbp='Explosive',v_fv='Dental_Lip',v_open='Lip_Open').items():
    a,b=Kw(k),Kg(k); expr[new]=(a if b is None else .5*(a+b))*mask
# ---------- SLIDER WAJAH (medan spasial di sekitar landmark)
eye=parts['CC_Base_Eye'][0]; eL=eye[eye[:,0]>0].mean(0); eR=eL*[-1,1,1]
er=np.ptp(eye[eye[:,0]>0],axis=0).max()/2
mag=lambda d:np.linalg.norm(d,axis=1)
face=(base[:,1]<eL[1]+.02)&(mag(styl)>0)
lips=mag(expr['pucker'])>.55*mag(expr['pucker']).max(); mouth=np.median(base[lips],0)*[0,1,1]; mhalf=np.abs(base[lips][:,0]).max()
cen=np.where((np.abs(base[:,0])<.012)&(hw>.9)&(base[:,2]>mouth[2]+.006)&(base[:,2]<eL[2]))[0]
tip=base[cen[base[cen,1].argmin()]]*[0,1,1]
cf=np.where((np.abs(base[:,0])<.01)&(hw>.5)&(base[:,2]<mouth[2]-.015)&(base[:,2]>mouth[2]-.07)&(base[:,1]<mouth[1]+.035))[0]
chin=base[cf[base[cf,2].argmin()]]*[0,1,1]
hv=np.where(hw>.9)[0]; top=base[hv,2].max(); earz=eL[2]-.015
ear_i=hv[(np.abs(base[hv,2]-earz)<.03)&(base[hv,1]>eL[1]+.04)]; earx=np.abs(base[ear_i,0]).max()
earv=hv[(np.abs(base[hv,0])>earx-.022)&(np.abs(base[hv,2]-earz)<.05)&(base[hv,1]>eL[1]+.035)]; earc=np.abs(base[earv]).mean(0)*[1,0,1]+[0,base[earv,1].mean(),0]
LM=dict(eye=eL,eye_r=er,mouth=mouth,mhalf=mhalf,nose=tip,chin=chin,top=top,ear=earc); print({k:np.round(v,3).tolist() for k,v in LM.items()})
g=lambda p,c,sig:np.exp(-(((p-c)/np.asarray(sig))**2).sum(1)/2)[:,None]
X,Y,Z=np.eye(3)
def pair(f):  # f(p,c,side)
    return lambda p:f(p,eL,1)*(p[:,:1]>=0)+f(p,eR,-1)*(p[:,:1]<0)
sg=lambda p:np.tanh(p[:,:1]/.006); front=lambda p:1-ss(p[:,1:2],eL[1]+.02,eL[1]+.075)
es=(er*1.15,.03,er*.95)
F={
 'eye_size':pair(lambda p,c,q:.22*(p-c)*g(p,c,es)),
 'eye_width':pair(lambda p,c,q:.22*(p-c)*X*g(p,c,es)),
 'eye_height':pair(lambda p,c,q:.28*(p-c)*Z*g(p,c,es)),
 'eye_spacing':pair(lambda p,c,q:.005*q*X*g(p,c,(.017,.03,.018))),
 'eye_pos_y':pair(lambda p,c,q:.007*Z*g(p,c,(.022,.03,.018))),
 'eye_tilt':pair(lambda p,c,q:.20*q*(p-c)[:,:1]*Z*g(p,c,(.02,.03,.014))),
 'eye_depth':pair(lambda p,c,q:.004*Y*g(p,c,(.018,.03,.016))),
 'brow_height':pair(lambda p,c,q:.006*Z*g(p,c+[0,-.01,er+.009],(.024,.03,.008))),
 'brow_ridge':pair(lambda p,c,q:-.004*Y*g(p,c+[0,-.01,er+.006],(.024,.03,.008))),
 'nose_width':lambda p:.28*p*X*g(p,tip+[0,.008,0],(.014,.02,.012)),
 'nose_length':lambda p:-.006*Z*g(p,tip,(.013,.018,.012)),
 'nose_tip_out':lambda p:-.007*Y*g(p,tip,(.011,.02,.011)),
 'nose_tip_up':lambda p:(.005*Z)*g(p,tip,(.009,.014,.008)),
 'nose_bridge':lambda p:-.005*Y*g(p,[0,tip[1]+.015,(tip[2]+eL[2])/2+.006],(.007,.025,.014)),
 'mouth_width':lambda p:.22*p*X*g(p,mouth,(.026,.03,.012)),
 'mouth_pos_y':lambda p:.006*Z*g(p,mouth,(.028,.03,.011)),
 'lip_full':lambda p:((p-mouth)*Z*.32-.0028*Y)*g(p,mouth,(.021,.02,.0075)),
 'lip_upper':lambda p:(.0022*Z-.0015*Y)*g(p,mouth+[0,0,.005],(.018,.02,.004)),
 'lip_lower':lambda p:(-.0022*Z-.0018*Y)*g(p,mouth-[0,0,.006],(.018,.02,.004)),
 'mouth_corner':lambda p:.0035*Z*np.exp(-((np.abs(p[:,:1])-mhalf)/.007)**2/2)*np.exp(-((p[:,2:]-mouth[2])/.008)**2/2)*front(p),
 'jaw_width':lambda p:.010*sg(p)*X*np.exp(-((p[:,2:]-(mouth[2]-.008))/.022)**2/2)*ss(np.abs(p[:,:1]),.012,.045)*(1-ss(p[:,1:2],eL[1]+.055,eL[1]+.085)),
 'chin_length':lambda p:-.010*Z*g(p,chin,(.030,.035,.016)),
 'chin_width':lambda p:.30*p*X*g(p,chin,(.022,.03,.014)),
 'chin_out':lambda p:-.007*Y*g(p,chin,(.018,.03,.013)),
 'cheek_full':lambda p:(.006*sg(p)*X-.005*Y)*np.exp(-((np.abs(p[:,:1])-.036)/.016)**2/2)*np.exp(-((p[:,2:]-(mouth[2]+.012))/.018)**2/2)*front(p),
 'cheekbone':lambda p:(.006*sg(p)*X-.002*Y)*np.exp(-((np.abs(p[:,:1])-.048)/.014)**2/2)*np.exp(-((p[:,2:]-(eL[2]-.024))/.012)**2/2)*front(p),
 'face_width':lambda p:.07*p*X*ss(p[:,2:],chin[2]-.03,chin[2]+.04),
 'face_length':lambda p:.07*(p[:,2:]-eL[2])*Z*ss(p[:,2:],chin[2]-.03,chin[2]+.02),
 'forehead':lambda p:-.006*Y*g(p,[0,eL[1]-.02,(top+eL[2])/2+.01],(.05,.05,.025)),
}
def earf(kind):
    def f(p):
        c=earc*np.where(p[:,:1]>=0,1,-1)**np.array([1,0,0]); r=p-c; m=ss(np.abs(p[:,:1]),earx-.024,earx-.010)*np.exp(-(r[:,2:]/.045)**4)*np.exp(-(r[:,1:2]/.04)**4)
        if kind=='size': return .35*r*m
        up=ss(r[:,2:],.0,.035); return m*up*(.045*Z+.030*Y+.022*np.sign(p[:,:1])*X)
    return f
F['ear_size']=earf('size'); F['ear_elf']=earf('elf')
fm=ss(hw,.5,.98)[:,None]
bald_eye={'eye_size','eye_spacing','eye_pos_y','eye_depth','face_width','face_length'}
for k,f in F.items():
    d={B:f(base)*fm}
    if k in bald_eye:  # bola mata ikut
        e=eye; c=np.where(e[:,:1]>=0,1,-1)*np.array([eL[0],0,0])+[0,eL[1],eL[2]]
        # geser rigid + skala seragam supaya iris tetap bulat
        cu=np.array([eL,eR]); dc=f(cu+1e-9); sh=np.where(e[:,:1]>=0,dc[0],dc[1])
        d['CC_Base_Eye']=sh+(.16*(e-c) if k=='eye_size' else 0)
    if k in('face_width','face_length','mouth_pos_y'):
        for o in('CC_Base_Teeth','CC_Base_Tongue'): d[o]=f(parts[o][0])
    custom[k]=d
# ---------- TUBUH: transfer dari Diana
dc=Di['Body|co'].astype(float); dt=Di['Body|tri']; dvg=di['Body']['vg']; dw=Di['Body|w']
wB={k:np.array(v[0]) for k,v in wi['bones'].items()}; dB={k:(np.array(v[0]),np.array(v[1])) for k,v in di['bones'].items()}
def seg(a0,a1,b0,b1):  # affine limb: rotasi sumbu + skala panjang
    u=(a1-a0);v=(b1-b0);lu,lv=np.linalg.norm(u),np.linalg.norm(v);u,v=u/lu,v/lv
    c=np.cross(u,v);d=u@v;K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]);Rm=np.eye(3)+K+K@K/(1+d)
    return Rm@(np.eye(3)+(lv/lu-1)*np.outer(u,u)),Rm,b0,a0
T={}
za,zb=1.025,1.531; wa,wz=wB['CC_Base_L_Thigh'][2],wB['CC_Base_L_Clavicle'][2]
A=np.diag([.98,1,(wz-wa)/(zb-za)]); T['torso']=(A,np.eye(3),np.array([0,.03,wa]),np.array([0,0,za]))
s_=lambda q,x:np.array(x)*[q,1,1]
for S,q,X_ in(('L',1,'L'),('R',-1,'R')):
    J=lambda n:dB[n+'.'+S][0]; K_=lambda n:wB[f'CC_Base_{X_}_{n}']
    T['ua'+S]=seg(J('upper_arm.bend.twk'),J('forearm.bend.twk'),K_('UpperarmTwist01'),K_('ForearmTwist01'))
    T['fa'+S]=seg(J('forearm.bend.twk'),J('hand.twk'),K_('ForearmTwist01'),K_('Hand'))
    T['ha'+S]=seg(J('hand.twk'),dB['hand.twk.'+S][1],K_('Hand'),np.array(wi['bones'][f'CC_Base_{X_}_Hand'][1]))
    T['th'+S]=seg(J('thigh.bend.twk'),J('shin.bend.twk'),K_('Thigh'),K_('Calf'))
    T['sh'+S]=seg(J('shin.bend.twk'),J('foot.twk'),K_('Calf'),K_('Foot'))
    T['fo'+S]=seg(J('foot.twk'),J('toe'),K_('Foot'),K_('ToeBase'))
hs=.95; T['head']=(np.eye(3)*hs,np.eye(3),wB['CC_Base_Head'],dB['head'][0])
def cls(n):
    S='L' if n.endswith('.L') else 'R'
    for p,k in(('upper_arm','ua'),('forearm','fa'),('thigh','th'),('shin','sh')):
        if n.startswith(p): return k+S
    if n.startswith(('hand','f_','palm','thumb')): return 'ha'+S
    if n.startswith(('foot','toe','tarsal','small_toe','big_toe')): return 'fo'+S
    if n.startswith(('hip','spine','chest','pelvis','clavicle','pectoral','butt')): return 'torso'
    if n.startswith('neck') or n=='head': return 'head'
    if any(x in n for x in('Labi','Vag','vag','Clit','Rect','Colon','Graft','Rigid','pussy','anus')): return None
    return 'head'
keys=list(T); CW=np.zeros((len(dc),len(keys))); bad=np.zeros(len(dc))
for j,n in enumerate(dvg):
    if 'JCM' in n: continue
    c=cls(n)
    if c is None: bad+=dw[:,j]*(n!='Rigidity')
    else: CW[:,keys.index(c)]+=dw[:,j]
good=(CW.sum(1)>.2)&(bad<.02); CW/=np.maximum(1e-6,CW.sum(1))[:,None]
warp=np.zeros_like(dc); Rb=np.zeros((len(dc),3,3))
for j,k in enumerate(keys):
    M,Rm,o,a=T[k]; warp+=CW[:,j,None]*((dc-a)@M.T+o); Rb+=CW[:,j,None,None]*Rm
# samakan kedalaman torso per irisan tinggi
tw=wsum(W,wi,B,lambda n:any(s in n for s in('Spine','Waist','Pelvis','Hip','Breast','Clavicle')))
dtw=CW[:,keys.index('torso')]; zs=np.linspace(wa-.05,wz+.03,14); o=[]
for z in zs:
    a=wb[(np.abs(wb[:,2]-z)<.02)&(tw>.6)&(np.abs(wb[:,0])<.1),1]; b=warp[(np.abs(warp[:,2]-z)<.02)&(dtw>.6)&good&(np.abs(warp[:,0])<.1),1]
    o.append((a.min(),a.max(),b.min(),b.max()))
o=np.array(o); lo,hi,blo,bhi=[np.interp(warp[:,2],zs,o[:,i]) for i in range(4)]
ny=lo+(warp[:,1]-blo)/(bhi-blo)*(hi-lo); warp[:,1]+=dtw*(ny-warp[:,1])
dn=normals(warp,dt); wn=normals(wb,tri); gd=np.where(good)[0]; kt=cKDTree(warp[gd]); dist,idx=kt.query(wb,k=24); idx=gd[idx]
w_=1/(dist+.002)**2*np.clip((dn[idx]*wn[:,None]).sum(2),0,1)**2+1e-9; w_/=w_.sum(1)[:,None]
bodyV=hw<.3; print('jarak transfer mm median/95%',1e3*np.median(dist[bodyV,0]),1e3*np.percentile(dist[bodyV,0],95))
mt=cKDTree(wb); md,mi=mt.query(wb*[-1,1,1]); print('simetri mm',1e3*md.max())
hand=smooth(wsum(W,wi,B,lambda n:any(s in n for s in('Hand','Finger','Thumb','Index','Mid','Ring','Pinky','Toe','Foot'))),4)
bm=(1-ss(smooth(hw+.6*neck,6),.05,.9))*(1-np.clip(hand,0,1)); bm=bm[:,None]
ren=dict(body_heavy='FBMHeavy',body_thin='FBMThin',body_skinny='FBMEmaciated',body_curvy='FBMVoluptuous',body_pear='FBMPearFigure',body_tone='FBMBodyTone',body_fit='FBMFitnessSize',body_muscle='FBMBodybuilderSize',bust_size='PBMBreastsSize',bust_small='PBMBreastsSmall',bust_flat='PBMBreastsGone',bust_natural='PBMBreastsNatural',bust_width='PBMBreastsDiameter',waist='PBMWaistWidth',hips='PBMHipSize',glutes='PBMGlutesSize',thighs='PBMThighsSize',calves='PBMCalvesSize',shoulders='PBMShouldersSize',neck='PBMNeckSize',upper_arms='PBMUpperArmsSize',forearms='PBMForearmsSize',belly='PBMStomachDepth',love_handles='PBMLoveHandles',ribcage='PBMRibcageSize')
for new,k in ren.items():
    q='Body|k|'+k
    if q not in Di.files: print('LEWAT',k); continue
    d=np.einsum('nij,nj->ni',Rb,Di[q].astype(float)); d=(d[idx]*w_[:,:,None]).sum(1); d=smooth(d,10)
    d=.5*(d+d[mi]*[-1,1,1]); custom[new]={B:d*(1 if new=='neck' else bm)}
# ---------- dada: kelancipan & naik-turun (tidak ada di Diana). Puncak dibaca dari tubuh dasar
dz=np.where((np.abs(base[:,0])<.15)&(base[:,2]>1.20)&(base[:,2]<1.42))[0]; pk=base[dz[base[dz,1].argmin()]]*1.; pk[0]=abs(pk[0]); depan=(1-ss(base[:,1:2],pk[1]+.075,pk[1]+.135))
def dada(sig,geser=(0,0,0)): return sum(np.exp(-((((base-(pk+geser)*[q,1,1])/sig)**2).sum(1)/2)) for q in(1,-1))[:,None]*depan
d=-.030*Y*dada((.026,.060,.026))+.012*Y*dada((.055,.08,.055)); d=smooth(d,3); custom['bust_point']={B:.5*(d+d[mi]*[-1,1,1])*bm}
d=(.040*Z-.004*Y)*np.minimum(1,dada((.052,.10,.050),(0,0,-.012))); d=smooth(d,10); custom['bust_lift']={B:.5*(d+d[mi]*[-1,1,1])*bm}
# ---------- bentuk tubuh awal dari karakter lain
d=(warp[idx]*w_[:,:,None]).sum(1)-wb; d=np.clip(smooth(d,12),-.03,.03); d=.5*(d+d[mi]*[-1,1,1]); custom['body_diana']={B:d*bm}
# ---------- PAKAIAN & RAMBUT: ikut kulit
def follow(p,ref,k):
    dd,ii=cKDTree(ref).query(p,k=k); w=1/(dd+.004)**2; return ii,w/w.sum(1)[:,None]
def apply(ii,w,d): return (d[ii]*w[:,:,None]).sum(1)
def rewrap(p,a,b,k=24):  # pindahkan garmen dari tubuh a ke b (vertex korespondensi) + rotasi lokal
    dd,ii=cKDTree(a).query(p,k=k); out=np.empty_like(p)
    for i in range(len(p)):
        s1,R1,t1=fit(a[ii[i]],b[ii[i]],1/(dd[i]+.01)**2); s1=np.clip(s1,.85,1.25); w=1/(dd[i]+.01)**2; w/=w.sum(); out[i]=s1*R1@(p[i]-w@a[ii[i]])+w@b[ii[i]]
    return out
out={}; geo={}
items=[(W,wi,'wild',o,0) for o in('Bang','Bun','Hair_Base','Real_Hair','Female_Angled','CC_Base_EyeOcclusion','CC_Base_TearLine','Dress','Pants','Spaghetti_strap_Top','Strip','High_heels')]+[(G,gi,'grace',o,1) for o in('CC_Base_Hair','CC_Base_Cloth','CC_Base_Shoes_Left','CC_Base_Shoes_Right')]
for d,inf,src,o,isg in items:
    p=d[o+'|co'].astype(float); hair='air' in o or o in('Bang','Bun')
    if isg: p=g2w(p)+0 if hair else rewrap(p,gb,wb)
    kk=40 if hair else 10
    if isg and hair: ii,w=follow(p,g2w(gb),kk); p=p-.5*apply(ii,w,styl); 
    else: ii,w=follow(p,wb,kk); p=p+.5*apply(ii,w,styl)
    if not hair and 'Eye' not in o and 'Tear' not in o:  # dorong garmen keluar dari kulit (min 3.5 mm)
        bn=normals(base,tri); kb_=cKDTree(base)
        for _ in range(3):
            q,qi=kb_.query(p,k=4); ww=1/(q+.002); ww/=ww.sum(1)[:,None]; nn=(bn[qi]*ww[:,:,None]).sum(1); h=((p-(base[qi]*ww[:,:,None]).sum(1))*nn).sum(1)
            p=p+nn*(np.where((h<.0035)&(q[:,0]<.03),.0035-h,0))[:,None]
    geo[src+':'+o]=p.astype('f4')
    ii,w=follow(p,base,8 if o!='CC_Base_EyeOcclusion' else 6); out[src+':'+o+'|fi']=ii.astype('i4'); out[src+':'+o+'|fw']=w.astype('f4')
geo.update({'wild:'+B:base.astype('f4'),**{'wild:'+o:a.astype('f4') for o,(a,_) in parts.items()}})
for k,v in geo.items(): out['geo|'+k]=v
for k,d in expr.items(): out['expr|'+k]=d.astype('f4')
for k,v in custom.items():
    for o,d in v.items(): out[f'cus|{k}|{o}']=d.astype('f4')
np.savez('work/build.npz',**out); json.dump(dict(landmarks={k:np.asarray(v).tolist() for k,v in LM.items()}),open('work/landmarks.json','w'))
for k,v in custom.items(): print(f'{k:14s} max {1e3*mag(v[B]).max():6.1f}mm  verts {(mag(v[B])>1e-4).sum()}')
