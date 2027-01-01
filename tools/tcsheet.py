"""Time Crisis FHT (PS2, uncompressed TIM) contact sheet: tcsheet.py OUT.png FILE..."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gunlz import tim
from scan import tims
from PIL import Image
ims=[]
for f in sys.argv[2:]:
    d=open(f,'rb').read()
    for t in tims(d):
        a=tim(d[t[0]:])
        if a is not None: ims.append(Image.fromarray(a))
print(len(ims),[i.size for i in ims][:20])
W=1560;x=y=r=0;o=Image.new('RGB',(W,2100),(70,0,70))
for i in ims:
    if x+i.width>W:x=0;y+=r+4;r=0
    o.paste(i,(x,y));x+=i.width+4;r=max(r,i.height)
o.crop((0,0,W,min(2100,y+r))).save(sys.argv[1])
