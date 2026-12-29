"""Tahap 4 (python3 + Pillow): work/tex/*.bin -> public/assets/tex/*.webp (color+alpha digabung)"""
import glob,os,io,re
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); os.makedirs('public/assets/tex',exist_ok=True)
SKIP=re.compile('Occlusion|Tearline|Lower_Teeth__normal|Upper_Teeth__normal|Tongue__normal|Eyelash__normal|Nails__normal')
def one(f):
    n=os.path.basename(f).rsplit('.',1)[0]
    if n.startswith('outfit_'): n=n[7:]
    base,ch=n.rsplit('__',1)
    if SKIP.search(n) or ch=='alpha': return
    im=Image.open(f).convert('RGB'); mx=2048 if 'Skin_Head' in n else 1024
    a=f'work/tex/{base}__alpha.bin'
    if ch=='color' and os.path.exists(a):
        al=Image.open(a).convert('L'); s=max(im.size[0],al.size[0]); im=im.resize((s,s)); im.putalpha(al.resize((s,s)))
    if im.size[0]>mx: im=im.resize((mx,mx),Image.LANCZOS)
    if ch=='normal':
        import numpy as np
        arr=np.asarray(im,float)
        if arr[:,:,2].mean()<100:
            x=arr[:,:,0]/127.5-1; y=arr[:,:,1]/127.5-1
            arr[:,:,2]=np.clip((np.sqrt(np.maximum(0,1-x*x-y*y))*.5+.5)*255,0,255)
            im=Image.fromarray(arr.astype('uint8'))
    im.save('public/assets/tex/'+re.sub(r'[^A-Za-z0-9_]','_',n)+'.webp',quality=90 if ch=='color' else 88,method=4,exact=True)
def hair():
    import json,numpy as np
    H={'pria1':[('hair_color',None)],'pria2':[('hair_color',None)],'sigma':[('hair_basecolor','hair_alpha')],'tachy':[('hair_opacity_basecolor',None)],'seori':[('hair_basecolor',None)],'ayane':[('hair_basecolor_opacity',None)],'rainy':[('hair_basecolor','hair_alpha')],'asiany':[('hair_basecolor','hair_Opacity')],'freya':[('Hair_09F39A_Base','Hair-Alpha'),('Cap_09F39A_Base','Cap-Alpha')]}; J={}
    # rambut tambahan (tools/tambah_rambut.py): <id>__q<n>__{color,alpha}.bin
    AMBIL={'shirley':[2]}; POLOS=('ghost','sketch','twintail')
    for i in [k[5:] for k in np.load('work/rambut2.npz').files if k.startswith('hair|')]:
        J[i]=[]
        for q,b in enumerate(AMBIL.get(i) or range(len(json.load(open(f'work/rb_{i}.json'))))):
            f=f'work/hairtex/{i}__q{b}__color.bin'
            if i in POLOS or not os.path.exists(f): r=Image.new('RGB',(64,64),(168,168,168)); al=Image.new('L',(64,64),255)
            else:
                im=Image.open(f); s=(min(1024,im.width),min(1024,im.height)); r=im.convert('RGB').resize(s,Image.LANCZOS); g=f.replace('color','alpha'); al=Image.new('L',s,255)
                for x in([Image.open(g)] if os.path.exists(g) else [])+[im]:
                    a=x.split()[-1] if x.mode in('RGBA','LA') else None
                    if a is not None and np.asarray(a.resize((64,64))).min()<200: al=a.resize(s,Image.LANCZOS); break
                    if x is not im and np.asarray(x.convert('L')).std()>25: al=x.convert('L').resize(s,Image.LANCZOS); break
            x=np.asarray(r,float)/255; w=np.asarray(al,float)/255; lin=np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)@[.3,.5,.2]; J[i].append(round(float((lin*w).sum()/max(1,w.sum())),4))
            r.putalpha(al); r.save(f'public/assets/tex/hair_{i}_{q}.webp',quality=86,method=4,exact=True); print('RAMBUT+',i,q,'lum',J[i][-1],'alpha',w.mean().round(2))
    for i,l in H.items():
        J[i]=[]
        for q,(c,a) in enumerate(l):
            op=lambda n:Image.open(glob.glob(f'work/hairtex/{i}__*__{n}*.bin')[0])
            im=op(c).convert('RGBA'); s=(min(1024,im.width),min(1024,im.height)); r=im.convert('RGB').resize(s,Image.LANCZOS); al=(op(a).convert('L') if a else im.split()[3]).resize(s,Image.LANCZOS)
            x=np.asarray(r,float)/255; w=np.asarray(al,float)/255; lin=np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)@[.3,.5,.2]; J[i].append(round(float((lin*w).sum()/max(1,w.sum())),4))
            r.putalpha(al); r.save(f'public/assets/tex/hair_{i}_{q}.webp',quality=88,method=4,exact=True); print('RAMBUT',i,q,'lum',J[i][-1],'alpha',w.mean().round(2))
    json.dump(J,open('public/assets/hair.json','w'))
hair()
def fit():  # satu file per tekstur sumber (dipakai bersama set & potongan); alpha yang ternyata penuh dihapus dari morphs.json
    import json,numpy as np
    S={}; F=json.load(open('work/fit_tex.json'))
    for e in F.values():
        for ch in('color','normal'):
            if ch in e: S[(e[ch],ch)]=e
    bolong={}
    def f1(x):
        (src,ch),e=x; im=Image.open('work/fittex/'+src); al=None
        if ch=='color':
            if 'alpha' in e: al=Image.open('work/fittex/'+e['alpha']); al=al.split()[-1] if al.mode in('RGBA','LA') and np.asarray(al.split()[-1]).min()<250 else al.convert('L')
            elif e.get('alpha_in_color') and im.mode in('RGBA','LA','P'): al=im.convert('RGBA').split()[3]
        im=im.convert('RGB').resize((1024,1024),Image.LANCZOS)
        if ch=='color':
            z=al is not None and .02<(np.asarray(al)<100).mean()<.97; bolong[src]=z
            if z: im.putalpha(al.resize((1024,1024)))
        else:
            a=np.asarray(im,float).copy()
            if e.get('dx'): a[:,:,1]=255-a[:,:,1]
            if a[:,:,2].mean()<100: x_=a[:,:,0]/127.5-1; y_=a[:,:,1]/127.5-1; a[:,:,2]=np.clip((np.sqrt(np.maximum(0,1-x_*x_-y_*y_))*.5+.5)*255,0,255); im=Image.fromarray(a.astype('uint8'))
        im.save('public/assets/tex/fit_'+src[:-4]+'.webp',quality=86,method=3,exact=True)
    list(ThreadPoolExecutor(3).map(f1,S.items())); p='public/assets/morphs.json'; J=json.load(open(p))
    for k,v in J['fit'].items():
        if k.startswith('skirt_bolero'): v['alpha']=False
        if v['alpha']: v['alpha']=bool(bolong.get(v.get('color','')[4:]+'.bin'))
    json.dump(J,open(p,'w'))
fit()
list(ThreadPoolExecutor(3).map(one,sorted(glob.glob('work/tex/*.bin'))))
