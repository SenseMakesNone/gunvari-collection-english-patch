"""Back-to-back LZ TIMs (Quest mode): quest.py OUT.png FILE"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gunlz import unlz,tim
from PIL import Image
d=open(sys.argv[2],'rb').read();p=0;ims=[]
while p<len(d)-8:
    r=unlz(d,p)
    a=tim(r[0]) if r else None
    if a is None:p+=1 if p%4 else 4;continue
    ims.append(a);p=(r[1]+3)&~3
W=1560;H=2300;o=Image.new('RGB',(W,H),(70,0,70));x=y=q=0
for a in ims:
    h,w=a.shape[:2]
    if w>W:continue
    if x+w>W:x=0;y+=q+3;q=0
    if y+h>H:break
    o.paste(Image.fromarray(a),(x,y));x+=w+3;q=max(q,h)
o.crop((0,0,W,max(1,min(H,y+q)))).save(sys.argv[1]);print(sys.argv[2],len(ims),'images')
