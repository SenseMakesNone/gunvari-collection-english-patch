"""Time Crisis: pictures in G4DATA (plain TIMs, edited where they lie) and layout constants in GAME04.BIN.
The PS2 program draws like the US PlayStation one, so where the US sheet has another layout its coordinates are written into
the PS2 program. Writes build/files/G4DATA/... and build/files/PROGBIN/GAME04.BIN; --sheet draws build/tcart*.png."""
import os,struct,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R);sys.path[:0]=[R+'/tools',R+'/patch']
from gunlz import tim
from gunart import idx,setidx,parts,pal
from gunpairs import hdr
from ulz import unulz
from scan import tims
import progart
from tc_data import CARD,CARD5,SUBS
FONT='C:/Windows/Fonts/ArchivoNarrow-Bold.ttf'
def ents(d):n,=struct.unpack_from('<I',d,0);o=list(struct.unpack_from('<%dI'%n,d,4));return list(zip(o,o[1:]+[len(d)]))
def jpt(d,k):a,b=ents(d)[k];x=d[a:b];t=next(iter(tims(x)));assert t[0]==0;return a,x[:t[3]+2*t[4]*t[5]]
def ust(f,k):
    d=open('work/tc/'+f,'rb').read();a,b=ents(d)[k];x=d[a:b];x=unulz(x) if x[:4]==b'ULZ\x1a' else x;t=next(iter(tims(x)));return x[t[0]:t[3]+2*t[4]*t[5]]
def setpal(b,row,p):o=parts(b)[1]+32*row;return b[:o]+p.astype('<u2').tobytes()+b[o+32:]
def whole(j,u):assert hdr(j)==hdr(u) and len(j)==len(u);return u
# ---- lettering
def mask(s,px,shear=0.,xs=1.):
    f=ImageFont.truetype(FONT,px*8);w=int(f.getlength(s))+px*8;m=Image.new('L',(w,16*8));ImageDraw.Draw(m).text((px*4,round(64+px*8*.36)),s,font=f,fill=255,anchor='ls')
    if shear:m=m.transform(m.size,Image.AFFINE,(1,shear,-shear*64,0,1,0),Image.BICUBIC)
    x=np.nonzero(np.asarray(m).max(0)>40)[0];m=m.crop((x[0],0,x[-1]+1,128));return m,xs
def small(m,w):
    m=m.resize((w,16),Image.LANCZOS);o=Image.new('L',(w+2,16));o.paste(m,(1,0));return np.asarray(o).astype(int)
def halo(a):
    p=np.pad(a,1);return np.max([p[1+y:p.shape[0]-1+y,1+x:p.shape[1]-1+x] for y in(-1,0,1) for x in(-1,0,1)],0)
def subtitle(i,y,x0,x1,s,bg):
    """white, slanted, black halo; indices 1 (white) .. 14 (black), clear 15; stays inside the Japanese ink"""
    r=i[y:y+16];lim=x1
    if x1 is None:x=np.nonzero(((r>0)&(r<15)).any(0))[0];x1=min(256,int(x[-1])+2)
    b=r[:,x0:x1];x=np.nonzero(((b>0)&(b<15)).any(0))[0];assert len(x),(y,x0,s);w=int(x[-1])+1
    if lim is not None:w=max(w,min(x1-x0,w+6))
    b[:]=bg
    if not s:return 0
    m,_=mask(s,13,.2);W=min(w-2,round(m.width/8*1.06));a=small(m,W);sq=W/(m.width/8);h=halo(a)
    v=np.where(a>24,np.clip(np.round(14-13*np.minimum(a/225,1)),1,14),np.where(h>90,14,bg)).astype(int)
    b[:,:W+2]=v[:,:b.shape[1]];return sq
def card(i,L,cols):
    """memory card lines, centred on the middle of the screen like the block they replace"""
    fill,m1,m2,line=cols;q=1
    for k,s in enumerate(L):
        r=i[16*k:16*k+16];x=np.nonzero(r.any(0))[0];cx=128;r[:]=0
        if not s:continue
        m,_=mask(s,13);W=min(244,round(m.width/8*1.12));a=small(m,W);h=halo(a);X=round(cx-a.shape[1]/2);q=min(q,W/(m.width/8))
        r[:,X:X+a.shape[1]]=np.select([a>190,a>120,a>60,h>90],[fill,m1,m2,line],0)
    return q
