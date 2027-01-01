"""Pause menu and in-game GunCon 2 calibration pictures packed inside GAME01-03.BIN.
Runs after messages.py: edits build/files/PROGBIN (or starts from the original where that file has no message changes).
Each picture is repacked into its own slot; nothing moves."""
import os,struct,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gunlz import unlz,pack,tim
from bootart import LINES,text
from gunart import idx,setidx
SLOT={'GAME01':(0x5df468,0x66b668,0x66e368),'GAME02':(0x582ca0,0x59b370,0x59e070),'GAME03':(0x4ba738,0x4c76c0,0x4ca3c0)}
def pause(b):
    """menu / CANCEL game ni modorimasu / EXIT game wo shuuryou shimasu; grey steps of the picture's own palette"""
    i=idx(b).copy();f=ImageFont.truetype('C:/Windows/Fonts/ArchivoNarrow-Bold.ttf',48)
    for s,x0,y0,y1 in(('MENU',6,6,18),('Return to game',65,22,35),('Quit game',65,38,51)):
        old=i[y0:y1,x0:151].copy();assert (i[y0,x0:151]==5).all() and (i[y1-1,x0:151]==5).all(),(s,np.unique(i[y0,x0:151]),np.unique(i[y1-1,x0:151]))
        w=int(f.getlength(s))+8;m=Image.new('L',(w,(y1-y0)*4));ImageDraw.Draw(m).text((2,(y1-y0)*4-10),s,font=f,fill=255,anchor='ls')
        m=np.asarray(m.resize((min(round(w/4*1.12),151-x0),y1-y0),Image.LANCZOS));i[y0:y1,x0:151]=5
        i[y0:y1,x0:x0+m.shape[1]]=np.select([m>225,m>185,m>150,m>105,m>75,m>40],[15,14,13,11,10,8],5)
    return setidx(b,i)
def lines(b):
    i=idx(b).copy();new=i.copy()
    for k,(jp,en,src) in enumerate(LINES):
        r=i[16*k:16*k+16];x=np.nonzero(r.any(0))[0];x0,x1=x[0],x[-1]+1;t=text((256,16),en,13,x1-x0,(x0+x1)/2,8,1.0);e=np.nonzero(t.any(0))[0];assert e[0]>=x0-2 and e[-1]<=x1+1,(en,x0,x1,e[0],e[-1]);new[16*k:16*k+16]=t
    r=i[176:192];x=np.nonzero(r.any(0))[0];g=np.nonzero(np.diff(x)>40)[0][0];a,z=x[0],x[g]+1;c,e=x[g+1],x[-1]+1       # "2-point adjustment" | "double density" (a double-scan television)
    new[176:192,a:z]=text((z-a,16),'2-point setup',12,z-a,(z-a)/2,8,1.0);new[176:192,c-4:e+4]=text((e-c+8,16),'2x scan',12,e-c+6,(e-c+8)/2,8,1.0);return setidx(b,new)
def title(b):
    i=idx(b).copy();y0,y1,x0,x1=46,68,134,184;r=i[y0:y1,x0:x1];x=np.nonzero(r.any(0))[0];y=np.nonzero(r.any(1))[0];a,z,c,d=x0+x[0],x0+x[-1]+1,y0+y[0],y0+y[-1]+1
    print('  title box',a,z,c,d);i[c:d,a:z]=text((z-a,d-c),'SETUP',14,z-a,(z-a)/2,(d-c)/2,1.0);return setidx(b,i)
def buttons(d,jp,base):
    """GunBarl's corner buttons: the program holds its own copy of SELCOM group 2; the archive is rebuilt inside its own space"""
    from gunpairs import load
    n,=struct.unpack_from('<I',jp,base);off=struct.unpack_from(f'<{n}I',jp,base+4);U=load(f'{R}/work/pb2/SELECT/SELCOM.BIN');J=load(f'{R}/work/jp/G2DATA/SELECT/SELCOM.BIN');body=b'';o=[]
    end=unlz(jp,base+off[-1])[1];end+=-end%4;head=4+4*n;assert off[0]==head and n==10
    for k,x in enumerate(off):
        old=unlz(jp,base+x)[0];assert old==J[2,k][3],k;v=U[2,k][3];q,=struct.unpack_from('<I',v,8);new=old[:12]+v[12:1420]+v[q:q+32];assert len(new)==len(old)==1452
        z=pack(new);assert unlz(z,0)[0]==new;o.append(head+len(body));body+=z+b'\0'*(-len(z)%4)
    print('  corner buttons',head+len(body),'of',end-base);assert head+len(body)<=end-base
    d[base:end]=(struct.pack(f'<{n+1}I',n,*o)+body).ljust(end-base,b'\0')
def main():
    V=[]
    for g,S in SLOT.items():
        rel=f'PROGBIN/{g}.BIN';jp=open(f'{R}/work/jp/{rel}','rb').read();out=f'{R}/build/files/{rel}'
        d=bytearray(open(out,'rb').read() if g!='GAME03' else jp);assert len(d)==len(jp)
        for o,fn in zip(S,(pause,lines,title)):
            b,e=unlz(jp,o)
            while (e&3):assert jp[e]==0;e+=1
            n=fn(b);z=pack(n);assert unlz(z,0)[0]==n and len(z)<=e-o,(g,hex(o),len(z),e-o)
            d[o:e]=z.ljust(e-o,b'\0');print(g,hex(o),fn.__name__,len(z),'of',e-o);V.append((b,n))
        if g=='GAME02':buttons(d,jp,0x572270)
        assert len(d)==len(jp);open(out,'wb').write(d)
    p=Image.new('RGB',(1040,860),(70,0,90))
    for k,(b,n) in enumerate(V[:3]):
        for c,q in enumerate((b,n)):
            m=Image.fromarray(tim(q)).convert('RGB');p.paste(m.resize((m.width*2,m.height*2),0) if k==0 else m,(c*520,(0,120,390)[k]))
    p.save(R+'/build/progart.png')
if __name__=='__main__':main()
