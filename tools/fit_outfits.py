"""Pasang garmen karakter statis ke base TANPA merobek mesh. work/fit_*.npz -> work/outfits_fit.npz + .json
1) LBS per segmen sendi, bobot dihaluskan di atas mesh garmen. 2) Dorongan keluar dihitung di KULIT lalu dihaluskan, jadi semua lapisan bergerak bersama.
Sendi J: piksel di work/joints.png (x,y) sisi kanan gambar; panel 400x520, y=510 lantai, 490 px = tinggi."""
import numpy as np, json, os
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, diags
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
W=np.load('work/wild.npz'); wi=json.load(open('work/wild.json')); Z=np.load('work/build.npz'); B='CC_Base_Body'; base=Z['geo|wild:'+B].astype(float); tri=W[B+'|tri']; bw=W[B+'|w']; vg=wi[B]['vg']; bb={k:np.array(v[0]) for k,v in wi['bones'].items()}
def lap(t,n):
    e=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); e=np.vstack([e,e[:,::-1]]); A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr(); A.data[:]=1; s=np.asarray(A.sum(1)).ravel(); return diags(1/np.maximum(1,s))@A+diags((s==0).astype(float))
def smooth(L,x,n,k=.6):
    for _ in range(n): x=(1-k)*x+k*(L@x)
    return x
def normals(co,t):
    f=np.cross(co[t[:,1]]-co[t[:,0]],co[t[:,2]]-co[t[:,0]]); n=np.zeros_like(co); [np.add.at(n,t[:,i],f) for i in range(3)]; return n/np.maximum(1e-12,np.linalg.norm(n,axis=1))[:,None]
LB=lap(tri,len(base)); bn=normals(base,tri); bt=cKDTree(base)
# sendi: bahu siku pergelangan pinggul lutut mata_kaki leher
J={'rainy':[(241,112),(274,160),(306,207),(222,226),(238,332),(243,460),(200,94)],'seori':[(236,95),(276,158),(318,218),(222,222),(226,335),(228,462),(200,80)],'tachy':[(238,134),(260,190),(278,238),(220,250),(226,356),(228,474),(200,118)],
'bunny':[(236,130),(287,160),(326,182),(220,245),(224,350),(226,470),(200,112)],'fallout':[(236,112),(280,160),(332,210),(222,228),(236,338),(248,456),(200,88)],'freya':[(238,112),(286,168),(342,232),(224,232),(234,348),(238,466),(200,94)],
'fat':[(238,112),(304,148),(366,182),(224,232),(226,348),(228,468),(200,94)],'warrior':[(242,112),(276,162),(305,205),(222,238),(236,350),(240,470),(200,92)],'ayane':[(244,96),(288,160),(334,222),(226,222),(232,345),(238,470),(200,72)]}
GAR={'rainy':dict(top_rainy=['shirt'],bottom_rainy=['pant'],shoes_rainy=['boot']),'fallout':dict(skirt_ranger=['overcoat'],top_ranger=['chestarmor','rope'],bottom_ranger=['jean'],shoes_ranger=['shoes']),'seori':dict(set_seori=['shirt','shirt_in','pant','pant_in','sock','head.002','coat','coatout']),'tachy':dict(set_tachy=['shirt','dress','acc']),
'bunny':dict(set_bunny=['shirt','shirt_part','dress','sock']),'freya':dict(set_freya=['top','skirt','stockings']),'fat':dict(set_sweater=['top','stockings']),'warrior':dict(set_warrior=['armor','armor.001','armor.002']),'ayane':dict(set_ayane=['lowbody','upbody','arm'])}
TIGHT={'bottom_rainy','bottom_ranger'}
tb=np.array([.083,-.02,.075]); BJ=dict(sh=bb['CC_Base_L_UpperarmTwist01'],el=bb['CC_Base_L_ForearmTwist01'],wr=bb['CC_Base_L_Hand'],hi=bb['CC_Base_L_Thigh'],kn=bb['CC_Base_L_Calf'],an=bb['CC_Base_L_Foot'],ba=bb['CC_Base_L_ToeBase'],ne=bb['CC_Base_NeckTwist01'])
def ycen(P,x,z,r): q=P[(np.abs(P[:,0]-x)<r)&(np.abs(P[:,2]-z)<r*.7),1]; return (np.percentile(q,4)+np.percentile(q,96))/2 if len(q)>12 else None
BY={k:ycen(base,v[0],v[2],.05) for k,v in BJ.items()}
for k in('sh','el','wr','hi','kn','ne'): BJ[k]=np.array([BJ[k][0],BY[k] if BY[k] is not None else BJ[k][1],BJ[k][2]])
def rot(u,v): u=u/np.linalg.norm(u);v=v/np.linalg.norm(v);c=np.cross(u,v);K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]); return np.eye(3)+K+K@K/(1+u@v)
def sd(P,a,b): t=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1)[:,None]; return np.linalg.norm(P-a-t*(b-a),axis=1)
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
out={}; meta={}
import sys, subprocess
if len(sys.argv)<2:  # induk: 2 proses paralel, lalu gabung
    A,Bk=['seori','fallout','bunny','freya'],['tachy','warrior','ayane','rainy','fat']; ps=[subprocess.Popen([sys.executable,__file__,str(n),*x],stdout=open(f'work/fitlog{n}.txt','w'),stderr=subprocess.STDOUT) for n,x in enumerate((A,Bk))]; rc=[p.wait() for p in ps]
    for n in(0,1): print(open(f'work/fitlog{n}.txt').read())
    if any(rc): sys.exit('GAGAL: fit_outfits')
    for n in(0,1): out.update(np.load(f'work/fitpart{n}.npz')); m_=json.load(open(f'work/fitpart{n}.json')); meta.update(m_['items'])
    np.savez('work/outfits_fit.npz',**out); json.dump(dict(items=meta,vg=vg),open('work/outfits_fit.json','w')); sys.exit()
