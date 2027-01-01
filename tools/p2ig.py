"""P2IG textures to contact sheet: p2ig.py OUT.png FILE... (unique images only)"""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from wplz import leaves
import numpy as np
from PIL import Image,ImageDraw
def decode(x):
    lw,lh=struct.unpack_from('<HH',x,0x20);psm,=struct.unpack_from('<I',x,0x24)
    co,cs,po,ps=struct.unpack_from('<4I',x,0x40)
    w,h=1<<lw,1<<lh
    if ps==0 or po+ps>len(x):return None
    raw=np.frombuffer(x,np.uint8,ps,po)
    if psm==0:
        if ps<w*h*4:return None
        return raw[:w*h*4].reshape(h,w,4)
    pal=np.frombuffer(x,np.uint8,cs,co).reshape(-1,4)
    if psm==0x14:raw=np.stack([raw&15,raw>>4],1).reshape(-1)
    elif psm==0x13:
        i=np.arange(256);i=(i&~0x18)|((i&8)<<1)|((i&16)>>1);pal=np.resize(pal,(256,4))[i]
    else:return None
    if len(raw)<w*h:return None
    return pal[raw[:w*h].astype(int)%len(pal)].reshape(h,w,4)
if __name__=='__main__':
    W=1560;H=2300;o=Image.new('RGB',(W,H),(70,0,70));dr=ImageDraw.Draw(o);x=y=r=0;seen=set();n=fail=lost=0
    for f in sys.argv[2:]:
        for path,off,b,_ in leaves(open(f,'rb').read()):
            if b[:4]!=b'P2IG':continue
            a=decode(b)
            if a is None:fail+=1;continue
            if a.tobytes() in seen or a.shape[0]*a.shape[1]<1024:continue
            seen.add(a.tobytes());n+=1
            al=np.minimum(a[...,3:].astype(int)*2,255);c=(a[...,:3]*(al/255)+40*(1-al/255)).astype(np.uint8)
            im=Image.fromarray(c)
            if im.width>256:im=im.resize((im.width//2,im.height//2))
            if x+im.width>W:x=0;y+=r+12;r=0
            if y+im.height+10>H:lost+=1;continue
            dr.text((x,y),b[16:24].split(b'\0')[0].decode('latin1'),fill=(255,255,0));o.paste(im,(x,y+10));x+=im.width+4;r=max(r,im.height)
    o.crop((0,0,W,min(H,y+r+12))).save(sys.argv[1]);print(sys.argv[1],n,'unique; undecoded',fail,'not shown',lost)
