"""Tahap 5: kulit netral (tanpa makeup) + mask makeup di ruang UV kepala CC. Output public/assets/tex/skin_*.webp, mask_face.webp"""
import numpy as np, os
from PIL import Image, ImageFilter
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); T='public/assets/tex/'
def load(n,s=2048): return np.asarray(Image.open(f'work/tex/{n}.bin').convert('RGB').resize((s,s),Image.LANCZOS),float)/255
def blur(a,r):
    f=lambda x:np.asarray(Image.fromarray((np.clip(x,0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(r)),float)/255
    return f(a)
S=2048; yy,xx=np.mgrid[0:S,0:S]/S
el=lambda cx,cy,rx,ry,s=.35:np.clip((1-np.sqrt(((xx-cx)/rx)**2+((yy-cy)/ry)**2))/s,0,1)
def fill(img,m):  # difusi warna dari tepi mask pada resolusi rendah
    q=256; a=np.asarray(Image.fromarray((img*255).astype('u1')).resize((q,q),Image.LANCZOS),float)/255; k=np.asarray(Image.fromarray((m*255).astype('u1')).resize((q,q)),float)[...,None]/255
    h=(k>.02); w=a.copy(); w[h[...,0]]=np.median(a[~h[...,0]],0)
    for _ in range(900):
        n=(np.roll(w,1,0)+np.roll(w,-1,0)+np.roll(w,1,1)+np.roll(w,-1,1))/4; w=np.where(h,n,a)
    return np.asarray(Image.fromarray((w*255).astype('u1')).resize((S,S),Image.BICUBIC),float)/255
W=load('wild__Std_Skin_Head__color'); G=load('grace__Std_Skin_Head__color')
eyes=np.maximum(el(.42,.345,.085,.065),el(.58,.345,.085,.065)); lips=el(.5,.512,.082,.042); cheeks=np.maximum(el(.385,.43,.10,.07,.6),el(.615,.43,.10,.07,.6)); nose=el(.5,.43,.075,.05,.5)
m=np.maximum(eyes,lips); hi=W-blur(W,9); base=W*(1-m[...,None])+fill(W,m)*m[...,None]
m2=np.maximum(cheeks,nose*.75)*(1-m); low=blur(base,14); f2=fill(base,np.maximum(cheeks,nose)); out=base+m2[...,None]*(f2-low)*.9
out+= (np.random.default_rng(1).normal(0,.010,(S,S,1)))*m[...,None]
Image.fromarray((np.clip(out,0,1)*255).astype('u1')).save(T+'skin_head.webp',quality=92)
# mask dari Grace: R=bibir G=alis B=eyeshadow A=eyeliner
lum=G.mean(2); loc=np.stack([blur(G,60)[...,i] for i in range(3)],-1)
lipm=np.clip(((G[...,0]-G[...,1])-.29)/.10,0,1)*el(.5,.512,.075,.040,.25); dark=(G[...,0]<.55)&(np.abs(yy-.512)<.02); lipm=np.maximum(lipm,dark*el(.5,.512,.066,.02,.25)); lipm=blur(lipm,2.5)
brow=np.clip((.60-lum)/.22,0,1)*np.maximum(el(.418,.325,.075,.032,.2),el(.582,.325,.075,.032,.2))
sh=np.maximum(el(.42,.345,.066,.034,.9),el(.58,.345,.066,.034,.9))
ln=np.clip((.42-lum)/.2,0,1)*np.maximum(el(.42,.366,.05,.026,.2),el(.58,.366,.05,.026,.2))*(yy>.348)
# JANGAN gabung ke RGBA: resize/alpha premultiply akan menghapus data
sv=lambda a,n:Image.fromarray((np.stack(a,-1).clip(0,1)*255).astype('u1')).resize((1024,1024),Image.LANCZOS).save(T+n)
sv([lipm,brow,sh],'mask_face.png'); sv([ln,ln,ln],'mask_liner.png')
# badan: dinetralkan (karakter selalu berpakaian)
b=load('wild__Std_Skin_Body__color'); mm=np.maximum(el(.396,.258,.045,.045,.4),el(.604,.258,.045,.045,.4)); mm=np.maximum(mm,el(.5,.80,.07,.09,.4)); b=b*(1-mm[...,None])+fill(b,mm)*mm[...,None]
Image.fromarray((b*255).astype('u1')).resize((1024,1024),Image.LANCZOS).save(T+'skin_body.webp',quality=90)
for n in('Arm','Leg','Nails'): Image.fromarray((load(f'wild__Std_{"Skin_" if n!="Nails" else ""}{n}__color',1024)*255).astype('u1')).save(T+f'skin_{n.lower()}.webp',quality=90)
lin=lambda c:np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
print('MEAN head',lin(out[int(.2*S):int(.3*S),int(.42*S):int(.58*S)]).mean((0,1)).round(3),'body',lin(b[int(.4*S):int(.5*S),int(.4*S):int(.6*S)]).mean((0,1)).round(3))
c=Image.new('RGB',(1500,500)); c.paste(Image.open(T+'skin_head.webp').resize((500,500)),(0,0)); M=Image.open(T+'mask_face.png'); c.paste(M.convert('RGB').resize((500,500)),(500,0)); c.paste(Image.open(T+'mask_liner.png').resize((500,500)),(1000,0)); c.save('work/skincheck.jpg')