PART=sys.argv[1]; J={k:v for k,v in J.items() if k in sys.argv[2:]}
for i,px in J.items():
    d=np.load(f'work/fit_{i}.npz'); info=json.load(open(f'work/fit_{i}.json')); names=[k[:-3] for k in d.files if k.endswith('|co')]; al=np.vstack([d[k+'|co'] for k in names]).astype(float); z0,z1=al[:,2].min(),al[:,2].max(); H=z1-z0; cx0=np.median(al[:,0]); cx=np.median(np.vstack([d[k+'|co'] for k in names if k.startswith(('body','head'))])[:,0])  # pusat badan, bukan pusat mantel
    ref=np.vstack([d[k+'|co'] for k in names if any(s in k for s in('body','pant','jean','head','shirt','sock','stocking','boot','shoe'))and 'coat' not in k]).astype(float)-[cx,0,0]
    S={}
    for k,(x,y) in zip(('sh','el','wr','hi','kn','an','ne'),px):
        X=(x-200)/490*H+cx0-cx; Zz=z0+(510-y)/490*H; yc=ycen(ref,X,Zz,.03*H); S[k]=np.array([X,yc if yc is not None else np.nan,Zz])
    for k in S:
        if np.isnan(S[k][1]): S[k][1]=np.nanmean([S[q][1] for q in S])
    F=(al-[cx,0,0]); F=F[(F[:,2]<z0+.05*H)&(F[:,0]>0)&(np.abs(F[:,0]-S['an'][0])<.07*H)]; ya,yb=F[:,1].min(),F[:,1].max(); S['ba']=np.array([S['an'][0]+.005*H,ya+.27*(yb-ya),z0+.020*H]); S['an'][1]=ya+.80*(yb-ya)
    s=(BJ['sh'][2]-BJ['an'][2])/(S['sh'][2]-S['an'][2]); pit=lambda D:np.arctan2(D['an'][2]-D['ba'][2],D['an'][1]-D['ba'][1]); foot=float(np.clip(pit(BJ)-pit(S),0,.75)); print(i,'skala %.3f'%s,'telapak %.2f'%foot,{k:v.round(2).tolist() for k,v in S.items()})
    def warp(P,L):
        seg=[('torso',None,None)]; D=[]; Q=[]
        P=P-[cx,0,0]; zt=np.interp(P[:,2],[S['hi'][2],S['sh'][2],S['ne'][2]],[BJ['hi'][2],BJ['sh'][2],BJ['ne'][2]]); lo=P[:,2]<S['hi'][2]; zt[lo]=BJ['hi'][2]+(P[lo,2]-S['hi'][2])*s; hi=P[:,2]>S['ne'][2]; zt[hi]=BJ['ne'][2]+(P[hi,2]-S['ne'][2])*s
        u=np.clip((P[:,2]-S['hi'][2])/(S['sh'][2]-S['hi'][2]),0,1); fx=(1-u)*(BJ['hi'][0]/S['hi'][0])+u*(BJ['sh'][0]/S['sh'][0]); fx=np.clip(fx,.88*s,1.12*s); ys=(1-u)*S['hi'][1]+u*S['ne'][1]; yb_=(1-u)*BJ['hi'][1]+u*BJ['ne'][1]
        Q.append(np.stack([P[:,0]*fx,(P[:,1]-ys)*s+yb_,zt],1)); xc=np.clip(P[:,0],-S['hi'][0]*1.1,S['hi'][0]*1.1); zc=np.clip(P[:,2],S['hi'][2],S['ne'][2]); D.append(np.maximum(0,np.linalg.norm(P-np.stack([xc,ys,zc],1),axis=1)-.035*H))
        for q in(1,-1):
            m=np.array([q,1,1])
            for a,b,r in(('sh','el',.012),('el','wr',.008),('hi','kn',.02),('kn','an',.01),('an','ba',0)):
                A,Bb,C,E=S[a]*m,S[b]*m,BJ[a]*m,BJ[b]*m; R=rot(Bb-A,E-C); ax=(Bb-A)/np.linalg.norm(Bb-A); k=np.linalg.norm(E-C)/np.linalg.norm(Bb-A)
                if a=='an': k=s
                Q.append(((P-A)@(np.eye(3)*s+(k-s)*np.outer(ax,ax)))@R.T+C); D.append(np.maximum(0,sd(P,A,Bb)-r*H)+(1e3 if False else 0)+np.where(P[:,0]*q<-.02*H,9*H,0))
        D=np.stack(D,1)/H; w=np.exp(-(D/.022)); w=np.exp(-((D-D.min(1)[:,None])/.016))
        w[:,0]*=1; w/=w.sum(1)[:,None]; w=smooth(L,w,12); w/=w.sum(1)[:,None]; return np.einsum('ni,nij->nj',w,np.stack(Q,1))
    for item,parts in GAR[i].items():
        G=[]; KEEP={}
        for k in parts:
            c=d[k+'|co'].astype(float); t=d[k+'|tri']; L=lap(t,len(c)); cut=.42 if (i,k)==('bunny','sock') else None  # sepatu+tali bunny rusak saat dipasang: ambil stokingnya saja
            if cut: ok=c[t][:,:,2].min(1)>cut; use=np.unique(t[ok]); mp=np.full(len(c),-1); mp[use]=np.arange(len(use)); c=c[use]; t=mp[t[ok]]; L=lap(t,len(c)); KEEP[k]=ok
            G.append([k,warp(c,L),t,L])
        dist_ref=lambda p,k=4:bt.query(p,k=k)
        for rd in range(6):  # dorong keluar lewat medan di kulit
            need=np.zeros(len(base))
            for k,p,t,L in G:
                q,ii=dist_ref(p); w=1/(q+.002); w/=w.sum(1)[:,None]; nn=(bn[ii]*w[:,:,None]).sum(1); h=((p-(base[ii]*w[:,:,None]).sum(1))*nn).sum(1); m=(q[:,0]<.05)&(h<.007); np.maximum.at(need,ii[m].ravel(),np.repeat(np.minimum(.007-h[m],.03),4))
            f=need.copy()
            for _ in range(10): f=np.maximum(smooth(LB,f,2),need*.9)
            f=smooth(LB,f,4)
            for g in G:
                q,ii=bt.query(g[1],k=12); w=1/(q+.006); w/=w.sum(1)[:,None]; am=(f[ii]*w).sum(1); nn=(bn[ii]*w[:,:,None]).sum(1); fall=1-ss(q[:,0],.04,.10); v=smooth(g[3],nn*(am*fall)[:,None],4); g[1]=g[1]+v
        if item in TIGHT or item in('set_freya','set_sweater'):
            for g in G:
                if item not in TIGHT and g[0]!='stockings': continue
                q,ii=bt.query(g[1],k=12); w=1/(q+.006); w/=w.sum(1)[:,None]; nn=(bn[ii]*w[:,:,None]).sum(1); h=((g[1]-(base[ii]*w[:,:,None]).sum(1))*nn).sum(1); g[1]=g[1]-smooth(g[3],nn*(np.clip(h-.006,0,.03)*.6)[:,None],14)
        mt=[]
        for k,p,t,L in G:
            n=item+'-'+k.replace('.0','').replace('.','').replace('_','').translate(str.maketrans('0123456789','abcdefghij')); q,ii=bt.query(p,k=48); a=ii[:,::4]; w=1/(q[:,::4]+.006)**2; w/=w.sum(1)[:,None]; sw=(bw[a]*w[:,:,None]).sum(1); sw=smooth(L,sw,10)
            top=np.argsort(-sw,1)[:,:4]; tw=np.take_along_axis(sw,top,1); tw/=np.maximum(1e-6,tw.sum(1))[:,None]
            q4=bt.query(p,k=1); hh=((p-base[q4[1]])*bn[q4[1]]).sum(1); print(f'   {n:28s} tri {len(t):6d} menembus {100*((hh<0)&(q4[0]<.03)).mean():.1f}%  jarak median {1e3*np.median(q4[0]):.0f}mm')
            for key,v in dict(co=p.astype('f4'),tri=t,uv=d[k+'|uv'][np.repeat(KEEP[k],3) if k in KEEP else slice(None)],mi=d[k+'|mi'][KEEP.get(k,slice(None))],bi=top.astype('i2'),bw=tw.astype('f4')).items(): out[n+'|'+key]=v
            mt.append(dict(name=n,mats=info[k]['mats']))
        shoes=any(p[:,2].min()<.10 for k,p,t,L in G); meta[item]=dict(parts=mt,foot=foot if shoes else None)
np.savez(f'work/fitpart{PART}.npz',**out); json.dump(dict(items=meta,vg=vg),open(f'work/fitpart{PART}.json','w'))
