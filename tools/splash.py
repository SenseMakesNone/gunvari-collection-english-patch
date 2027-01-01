"""Startup splash inside the opening movie: logo and credit on a dark screen of their own, in the 46 white frames before Namco's logo.
splash.py [LOGO.png] [--out DIR]   -> DIR/MOVIE/GUN_OPNS.PSS (default build/files)
Every frame of the movie is a separate MPEG-2 intra picture. Only the slices of the frames in the splash are replaced (and their scan flag): other headers, frame
sizes, packets, sound and file length stay as they were (shorter frames are filled with zero bytes, as MPEG-2 allows)."""
import os,re,struct,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from disc import Disc
SRC=R+'/Gunvari Collection + Time Crisis (Japan) (With GunCon2).iso';NAME='MOVIE/GUN_OPNS.PSS'
W,H=640,448;FIRST,LAST=0,46;IN,OUT=6,7;F='C:/Windows/Fonts/'   # Namco's first letter appears in frame 46
def packets(d):
    p=0;r=[]
    while p<len(d)-6:
        assert d[p:p+3]==b'\0\0\1',hex(p);t=d[p+3]
        if t==0xba:p+=14+(d[p+13]&7);continue
        if t==0xb9:break
        l,=struct.unpack_from('>H',d,p+4)
        if t==0xe0:h=9+d[p+8];r.append((p+h,l+6-h))
        p+=6+l
    return r
LOGO=R+'/patch/logos/sense_makes_none_dark.png';DARK=(2,2,28)
def art(logo):
    """(empty dark screen, finished screen), drawn at twice the size"""
    e=Image.new('RGB',(W*2,H*2),DARK);s=e.copy();n=640;g=Image.open(logo).convert('RGB').resize((n,n),Image.LANCZOS)
    r=np.linspace(-1,1,n);m=np.clip((1-np.hypot(*np.meshgrid(r,r)))/.1,0,1)[...,None];v=np.asarray(g)*m+np.array(DARK)*(1-m)     # the picture's edge melts into the screen
    s.paste(Image.fromarray(np.rint(v).astype(np.uint8)),(W-n//2,60))
    ImageDraw.Draw(s).text((W,764),'English translation by Sense Makes None',font=ImageFont.truetype(F+'Lato-Bold.ttf',50),fill=(255,255,255),anchor='mm')
    return [np.asarray(x.resize((W,H),Image.LANCZOS)).astype(float) for x in(e,s)]
def yuv(rgb):
    M=np.array([[.257,.504,.098],[-.148,-.291,.439],[.439,-.368,-.071]]);c=rgb@M.T+np.array([16,128,128]);h=lambda x:x.reshape(H//2,2,W//2,2).mean((1,3)).reshape(-1,W)
    return np.vstack([c[...,0],h(c[...,1]),h(c[...,2])])
def ff(a,data):
    r=subprocess.run(['ffmpeg','-v','error',*a],input=data,capture_output=True)
    if r.returncode:sys.exit(r.stderr.decode()[-800:])
    return r.stdout
def main():
    a=sys.argv[1:];out=R+'/build/files'
    if '--out' in a:i=a.index('--out');out=os.path.abspath(a[i+1]);del a[i:i+2]
    l,n=next((l,s) for q,l,s in Disc(SRC).walk() if q==NAME)
    with open(SRC,'rb') as f:f.seek(l*2048);d=f.read(n)
    P=packets(d);v=b''.join(d[p:p+k] for p,k in P);S=[m.start() for m in re.finditer(b'\0\0\1\xb3',v)]+[len(v)]
    y=np.frombuffer(ff(['-f','mpegvideo','-i','-','-f','rawvideo','-pix_fmt','yuv420p','-'],v[:S[LAST]]),np.uint8).reshape(LAST,H*3//2,W)[FIRST:].astype(float)
    e,o=map(yuv,art(a[0] if a else LOGO));N=LAST-FIRST;k=np.arange(N);t=np.minimum(1,k/IN)[:,None,None];z=np.clip((k-(N-OUT-1))/(OUT+1),0,1)[:,None,None]
    new=np.rint((e*(1-t)+o*t)*(1-z)+y*z).clip(0,255).astype(np.uint8).tobytes()          # frame 0 has room for one flat colour only; fade in from it, fade out to the movie's white
    h=v[S[FIRST]:S[FIRST]+400];assert not h[11]&2 and h.find(bytes.fromhex('000001b58ffffbdd80'))>0   # standard intra matrix; 10-bit DC, non-linear quantiser, intra VLC table 1; alternate scan is switched off (0xdd -> 0xd9) in the new frames
    def enc(q):
        e=ff(['-f','rawvideo','-pix_fmt','yuv420p','-s',f'{W}x{H}','-r','30','-i','-','-c:v','mpeg2video','-g','1','-bf','0','-dc','10','-non_linear_quant','1','-qmax','28','-qmin','1','-q:v',str(q),'-intra_vlc','1','-threads','1','-f','mpeg2video','-'],new)
        r=[]
        for x in e.split(b'\0\0\1\0')[1:]:
            i=x.index(b'\0\0\1\xb5');assert x[i+3:i+9] ==bytes.fromhex('b58ffffb5980'),x[i:i+10].hex()
            j=x.index(b'\0\0\1\1');k=x.find(b'\0\0\1\xb3');k=k if k>0 else x.find(b'\0\0\1\xb7');r.append(x[j:k] if k>0 else x[j:])
        assert len(r)==N,len(r);return r
    from concurrent.futures import ThreadPoolExecutor
    Q=(1,2,3,4,6,8,12,18,26)
    with ThreadPoolExecutor(4) as ex:E=list(ex.map(enc,Q))
    w=bytearray(v);used=[]
    for k in range(N):
        s,e=S[FIRST+k],S[FIRST+k+1];j=v.index(b'\0\0\1\1',s);room=e-j;i=v.index(bytes.fromhex('000001b58ffffbdd80'),s);assert i<j;w[i+7]=0xd9;q=next(i for i in range(len(Q)) if len(E[i][k])<=room);used.append(Q[q]);w[j:e]=E[q][k].rstrip(b'\0').ljust(room,b'\0')
    r=bytearray(d);p=0
    for q,k in P:r[q:q+k]=w[p:p+k];p+=k
    assert len(r)==len(d) and packets(r)==P;fn=out+'/'+NAME;os.makedirs(os.path.dirname(fn),exist_ok=True);open(fn,'wb').write(r)
    chk=np.frombuffer(ff(['-f','mpegvideo','-i','-','-f','rawvideo','-pix_fmt','yuv420p','-'],bytes(w[:S[LAST+8]])),np.uint8).reshape(-1,H*3//2,W);was=np.frombuffer(ff(['-f','mpegvideo','-i','-','-f','rawvideo','-pix_fmt','yuv420p','-'],v[:S[LAST+8]]),np.uint8).reshape(-1,H*3//2,W)
    dif=np.abs(chk[FIRST:LAST].astype(int)-np.frombuffer(new,np.uint8).reshape(N,-1,W));print('frames',N,'quantiser',min(used),'-',max(used),'; mean error %.2f max %d'%(dif.mean(),dif.max()),'; other frames same',np.array_equal(chk[:FIRST],was[:FIRST]) and np.array_equal(chk[LAST:],was[LAST:]))
    chk[25].tofile(R+'/work/mov/f90.yuv');ff(['-y','-f','rawvideo','-pix_fmt','yuv420p','-s',f'{W}x{H}','-i',R+'/work/mov/f90.yuv','-frames:v','1','-update','1',R+'/build/splash.png'],b'')
if __name__=='__main__':main()
