"""python3 tests/sheet.py [awalan...] -> tests/shots/_sheet.jpg (lihat semua hasil sekaligus)"""
import glob,sys,os
from PIL import Image,ImageDraw
fs=[f for p in(sys.argv[1:] or ['']) for f in sorted(glob.glob(f'tests/shots/{p}*.jpg')) if '_sheet' not in f and 'ui_' not in f]
W=4;w,h=470,525;im=Image.new('RGB',(W*w,((len(fs)-1)//W+1)*h),(217,211,214))
for i,f in enumerate(fs):
    a=Image.open(f);a=a.resize((int(a.width*h/a.height),h));x=(a.width-w)//2;a=a.crop((x,0,x+w,h)) if x>0 else a;im.paste(a,(i%W*w,i//W*h));ImageDraw.Draw(im).text((i%W*w+6,i//W*h+6),os.path.basename(f),fill='red')
im.save('tests/shots/_sheet.jpg',quality=88)