# ---- one picture
def options(j,u):
    """sheet 10: the PS2 drawings (GunCon 2, PS2 card) stay, the words are the US ones"""
    J,U=idx(j).copy(),idx(u)
    j=setpal(j,0,pal(u)[:16]);J[0:24,0:88]=U[0:24,0:88];J[0:24,96:208]=U[0:24,96:208];J[32:80,160:216]=U[32:80,160:216]
    def put(x0,y0,x1,y1,mp,dy=0,dx=0):
        t=U[y0:y1,x0:x1];d=J[y0+dy:y1+dy,x0+dx:x1+dx]
        for a,b in mp:d[t==a]=b
    J[72:87,26:54]=J[71,26:54];J[72:91,3:26]=13;J[72:91,54:77]=13;J[87:91,26:54]=13;put(6,74,75,84,((1,1),(15,15)),4)              # Memory card
    J[73:90,84:157]=13;put(82,68,160,88,((3,3),(15,15)))                                                              # Button configuration
    J[96:160,0:160]=U[96:160,0:160]                                                                                      # calibration, screen: same drawings
    for x in(0,64):
        J[166:179,x+5:x+28]=1;J[205:217,x+5:x+28]=1
        for y0,y1 in((166,178),(207,217)):put(x+4,y0,x+30,y1,((13,10),(11,11)))
    for x in(128,192):J[206:219,x+4:x+59]=11;put(x+3,208,x+60,217,((12,11),(13,13)))
    return setidx(j,J)
def sheets(f,d):
    """edits of one G4DATA file: {entry: new TIM}"""
    n={}
    def us(k):n[k]=whole(jpt(d,k)[1],ust(f,k))
    if f=='D1/TIM0_0.FHT':
        for k in(3,4,6,7,11,20):us(k)
        a,b=jpt(d,5)[1],ust(f,5);i=idx(a).copy();i[112:128,:96]=idx(b)[112:128,:96];n[5]=setidx(a,i)
        a,b=jpt(d,12)[1],ust(f,12);i=idx(a).copy();i[96:120,:120]=idx(b)[96:120,:120];n[12]=setidx(a,i)
        a,b=jpt(d,13)[1],ust(f,13);i=idx(b)[:240,:248];n[13]=setidx(setpal(a,0,pal(b)[:16]),i)
        n[10]=options(jpt(d,10)[1],ust(f,10))
    elif f=='D1/TIM1_1.FHT':
        for k in(11,16,17):us(k)
    elif f=='D3/GUNADJ.FHT':
        for k in range(6):
            a=jpt(d,k)[1];i=idx(a).copy();q=card(i,CARD[16*k:16*k+16] if k<5 else CARD5,(1,2,3,4) if k<5 else (4,3,2,1));print('  card sheet',k,'narrowest %.2f'%q);n[k]=setidx(a,i)
        for k,fn in((6,progart.lines),(7,progart.title),(8,progart.pause)):n[k]=fn(jpt(d,k)[1])
    else:
        for k in range(len(ents(d))):
            try:a=jpt(d,k)[1];b=ust(f,k)
            except (StopIteration,AssertionError,IndexError):continue
            if a!=b and hdr(a)==hdr(b) and hdr(a) and hdr(a)[1] and k!=SUBS.get(f,(None,))[0]:n[k]=b
    if f in SUBS:
        k,L=SUBS[f];a=jpt(d,k)[1];i=idx(a).copy();bg=0 if (i[:, :]==0).sum()>(i==15).sum() else 15;Q=[]
        for y,x0,x1,s in L:Q.append((subtitle(i,y,x0,x1,s,bg),s))
        Q=[q for q in Q if q[1]];print(' ',f,'subtitles bg',bg,'narrowest %.2f %s'%min(Q));n[k]=setidx(a,i)
    return n
