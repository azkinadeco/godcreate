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
# Sumber baru: persen tinggi badan (x,z) dari work/joints2.png. L = sisi kiri karakter (+X). Tanpa R = simetris.
P2={'cworeal':dict(rot=1,L=[(9.5,80.5),(13.5,66),(14.5,51),(6,53),(9.5,30),(10.5,7)],ne=(0,85)),'kawaii':dict(L=[(8.5,79),(16.5,68),(23,57),(4.8,52),(5.5,27),(4.8,5.5)],ne=(0,85)),
'sketch':dict(L=[(8,81),(10.5,66),(10.5,50),(5,50),(7,28),(12.5,8)],R=[(-8,81),(-17,72),(-13,56),(-5,50),(-5,28),(-5,8)],ne=(0,85)),'ghost':dict(rot=1,L=[(8.5,81),(12.5,66),(13.5,53),(5,49),(6.5,28),(6,4)],ne=(0,86)),
'nier':dict(Hf=1.72,L=[(11,74),(24,51),(33,32),(8.3,29),(10.7,-12),(11.4,-46)],ne=(0,81)),'rosemary':dict(Hf=3.17,L=[(15,69),(25,46),(20,31),(8,16),(10,-40),(10,-80)],R=[(-15,69),(-23,50),(-31,33),(-8,16),(-10,-40),(-10,-80)],ne=(0,77)),
'asianf':dict(L=[(5.5,82),(14,80),(20,77.5),(5,55),(2,32),(-2.5,9)],R=[(-7,81),(-8.5,67),(-7.5,57),(-5,55),(0,33),(6.5,9)],ne=(0,85)),'nami':dict(L=[(8,76),(16,64),(17,72),(6,46),(13,18),(35,6)],R=[(-10,76),(-20,62),(-28,65),(-8,46),(-15,18),(-35,6)],ne=(-1,81)),
'tasha':dict(Hf=3.25,L=[(12,66),(23.5,50.5),(34,31),(8,15.5),(9.8,-29),(9.8,-74)],ne=(0,76)),
'angel':dict(L=[(8,74),(11.5,60),(13,48),(5,47),(8,26),(10.5,5)],ne=(0,79)),'sigma':dict(L=[(9,79),(16,72),(8,60),(6,55),(11,30),(16,8)],R=[(-7,82),(-14,71),(-6,62),(-5,55),(-8,30),(-12,6)],ne=(0,87))}
# Pakaian lepas dari 3d/outfit (outfit_baru.py): sendi manekin aslinya dalam meter (x,z); terakhir = leher
_s3=[(.165,1.41),(.215,1.13),(.245,.90),(.085,.90),(.09,.49),(.095,.085),(0,1.47)]; _md=[(.155,1.49),(.34,1.31),(.52,1.14),(.09,.98),(.095,.53),(.10,.09),(0,1.56)]; _ma=[(.16,1.47),(.32,1.31),(.48,1.16),(.09,.97),(.095,.52),(.11,.09),(0,1.54)]; _ca=[(.15,1.45),(.225,1.26),(.29,1.07),(.085,.92),(.085,.49),(.09,.09),(0,1.50)]
TANPA_LENGAN={'skc3','skc2','halter','swim2','sporty','lyq','cycling','wskirt','bskirt','skinny','baked','bra','kimono','jinx'}; ROK={'set_pesta','bottom_tasha','set_button','set_puff','set_elegan','bottom_maxi','bottom_drape'}; LENGAN={'top_hoodie','top_long','top_shirt','skirt_crop'}
_arm=np.array([bool(__import__('re').search('Upperarm|Forearm|Hand|Thumb|Index|Mid|Ring|Pinky|Elbow',n)) for n in vg]); TB=np.where(~_arm[bw.argmax(1)])[0]; bt2=cKDTree(base[TB])
P3={**{k:list(_s3) for k in('lyq','dress99','cycling','wskirt')},**{k:list(_md) for k in('bra','raglan','hoodie')},**{k:list(_ma) for k in('toplong','skinny','bodysuit','bskirt')},'casual':_ca,'baked':[(.155,1.45),(.21,1.18),(.25,.93),(.088,.95),(.09,.52),(.10,.09),(0,1.50)],'dungaree':[(.15,1.50),(.32,1.34),(.49,1.18),(.09,.98),(.095,.53),(.10,.09),(0,1.56)],'uniform':[(.125,1.25),(.17,1.05),(.20,.88),(.08,.82),(.085,.47),(.09,.13),(0,1.29)],'skc3':[(.150,1.40),(.215,1.13),(.245,.90),(.085,.93),(.09,.49),(.095,.085),(0,1.47)],'skc2':[(.150,1.37),(.215,1.13),(.245,.90),(.085,.90),(.09,.49),(.095,.085),(0,1.44)],'halter':[(.150,1.43),(.215,1.13),(.245,.90),(.085,.95),(.09,.49),(.095,.085),(0,1.49)],'swim2':[(.150,1.32),(.215,1.13),(.245,.90),(.085,.87),(.09,.46),(.095,.085),(0,1.39)],'sporty':[(.165,1.41),(.215,1.13),(.245,.90),(.09,.93),(.10,.49),(.105,.085),(0,1.47)],'kimono':[(.4,2.9),(.5,2.4),(.55,2.0),(.235,1.98),(.225,1.02),(.23,.20),(0,3.05)],'jinx':[(.15,1.40),(.22,1.13),(.26,.90),(.09,.90),(.095,.49),(.095,.09),(0,1.46)]}
P3['bra'][0]=(.155,1.53); P3['bra'][-1]=(0,1.63); J.update({k:None for k in P3}); J.update({k:None for k in P2})
RIGID={'cworeal':{'hat_beret':(['topi_baret'],'head')},'kawaii':{'hat_band':(['headband'],'head')},'sigma':{'hat_beanie':(['hat'],'head')},'nier':{'hat_rusa':(['hat'],'head'),'acc_horns':(['hat'],'head')},'nami':{'hat_nami':(['hat'],'head')},'angel':{'acc_wings':(['wings'],'back'),'acc_halo':(['halo'],'head')}}
GAR={'cworeal':dict(top_stripe=['kaos_garis_lengan_panjang'],bottom_blueskirt=['rok_biru'],legs_stripe=['stocking_garis']),'kawaii':dict(top_tee=['t_shirt'],bottom_jeanshorts=['jean_shorts'],shoes_mules=['low_heeled_mules']),
'sketch':dict(top_sport=['br'],shoes_sneaker=['shoe']),'ghost':dict(),'nier':dict(set_nier=['upper_part_1','upper_part_2','upper_part_3','upper_part_4','feather','skirt','boot']),
'rosemary':dict(),'asianf':dict(),'nami':dict(),'rainy':dict(top_rainy=['shirt'],bottom_rainy=['pant'],shoes_rainy=['boot']),'fallout':dict(skirt_ranger=['overcoat'],top_ranger=['chestarmor','rope'],bottom_ranger=['jean'],shoes_ranger=['shoes']),'seori':dict(skirt_seori=['coat','coatout'],set_seori=['shirt','shirt_in','pant','pant_in','sock','head.002','coat','coatout']),'tachy':dict(top_tachy=['shirt'],set_tachy=['shirt','dress','acc']),
'bunny':dict(legs_sheer=['sock'],set_bunny=['shirt','shirt_part','dress','sock']),'freya':dict(top_corset=['top'],bottom_mini=['skirt'],legs_lace=['stockings'],set_freya=['top','skirt','stockings']),'fat':dict(top_sweater=['top'],legs_blue=['stockings'],set_sweater=['top','stockings']),'bra':dict(top_bra=['g']),'raglan':dict(top_raglan=['g']),'toplong':dict(top_long=['g']),'skinny':dict(bottom_skinny=['g']),'bskirt':dict(bottom_drape=['g']),'wskirt':dict(bottom_maxi=['g']),'lyq':dict(set_button=['g']),'dress99':dict(set_puff=['g']),'cycling':dict(set_cycling=['g']),'kimono':dict(legs_kimono=['g']),'jinx':dict(shoes_jinx=['g']),'dungaree':dict(bottom_dungaree=['overall'],top_shirt=['kemeja']),'skc3':dict(),'skc2':dict(),'halter':dict(set_renang=['g']),'swim2':dict(set_pesta=['g']),'sporty':dict(),'tasha':dict(top_tasha=['top'],legs_tasha=['sock']),'angel':dict(),'sigma':dict(),'casual':dict(bottom_hot=['celana'],legs_casual=['leg'],shoes_casual=['boots']),'warrior':dict(set_warrior=['armor','armor.001','armor.002']),'ayane':dict(set_ayane=['lowbody','upbody','arm'])}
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
if sys.argv[1:2]==['gabung']:  # python3 tools/fit_outfits.py gabung 2 3 : tambahkan fitpart2, fitpart3 ke hasil yang sudah ada
    out=dict(np.load('work/outfits_fit.npz')); M_=json.load(open('work/outfits_fit.json'))
    for n in sys.argv[2:]: out.update(np.load(f'work/fitpart{n}.npz')); M_['items'].update(json.load(open(f'work/fitpart{n}.json'))['items'])
    np.savez('work/outfits_fit.npz',**out); json.dump(M_,open('work/outfits_fit.json','w')); sys.exit()
