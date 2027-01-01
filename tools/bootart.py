"""Start-up GunCon 2 calibration pictures: three packed TIMs inside SLPS_251.65 -> build/files/SLPS_251.65"""
import os,struct,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gunlz import unlz
BASE=0x2b79d8;END=0x2bc68c
# (Japanese, English, source). TC = Namco's own wording from the US Time Crisis calibration screen
LINES=[('モニターの判別と、','Monitor detection and','new'),('1P側の照準調整を行います。','Player 1 aim adjustment','new'),('2P側の照準調整を行います。','Player 2 aim adjustment','new'),
('中央の十字マークを狙って','Aim at the center cross','new'),('左上の十字マークを狙って','Aim at the upper-left cross','new'),('トリガーを引いてください。','and pull the trigger.','new'),
('照準が狙った場所にありますか?','Is the gun sight aligned correctly?','TC'),('やり直し:もう一度狙って撃つ','Retry: Re-aim and shoot again.','TC'),('調整終了:AまたはBボタン','End: Press A or B','TC'),
('ガンコン2の接続を確認して、','Check the GunCon 2 connection,','TC'),('銃口を画面に向けてください。','and point the gun at the screen.','TC')]
def lz(b):
    """Longest-match LZ; window 2047, match 3-34 (the length field stores length-3)."""
    n=len(b);out=bytearray(struct.pack('<I',n));i=0;H={}
    def add(k):
        if k+2<n:H.setdefault(b[k:k+3],[]).append(k)
    while i<n:
        f=0;buf=bytearray()
        for bit in range(8):
            if i>=n:break
            L0=D=0
            for k in reversed(H.get(b[i:i+3],())):
                if i-k>2047:break
                if L0 and b[k+L0:k+L0+1]!=b[i+L0:i+L0+1]:continue
                L=3
                while L<34 and i+L<n and b[k+L]==b[i+L]:L+=1
                if L>L0:L0=L;D=i-k
                if L==34 or i+L==n:break
            if L0>=3:buf+=struct.pack('<H',D<<5|L0-3);e=i+L0
            else:f|=1<<bit;buf.append(b[i]);e=i+1
            while i<e:add(i);i+=1
        out.append(f);out+=buf
    return bytes(out)
def pix(t):a=np.frombuffer(t,np.uint8,0x8000,0x40);return np.stack([a&15,a>>4],1).reshape(256,256)
def put(t,i):f=i.reshape(-1).astype(np.uint8);return t[:0x40]+(f[::2]|f[1::2]<<4).tobytes()
def text(size,s,px,maxw,cx,cy,xs):
    """palette indices for white text (1) fading through greys (2-4) with a near-black outline (5)"""
    f=ImageFont.truetype('C:/Windows/Fonts/ArchivoNarrow-Bold.ttf',px*4);w=f.getlength(s);m=Image.new('L',(int(w)+8,px*6));ImageDraw.Draw(m).text((4,px*4),s,font=f,fill=255,anchor='ls')
    W=min(maxw,round(m.width/4*xs));m=m.resize((W,round(px*1.5)),Image.LANCZOS);o=Image.new('L',size);o.paste(m,(round(cx-W/2),round(cy-px*.65)))
    a=np.asarray(o);g=np.asarray(o.filter(ImageFilter.MaxFilter(3)))
    return np.select([a>215,a>150,a>90,a>45,g>90],[1,2,3,4,5],0)
def main():
    d=open(R+'/work/jp/SLPS_251.65','rb').read();n,*off=struct.unpack_from('<4I',d,BASE);assert n==3
    T=[unlz(d,BASE+o)[0] for o in off];I=[pix(t).copy() for t in T]
    for t in T:assert unlz(lz(t),0)[0]==t
    big=np.hstack(I[:2]);old=big.copy();print('indices used',[np.unique(i).tolist() for i in I])
    for k,(jp,en,src) in enumerate(LINES):
        r=big[16*k:16*k+16];x=np.nonzero((r!=0).any(0))[0];x0,x1=x[0],x[-1]+1
        n_=text((512,16),en,14,x1-x0,(x0+x1)/2,8,1.9);print(k,x0,x1,en,'ink',np.nonzero(n_.any(0))[0][[0,-1]]);r[:]=n_
    big[176:192,74:182]=text((108,16),'2-point setup',13,104,54,8,1.6)
    x=np.nonzero(big[176:192,300:].any(0))[0]+300;a,z=x[0]-4,x[-1]+5;big[176:192,a:z]=text((z-a,16),'2x scan',13,z-a-2,(z-a)/2,8,1.6);print('2x scan at',a,z)   # double density: a double-scan television
    I[0],I[1]=big[:,:256],big[:,256:]
    r=I[2][46:66,140:250];x=np.nonzero(r.any(0))[0];y=np.nonzero(r.any(1))[0];print('title ink',x[[0,-1]]+140,y[[0,-1]]+46)
    x0,x1,y0,y1=x[0]+140,x[-1]+141,y[0]+46,y[-1]+47;t=text((x1-x0,y1-y0),'SETUP',14,x1-x0,(x1-x0)/2,(y1-y0)/2,1.9);I[2][y0:y1,x0:x1]=t
    new=[put(t,i) for t,i in zip(T,I)];body=b'';o2=[]
    for t in new:
        z=lz(t);assert unlz(z,0)[0]==t;o2.append(0x80+len(body));body+=z+b'\0'*(-len(z)%16)
    room=END-BASE-0x80;print('packed',len(body),'of',room);assert len(body)<=room
    e=bytearray(d);e[BASE+0x80:END]=body.ljust(room,b'\0');struct.pack_into('<3I',e,BASE+4,*o2);assert len(e)==len(d)
    os.makedirs(R+'/build/files',exist_ok=True);open(R+'/build/files/SLPS_251.65','wb').write(e)
    G=np.array([90,255,200,125,66,8]+[255]*10,np.uint8);v=Image.fromarray(np.vstack([G[old][:192],G[big][:192],G[np.hstack([I[2],I[2]*0])][:128]]));v.resize((1024,1024),0).save(R+'/build/z.png')
if __name__=='__main__':main()
