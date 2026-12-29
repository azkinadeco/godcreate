"""Pakaian RH010/RH013 (badan CC, titik kulit sama persis dengan badan kita) -> ditambahkan ke work/outfits_fit.npz/.json. Jalankan setelah fit_outfits.py.
Tiap titik kain dipindahkan dengan kesebangunan lokal kulit RH -> kulit kita, jadi pasnya mengikuti aslinya."""
import numpy as np,json,os
from scipy.spatial import cKDTree
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from rapat_outfit import base,tri,normals,edges,adj,W
from scipy.sparse import diags
wi=json.load(open('work/wild.json'))['CC_Base_Body']; vg=wi['vg']; bw=W['CC_Base_Body|w']; bn=normals(base,tri); bt=cKDTree(base)
# item -> (sumber, objek, indeks bahan / None)
IT={'top_strap':('rh10','noodle_strap_top',0),'bh_polos':('rh10','noodle_strap_top',1),'cd_polos':('rh10','underwear_bottoms',None),'bottom_lipit':('rh10','skirt',None),'shoes_punk':('rh10','punk_strap_boots',None),'bottom_lowrise':('rh13','low_rise_denim_shorts',None),'cd_dua':('rh13','underwear_bottoms',None),'top_tali':('rh13','spaghetti_strap_top',None)}
WARNA={'bottom_lipit':[.16,.18,.26]}
T10={'top_strap':'Strap_top','bh_polos':'Bra','cd_polos':'Underwear_Bottoms','shoes_punk':'Punk_Strap_Boots'}  # tekstur RH010 ada di dalam unitypackage, bukan di fbx
def fit(a,b,w):
    w=w/w.sum(); ca,cb=w@a,w@b; H=((a-ca)*w[:,None]).T@(b-cb); U,S,V=np.linalg.svd(H); D=np.diag([1,1,np.sign(np.linalg.det(V.T@U.T))]); R=V.T@D@U.T; return (S*np.diag(D)).sum()/(w@((a-ca)**2).sum(1)),R
def lap(t,n): A=adj(edges(t),n); s=np.asarray(A.sum(1)).ravel(); return diags(1/np.maximum(1,s))@A+diags((s==0)*1.)
def smooth(L,x,n,k=.6):
    for _ in range(n): x=(1-k)*x+k*(L@x)
    return x
out=dict(np.load('work/outfits_fit.npz')); M=json.load(open('work/outfits_fit.json'))
for it,(src,ob,mi) in IT.items():
    d=np.load(f'work/fit_{src}.npz'); info=json.load(open(f'work/fit_{src}.json'))[ob]; A=np.load(f'work/{src}.npz')['CC_Base_Body|co'].astype(float); c=d[ob+'|co'].astype(float); t=d[ob+'|tri']; uv=d[ob+'|uv'].reshape(-1,3,2)
    if mi is not None: ok=d[ob+'|mi']==mi; use=np.unique(t[ok]); mp=np.full(len(c),-1); mp[use]=np.arange(len(use)); c=c[use]; t=mp[t[ok]]; uv=uv[ok]
    q,ii=cKDTree(A).query(c,k=24); p=np.empty_like(c)
    for i in range(len(c)):
        w=1/(q[i]+.01)**2; s,R=fit(A[ii[i]],base[ii[i]],w); w/=w.sum(); p[i]=np.clip(s,.85,1.2)*R@(c[i]-w@A[ii[i]])+w@base[ii[i]]
    L=lap(t,len(p)); p=p+smooth(L,smooth(L,p-c,6)-(p-c),2) if it!='shoes_punk' else p
    n=f'{it}-g'; q,ii=bt.query(p,k=48); a=ii[:,::4]; w=1/(q[:,::4]+.006)**2; w/=w.sum(1)[:,None]; sw=smooth(L,(bw[a]*w[:,:,None]).sum(1),10); top=np.argsort(-sw,1)[:,:4]; tw=np.take_along_axis(sw,top,1); tw/=np.maximum(1e-6,tw.sum(1))[:,None]
    h=((p-base[ii[:,0]])*bn[ii[:,0]]).sum(1); print(f'{it:16s} tri {len(t):6d} menembus {100*((h<0)&(q[:,0]<.03)).mean():.1f}% jarak {1e3*np.median(q[:,0]):.0f} mm z {p[:,2].min():.2f}..{p[:,2].max():.2f}',{k:v for k,v in info['mats'][mi or 0].items()})
    for k,v in dict(co=p.astype('f4'),tri=t.astype('i4'),uv=uv.reshape(-1,2),mi=np.zeros(len(t),'i2'),bi=top.astype('i2'),bw=tw.astype('f4')).items(): out[n+'|'+k]=v
    m=dict(info['mats'][mi or 0]); 
    if it in T10:
        import glob,shutil
        for ch,s_ in(('color','Diffuse'),('normal','Normal')):
            f=glob.glob(f'work/rh/10/{T10[it]}_Pbr_{s_}.*')
            if f: m[ch]=f'rh10__{T10[it]}__{ch}.bin'; shutil.copy(f[0],'work/fittex/'+m[ch])
        print('   ',m)
    if it in WARNA: m=dict(rgb=WARNA[it])
    M['items'][it]=dict(parts=[dict(name=n,mats=[m])],foot=.62 if it.startswith('shoes') else None)
np.savez('work/outfits_fit.npz',**out); json.dump(M,open('work/outfits_fit.json','w'))