if len(sys.argv)<2 or sys.argv[1]=='tambah':  # induk: 2 proses paralel, lalu gabung
    A,Bk=['seori','fallout','bunny','freya','nier','cworeal','sigma','angel','bra','raglan','lyq','cycling','casual','kimono','tasha','skc3','skc2'],['tachy','warrior','ayane','rainy','fat','rosemary','kawaii','sketch','ghost','asianf','nami','toplong','skinny','bskirt','wskirt','dress99','baked','dungaree','jinx','halter','swim2','sporty']; ps=[subprocess.Popen([sys.executable,__file__,str(n),*x],stdout=open(f'work/fitlog{n}.txt','w'),stderr=subprocess.STDOUT) for n,x in enumerate((A,Bk))]; rc=[p.wait() for p in ps]
    for n in(0,1): print(open(f'work/fitlog{n}.txt').read())
    if any(rc): sys.exit('GAGAL: fit_outfits')
    for n in(0,1): out.update(np.load(f'work/fitpart{n}.npz')); m_=json.load(open(f'work/fitpart{n}.json')); meta.update(m_['items'])
    np.savez('work/outfits_fit.npz',**out); json.dump(dict(items=meta,vg=vg),open('work/outfits_fit.json','w')); sys.exit()
PART=sys.argv[1]; J={k:v for k,v in J.items() if k in sys.argv[2:]}
for i,px in J.items():
    d=dict(np.load(f'work/fit_{i}.npz')); info=json.load(open(f'work/fit_{i}.json')); names=[k[:-3] for k in d if k.endswith('|co')]; p2=P2.get(i); K6=('sh','el','wr','hi','kn','an'); S2={1:{},-1:{}}
    if i in P3:
        al=np.vstack([d[k+'|co'] for k in names]).astype(float); cx=0.; z0=0.; H=P3[i][-1][1]/.85; ref=al
        if i in('toplong','dungaree'):  # garis tengah lengan dibaca dari kain
            zz=[(lambda v:(v.min()+v.max())/2)(al[np.abs(al[:,0]-x)<.012][:,2]) for x in(.34,.45)]; m_=(zz[1]-zz[0])/.11; P3[i][:3]=[(x,zz[0]+m_*(x-.34)) for x in(.165,.33,.49)]; print(i,'lengan',np.round(P3[i][:3],2).tolist())
        for k,(x,z) in zip(K6,P3[i]):
            if k in('hi','kn','an'):  # pusat tiap kaki dibaca dari kainnya sendiri
                u_=al[(np.abs(al[:,2]-z)<.02*H)&(al[:,0]>0)][:,0]
                if len(u_)>8 and u_.min()>.004*H and k!='hi': x=(u_.min()+u_.max())/2
            S2[1][k]=np.array([x,np.nan,z]); S2[-1][k]=np.array([-x,np.nan,z])
        ne=np.array([0,np.nan,P3[i][-1][1]])
    elif p2:
        bn_=next(k for k in names if k in('body','bodyretopo','kulit_tubuh','bo') or 'corpo_corpo' in k)
        if p2.get('rot'):
            c0=np.median(d[bn_+'|co'][:,0])
            for k in names: d[k+'|co']=np.stack([2*c0-d[k+'|co'][:,0],-d[k+'|co'][:,1],d[k+'|co'][:,2]],1)
        bd=d[bn_+'|co'].astype(float); bz,bH=bd[:,2].min(),bd[:,2].max()-bd[:,2].min(); cx=np.median(bd[:,0]); H=p2.get('Hf',bH); al=np.vstack([d[k+'|co'] for k in names if 'hat' not in k and 'halo' not in k and 'topi' not in k and 'simple' not in k]).astype(float); z0=al[:,2].min(); ref=np.vstack([d[k+'|co'] for k in names if not any(q in k for q in('hat','topi','halo','wings','bag','simple','feather','skirt','rok'))]).astype(float)-[cx,0,0]
        def gt(P): return {k:np.array([x/100*bH,np.nan,bz+z/100*bH]) for k,(x,z) in zip(K6,P)}
        S2[1]=gt(p2['L']); S2[-1]=gt(p2['R']) if 'R' in p2 else {k:v*[-1,1,1] for k,v in S2[1].items()}; ne=np.array([p2['ne'][0]/100*bH,np.nan,bz+p2['ne'][1]/100*bH])
    else:
        al=np.vstack([d[k+'|co'] for k in names]).astype(float); z0,z1=al[:,2].min(),al[:,2].max(); H=z1-z0; cx0=np.median(al[:,0]); cx=np.median(np.vstack([d[k+'|co'] for k in names if k.startswith(('body','head'))])[:,0])
        ref=np.vstack([d[k+'|co'] for k in names if any(q in k for q in('body','pant','jean','head','shirt','sock','stocking','boot','shoe'))and 'coat' not in k]).astype(float)-[cx,0,0]
        for k,(x,y) in zip(K6+('ne',),px): S2[1][k]=np.array([(x-200)/490*H+cx0-cx,np.nan,z0+(510-y)/490*H])
        ne=S2[1].pop('ne'); S2[-1]={k:v*[-1,1,1] for k,v in S2[1].items()}
    for D_ in(S2[1],S2[-1],{'ne':ne}):
        for k,v in D_.items(): yc=ycen(ref,v[0],v[2],.03*H); v[1]=yc if yc is not None else np.nan
    my=np.nanmean([v[1] for q in(1,-1) for v in S2[q].values()])
    for D_ in(S2[1],S2[-1],{'ne':ne}):
        for v in D_.values():
            if np.isnan(v[1]): v[1]=my
    S={k:(S2[1][k]*[1,1,1]+S2[-1][k]*[-1,1,1])/2 for k in K6}; S['ne']=ne
    F=(al-[cx,0,0]); kaki=i not in P3 or z0+.04*H>F[:,2].min()
    if not kaki: F=np.array([[S['an'][0],my-.10,0],[S['an'][0],my+.10,0]])*1.; F[:,2]=z0
    F=F[(F[:,2]<z0+.05*H)&(F[:,0]>0)&(np.abs(F[:,0]-S['an'][0])<.07*H)]; ya,yb=F[:,1].min(),F[:,1].max(); S['ba']=np.array([S['an'][0]+.005*H,ya+.27*(yb-ya),z0+.020*H]); S['an'][1]=ya+.80*(yb-ya)
    for q in(1,-1): S2[q]['ba']=S['ba']*[q,1,1]+(S2[q]['an']-S['an']*[q,1,1]) if p2 and 'R' in p2 else S['ba']*[q,1,1]; S2[q]['an']=S2[q]['an'] if p2 and 'R' in p2 else S['an']*[q,1,1]
    s=(BJ['sh'][2]-BJ['an'][2])/(S['sh'][2]-S['an'][2]); pit=lambda D:np.arctan2(D['an'][2]-D['ba'][2],D['an'][1]-D['ba'][1]); foot=float(np.clip(pit(BJ)-pit(S),0,.75)); print(i,'skala %.3f'%s,'telapak %.2f'%foot,{k:v.round(2).tolist() for k,v in S.items()})
    def warp(P,L,only=0,ban=()):
        seg=[('torso',None,None)]; D=[]; Q=[]
        P=P-[cx,0,0]; zt=np.interp(P[:,2],[S['hi'][2],S['sh'][2],S['ne'][2]],[BJ['hi'][2],BJ['sh'][2],BJ['ne'][2]]); lo=P[:,2]<S['hi'][2]; zt[lo]=BJ['hi'][2]+(P[lo,2]-S['hi'][2])*s; hi=P[:,2]>S['ne'][2]; zt[hi]=BJ['ne'][2]+(P[hi,2]-S['ne'][2])*s
        u=np.clip((P[:,2]-S['hi'][2])/(S['sh'][2]-S['hi'][2]),0,1); fx=(1-u)*(BJ['hi'][0]/S['hi'][0])+u*(BJ['sh'][0]/S['sh'][0]); fx=np.clip(fx,.88*s,1.12*s); ys=(1-u)*S['hi'][1]+u*S['ne'][1]; yb_=(1-u)*BJ['hi'][1]+u*BJ['ne'][1]
        Q.append(np.stack([P[:,0]*fx,(P[:,1]-ys)*s+yb_,zt],1)); xc=np.clip(P[:,0],-S['hi'][0]*1.1,S['hi'][0]*1.1); zc=np.clip(P[:,2],S['hi'][2],S['ne'][2]); D.append(np.maximum(0,np.linalg.norm(P-np.stack([xc,ys,zc],1),axis=1)-.035*H))
        for q in(1,-1):
            m=np.array([q,1,1]); SQ=S2[q]
            for a,b,r in(('sh','el',.012),('el','wr',.008),('hi','kn',.02),('kn','an',.01),('an','ba',0)):
                A,Bb,C,E=SQ[a],SQ[b],BJ[a]*m,BJ[b]*m; R=rot(Bb-A,E-C); ax=(Bb-A)/np.linalg.norm(Bb-A); k=np.linalg.norm(E-C)/np.linalg.norm(Bb-A)
                if a=='an': k=s
                Q.append(((P-A)@(np.eye(3)*s+(k-s)*np.outer(ax,ax)))@R.T+C); D.append(np.maximum(0,sd(P,A,Bb)-r*H)+(np.where(P[:,0]*q<-.02*H,9*H,0) if not only else 9*H*(q!=only))+(9*H if b in ban else 0))
        D=np.stack(D,1)/H; w=np.exp(-(D/.022)); w=np.exp(-((D-D.min(1)[:,None])/.016))
        w[:,0]*=1; w/=w.sum(1)[:,None]; w=smooth(L,w,12); w/=w.sum(1)[:,None]; return np.einsum('ni,nij->nj',w,np.stack(Q,1))
    for item,parts in GAR.get(i,{}).items():
        G=[]; KEEP={}
        for k in parts:
            c=d[k+'|co'].astype(float); t=d[k+'|tri']; L=lap(t,len(c)); only={'r_sock':-1,'l_sock':1}.get(k,0); cut=.42 if (i,k)==('bunny','sock') else None
            if (i,k)==('sketch','bo'): ok=d[k+'|mi']==3; cut=-1e9  # sepatu+tali bunny rusak saat dipasang: ambil stokingnya saja
            if cut:
                if cut>-1e8: ok=c[t][:,:,2].min(1)>cut
                use=np.unique(t[ok]); mp=np.full(len(c),-1); mp[use]=np.arange(len(use)); c=c[use]; t=mp[t[ok]]; L=lap(t,len(c)); KEEP[k]=ok
            ban=(('el','wr') if i in TANPA_LENGAN or k in('overall','celana','leg','boots','atas') else ('wr',) if i in('dress99','raglan') else ())+(('kn','an','ba') if item in ROK else ()); G.append([k,warp(c,L,only,ban),t,L])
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
        if item in TIGHT or item in('set_freya','set_sweater','legs_lace','legs_blue'):
            for g in G:
                if item not in TIGHT and g[0]!='stockings': continue
                q,ii=bt.query(g[1],k=12); w=1/(q+.006); w/=w.sum(1)[:,None]; nn=(bn[ii]*w[:,:,None]).sum(1); h=((g[1]-(base[ii]*w[:,:,None]).sum(1))*nn).sum(1); g[1]=g[1]-smooth(g[3],nn*(np.clip(h-.006,0,.03)*.6)[:,None],14)
        UV={}
        if i in('bra','raglan','hoodie','lyq','dress99','cycling','wskirt','toplong','skinny'):  # buang lembar dalam kain dua lapis
            for g in G:
                k,p,t,L=g; fn=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); fn/=np.maximum(1e-12,np.linalg.norm(fn,axis=1))[:,None]; c=p[t].mean(1); r_=bn[bt.query(c)[1]].copy()
                if item in ROK: lo=c[:,2]<BJ['hi'][2]+.08; v=c[lo]*[1,1,0]-[0,BJ['hi'][1],0]; r_[lo]=v/np.maximum(1e-6,np.linalg.norm(v,axis=1))[:,None]
                KEEP[k]=ok=((fn*r_).sum(1)>-.12)|((c[:,2]>1.45)&(np.abs(c[:,0])<.10)); # kerah dua lapis dibiarkan utuh, normal kulit di leher tidak bisa dipakai memilih
                print('   lapis luar',item,round(ok.mean(),2)); use=np.unique(t[ok]); mp=np.full(len(p),-1); mp[use]=np.arange(len(use)); g[1]=p[use]; g[2]=mp[t[ok]]; g[3]=lap(g[2],len(use))
        for g in G:
            k,p,t,L=g
            if item=='shoes_sneaker':  # sisi kiri sumbernya terpelintir: pakai yang kanan, dicerminkan
                u=d[k+'|uv'].reshape(-1,3,2); mi=d[k+'|mi']; ok=p[t][:,:,0].max(1)<0; use=np.unique(t[ok]); mp=np.full(len(p),-1); mp[use]=np.arange(len(use)); p=p[use]; t=mp[t[ok]]; n_=len(p)
                g[1]=np.vstack([p,p*[-1,1,1]]); g[2]=np.vstack([t,t[:,[0,2,1]]+n_]); g[3]=lap(g[2],2*n_); UV[k]=(np.vstack([u[ok],u[ok][:,[0,2,1]]]).reshape(-1,2),np.r_[mi[ok],mi[ok]])
            if item=='top_stripe':  # jahitan tengah menganga: temukan kedua tepinya
                e=np.sort(np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); ue,ct=np.unique(e,axis=0,return_counts=True); b=np.unique(ue[ct==1]); b=b[np.abs(p[b,0])<.018]; p[b,0]=0
            if item in('bottom_jeanshorts','bottom_hot','bottom_dungaree'):
                tb=base[(np.abs(base[:,0])<.006)&(base[:,2]>.6)&(base[:,2]<1.0)]; zc=tb[:,2].min()-.012; m=(np.abs(p[:,0])<.05)&(p[:,2]<zc); p[m,2]=zc+(p[m,2]-zc)*.15
        mt=[]
        for k,p,t,L in G:
            n=item+'-'+k.replace('.0','').replace('.','').replace('_','').translate(str.maketrans('0123456789','abcdefghij')); q,ii=bt.query(p,k=48)
            if i in P3:
                low=np.ones(len(p),bool) if item not in LENGAN|{'top_raglan','set_puff'} else p[:,2]<BJ['el'][2] if item not in LENGAN else np.zeros(len(p),bool)
                if low.any(): q_,i_=bt2.query(p[low],k=48); q[low]=q_; ii[low]=TB[i_]
            a=ii[:,::4]; w=1/(q[:,::4]+.006)**2; w/=w.sum(1)[:,None]; sw=(bw[a]*w[:,:,None]).sum(1); sw=smooth(L,sw,10)
            top=np.argsort(-sw,1)[:,:4]; tw=np.take_along_axis(sw,top,1); tw/=np.maximum(1e-6,tw.sum(1))[:,None]
            q4=bt.query(p,k=1); hh=((p-base[q4[1]])*bn[q4[1]]).sum(1); print(f'   {n:28s} tri {len(t):6d} menembus {100*((hh<0)&(q4[0]<.03)).mean():.1f}%  jarak median {1e3*np.median(q4[0]):.0f}mm')
            for key,v in dict(co=p.astype('f4'),tri=t,uv=UV[k][0] if k in UV else d[k+'|uv'][np.repeat(KEEP[k],3) if k in KEEP else slice(None)],mi=UV[k][1] if k in UV else d[k+'|mi'][KEEP.get(k,slice(None))],bi=top.astype('i2'),bw=tw.astype('f4')).items(): out[n+'|'+key]=v
            mt.append(dict(name=n,mats=info[k]['mats']))
        shoes=any(p[:,2].min()<.10 for k,p,t,L in G); meta[item]=dict(parts=mt,foot=foot if shoes else None)
    for item,(parts,kind) in RIGID.get(i,{}).items():
        hd=bd-[cx,0,0]; hd=hd[(hd[:,2]>ne[2]+.02*H)&(np.abs(hd[:,0]-ne[0])<.075*H)]; hb=base[(base[:,2]>BJ['ne'][2]+.035)&(np.abs(base[:,0])<.11)]
        w1=np.percentile(np.abs(hd[:,0]-np.median(hd[:,0])),97); w2=np.percentile(np.abs(hb[:,0]),97); top1,top2=hd[:,2].max(),hb[:,2].max(); c1=np.array([np.median(hd[:,0]),(hd[:,1].min()+hd[:,1].max())/2,top1]); c2=np.array([0,(hb[:,1].min()+hb[:,1].max())/2,top2]); h1=(hd[:,1].max()-hd[:,1].min()); h2=(hb[:,1].max()-hb[:,1].min()); k_=(w2/w1+h2/h1)/2 if kind=='head' else s
        mt=[]
        for k in parts:
            c=d[k+'|co'].astype(float)-[cx,0,0]; t=d[k+'|tri']
            if item=='acc_horns':  # dua tanduk = komponen terpisah berisi 667 titik
                from scipy.sparse.csgraph import connected_components as CC
                e=np.vstack([t[:,[0,1]],t[:,[1,2]]]); lb=CC(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(c),)*2),directed=False)[1]; ok=(np.bincount(lb)[lb]==667)[t[:,0]]; use=np.unique(t[ok]); mp=np.full(len(c),-1); mp[use]=np.arange(len(use)); c=c[use]; t=mp[t[ok]]; d=dict(d); d['hat|uv']=d['hat|uv'][np.repeat(ok,3)]; d['hat|mi']=d['hat|mi'][ok]*0; p=(c-c1)*k_+c2
                for q in(1,-1):
                    m=p[:,0]*q>0; b0=p[m]; lo=b0[:,2].min(); y=b0[:,1].mean(); x=.062*q; near=hb[(np.abs(hb[:,0]-x)<.012)&(hb[:,1]<c2[1]+.02)&(hb[:,2]>top2-.09)]; zt=near[:,2].max() if len(near) else top2-.03; r=(b0-[b0[:,0].mean(),y,lo])*[.8,.8,1.7]; p[m]=r+[x,c2[1]-.035,zt-.016]
                d[k+'|tri']=t; bone='CC_Base_Head'; info=json.loads(json.dumps(info)); info['hat']['mats']=[dict(rgb=[.8,.78,.74],mat='tanduk')]
            elif kind=='head': p=(c-c1)*k_*(1.0 if item=='acc_halo' else 1.07)+c2+[0,0,.022 if item=='hat_beret' else .004]; bone='CC_Base_Head'
            else: p=(c-[0,S['sh'][1],S['sh'][2]])*s+[0,BJ['sh'][1],BJ['sh'][2]]; bone='CC_Base_Spine02'; back=base[(np.abs(base[:,0])<.05)&(np.abs(base[:,2]-1.36)<.05)][:,1].max(); p[:,1]+=back-.012-np.percentile(p[np.abs(p[:,0])<np.abs(p[:,0]).min()+.02,1],20)
            n=item+'-'+k.replace('_',''); bi=np.zeros((len(p),4),'i2'); bi[:,0]=vg.index(bone); bw_=np.zeros((len(p),4),'f4'); bw_[:,0]=1; print(f'   {n:28s} KAKU skala {k_:.3f} z {p[:,2].min():.2f}..{p[:,2].max():.2f}')
            for key,v in dict(co=p.astype('f4'),tri=t,uv=d[k+'|uv'],mi=d[k+'|mi'],bi=bi,bw=bw_).items(): out[n+'|'+key]=v
            mt.append(dict(name=n,mats=info[k]['mats']))
        meta[item]=dict(parts=mt,foot=None,rigid=True)
np.savez(f'work/fitpart{PART}.npz',**out); json.dump(dict(items=meta,vg=vg),open(f'work/fitpart{PART}.json','w'))
