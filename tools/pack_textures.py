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
    H={'sigma':[('hair_basecolor','hair_alpha')],'tachy':[('hair_opacity_basecolor',None)],'seori':[('hair_basecolor',None)],'ayane':[('hair_basecolor_opacity',None)],'rainy':[('hair_basecolor','hair_alpha')],'asiany':[('hair_basecolor','hair_Opacity')],'freya':[('Hair_09F39A_Base','Hair-Alpha'),('Cap_09F39A_Base','Cap-Alpha')]}; J={}
    for i,l in H.items():
        J[i]=[]
        for q,(c,a) in enumerate(l):
            op=lambda n:Image.open(glob.glob(f'work/hairtex/{i}__*__{n}*.bin')[0])
            im=op(c).convert('RGBA'); s=(min(1024,im.width),min(1024,im.height)); r=im.convert('RGB').resize(s,Image.LANCZOS); al=(op(a).convert('L') if a else im.split()[3]).resize(s,Image.LANCZOS)
            x=np.asarray(r,float)/255; w=np.asarray(al,float)/255; lin=np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)@[.3,.5,.2]; J[i].append(round(float((lin*w).sum()/max(1,w.sum())),4))
            r.putalpha(al); r.save(f'public/assets/tex/hair_{i}_{q}.webp',quality=88,method=4,exact=True); print('RAMBUT',i,q,'lum',J[i][-1],'alpha',w.mean().round(2))
    json.dump(J,open('public/assets/hair.json','w'))
hair()
list(ThreadPoolExecutor(3).map(one,sorted(glob.glob('work/tex/*.bin')+glob.glob('work/tex/outfit_*.png'))))