# ---- program
def code():
    d=bytearray(open('work/jp/PROGBIN/GAME04.BIN','rb').read());o=bytes(d);touched=[]
    def imm(a,old,new):
        w,=struct.unpack_from('<I',d,a);assert w&0xffff==old&0xffff,(hex(a),hex(w),hex(old));struct.pack_into('<I',d,a,w&0xffff0000|new&0xffff);touched.append(a)
    # game select heading / timed game heading, bottom line, large names, and the same while they fold
    for a,x,y in((0x413f8,0x46,0x40),(0x41400,-0x6ffc,-0x7000),(0x41408,0x74,0x80),(0x41424,0x34,0x44),(0x41434,0x98,0x78),
      (0x41854,0x3d,0x20),(0x4185c,-0x2000,-0x1ff4),(0x41864,0x86,0xc0),(0x41894,0x4c,0x40),(0x4189c,-0x5768,-0x5780),(0x418a4,0x67,0x7f),
      (0x41938,0x3e,0x21),(0x41940,0x84,0xbe),(0x41944,-0x2000,-0x1ff4),(0x4194c,0x86,0xc0),(0x41980,0x4d,0x41),(0x41988,0x65,0x7d),(0x4198c,-0x5768,-0x5780),(0x41994,0x67,0x7f),
      (0x41a7c,0x3d,0x20),(0x41a90,0x86,0xc0),(0x41a98,-0x2000,-0x1ff4),(0x41aa0,0x86,0xc0),(0x41adc,0x4c,0x40),(0x41af0,0x67,0x7f),(0x41af8,-0x5768,-0x5780),(0x41b00,0x67,0x7f),
      (0x42ebc,0x780c,0x784d),                                                                  # stage select bottom line: colours
      # title: PRESS / BUTTON / TO / START in the first four pieces, the fifth points at an empty corner
      (0x436bc,0x36,0x37),(0x436cc,0x28,0x26),(0x436fc,0x5e,0x5d),(0x43704,0x48c0,-0x6fda),(0x4370c,0xe,0x2e),(0x4373c,0x6c,0x8b),(0x43744,-0x6fd8,-0x6fac),(0x4374c,0x10,0x16),
      (0x4377c,0x7c,0xa1),(0x43784,0x48d0,0x48c0),(0x4378c,0x1a,0x28),(0x437c4,-0x6fc8,0x8c8),(0x437cc,0x34,0x18),
      # reload prompt: PRESS|RELEASE, BUTTON TO, (empty), RELOAD|ATTACK|HIDE
      (0x26b80,0xb0,0xe8),(0x26bf4,-0x10,-0x18),(0x26c9c,-0x10,-0x18),(0x26d3c,-0x10,-0x18),
      (0x26c00,0x5e,0x6a),(0x26c0c,0x40,0x35),(0x26ca8,0x5e,0x6a),(0x26cb4,0x26,0x35),(0x26d48,0x5e,0x6a),(0x26d54,0x34,0x26),(0x26d5c,0xc8,0xa2),(0x26d60,0xe8,0xd0),
      (0x26d84,0x60,0x92),(0x26d88,0xd0,0xe8),(0x26da0,0x38,0),(0x26dac,0xe,0x32),(0x26ddc,0x18,4),(0x26de4,0xc0,0x9a),
      # training boxes: word positions, box positions, box rectangles
      (0x90c24,0x24,0x34),(0x90c28,0x8e,0x44),(0x90c40,0x24,0x3c),(0x90c4c,0xb8,0x88),(0x90c68,0x24,0x34),(0x90c6c,0x82,0x7c),(0x90c84,0x18,0x3c),(0x90c94,0xd0,0x88),
      (0x90cbc,0x38,0x4c),(0x90cc8,0x90,0x68),(0x90ce4,0x36,0x24),(0x90ce8,0x26,0x3c),(0x90d00,0x20,0x3c),(0x90d10,0xc0,0x88),(0x90d38,0x2c,0x3c),(0x90d48,0xa8,0x88),
      (0x90d70,0x40,0x24),(0x90d80,0x80,0xb8),(0x90da8,0x2c,0x3c),(0x90db8,0xa8,0x88),(0x90e50,0x10,4),(0x90e60,0xe0,0xf8),(0x90e88,0x10,0x38),(0x90e98,0xe0,0x90),
      (0x90fcc,0x5080,-0x5f50),(0x90fd0,0x20,0x18),(0x90fd4,0x18,0x40),(0x910b8,0x62,0x66),(0x910bc,0x26,0x12),(0x910c8,0x4f,0x53),(0x910cc,0xcc,0xb8),(0x910dc,0x3e,0x52),(0x910ec,0x67,0x63),(0x910f0,0xc3,0xaf),
      (0x91130,0x1a,4),(0x91138,0x28b0,0x2888),(0x91140,0x2c,0x58),(0x911bc,0x20,0x1e),(0x911c4,0x40b0,0x40c0),(0x911cc,0x2c,0x30),(0x911e4,0x4c,0x4e),(0x91218,0x1c,0x14),(0x91220,0x60a0,-0x7f60),(0x91228,0x38,0x48),(0x91240,0x54,0x5c),
      (0x90b44,0x14,0x18),(0x90b48,0x10,0x48)):imm(a,x,y)
    # BUTTON TO sits 0x32 right of PRESS: the piece took x straight from the stack (lw a0,4(fp); delay slots stay as they are)
    ins=lambda a:struct.unpack_from('<I',d,a)[0]
    def word(a,old,new):assert ins(a)==old,(hex(a),hex(ins(a)));struct.pack_into('<I',d,a,new);touched.append(a)
    word(0x26c14,0x24080060,0x240800ca);word(0x26c18,0x240900e8,0x240900d0);word(0x26cbc,0x240800a0,0x240800ca)
    word(0x26d98,0,0x24840032)                                                  # addiu a0,a0,0x32 in the empty delay slot
    word(0x26db4,0x8fc8000c,0x24080060);word(0x26db8,0x8fc90010,0x8fc9000c)     # u fixed, v chooses PRESS or RELEASE
    # training word helper: which of the US sheet's six PRESS/RELEASE pictures belongs to this box
    N=[0x3c0200e4,0x8c435060,0x904577b9,0x24060001,0x10660005,0x24020090,0x24060002,0x10660002,0x24023088,0x3402c890,0x10a00002,0,0x24421800,0xafc20004]
    # lui v0,e4|lw v1,5060(v0)|lbu a1,77b9(v0)|li a2,1|beq v1,a2,L|li v0,90|li a2,2|beq v1,a2,L|li v0,3088|li v0,c890|L: beq a1,zero,M|nop|addiu v0,1800|M: sw v0,4(fp)
    for k,a in enumerate(range(0x90aa8,0x90b18,4)):struct.pack_into('<I',d,a,N[k] if k<len(N) else 0);touched.append(a)
    diff=[a for a in range(0,len(d),4) if d[a:a+4]!=o[a:a+4]];assert set(diff)<=set(touched) and len(d)==len(o);print('  program words changed',len(diff));return bytes(d)
def main():
    import glob
    out='build/files/';V={}
    for p in sorted(glob.glob('work/jp/G4DATA/D[123]/*.FH*')):
        f=p.replace('\\','/').split('G4DATA/')[1]
        if not os.path.exists('work/tc/'+f):
            if 'GUNADJ' not in f:continue
        d=open(p,'rb').read();n=sheets(f,d);e=bytearray(d)
        for k,t in n.items():
            a,j=jpt(d,k);assert hdr(j)==hdr(t) and len(j)==len(t),(f,k);e[a:a+len(t)]=t;V[f,k]=(j,t)
        assert len(e)==len(d)
        if n:
            q=out+'G4DATA/'+f;os.makedirs(os.path.dirname(q),exist_ok=True);open(q,'wb').write(e);print(f,'pictures',sorted(n))
    os.makedirs(out+'PROGBIN',exist_ok=True);open(out+'PROGBIN/GAME04.BIN','wb').write(code())
    if '--sheet' in sys.argv:
        import pickle;pickle.dump(V,open('build/tcart.pkl','wb'))
if __name__=='__main__':main()
