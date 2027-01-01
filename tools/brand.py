"""Point Blank names and logos in place of the Gunvari ones. Runs last: edits what the other steps left in build/files.
In-game logos are the US discs' own pictures; copyright lines stay those of this disc. The opening movie is not touched.
brand.py [--sheet] (also draws build/brand.png). GunBullet/GunBarl archives (title animation, plates, arena) are done by gunart.py."""
import os,struct,sys
sys.path[:]=[p for p in sys.path if os.path.basename(p.rstrip('/\\')).lower()!='tools']      # our dis.py would shadow Python's own while scipy loads
import numpy as np
from PIL import Image
from scipy.cluster.vq import kmeans2
from concurrent.futures import ProcessPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R);sys.path[:0]=['tools','patch']
from gunlz import unlz,tim,pack,table,leaves
from gunart import parts,idx,setidx
from gunpairs import load
import ptex
from wplz import leaves as wleaves
from wpack import rebuild
ART='patch/logos/'
def src(rel):
    p='build/files/'+rel;return open(p if os.path.exists(p) else 'work/jp/'+rel,'rb').read()
def out(rel,b,n):
    assert len(b)<=n,(rel,len(b),n);p='build/files/'+rel;os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(b.ljust(n,b'\0'));print(rel,'free',n-len(b))
def size(rel):return os.path.getsize('work/jp/'+rel)
# ---- PS1-style pictures
def swap(b,u):
    """u's pixels and colours under b's own header"""
    p,q=parts(b),parts(u);assert p[0]==q[0] and p[4:]==q[4:] and p[2]==q[2],(p,q)
    o=bytearray(b);o[p[1]:p[1]+2*p[2]]=u[q[1]:q[1]+2*q[2]];z=2*p[4]*p[5];o[p[3]:p[3]+z]=u[q[3]:q[3]+z];return bytes(o)
def quant(b,rgb):
    """store an RGB picture in 8-bit picture b with a palette of its own"""
    v=(rgb>>3).astype(int);u,c=np.unique(v.reshape(-1,3),axis=0,return_counts=True)
    if len(u)>255:
        P,_=kmeans2(np.repeat(u,np.minimum(c,40),axis=0).astype(float),u[np.argsort(-c)[:255]].astype(float),iter=12,minit='matrix');P=np.unique(np.rint(P).astype(int),axis=0)
    else:P=u
    d=((v.reshape(-1,1,3)-P[None])**2).sum(2).argmin(1).reshape(v.shape[:2]) if v.size<3000 else np.vstack([((r[:,None]-P)**2).sum(2).argmin(1)[None] for r in v])
    w=(P[:,0]|P[:,1]<<5|P[:,2]<<10).astype('<u2');old=np.frombuffer(b,'<u2',256,parts(b)[1]);w=np.where(w==0,0x8000,w).astype('<u2') if (old==0x8000).any() else w
    o=bytearray(setidx(b,d.astype(np.uint8)));q=parts(b)[1];o[q:q+512]=w.tobytes().ljust(512,b'\0');return bytes(o)
def onto(b,rgb):
    """an RGB picture in the colours b already has"""
    q=np.frombuffer(b,'<u2',256,parts(b)[1]).astype(int);P=np.stack([q>>s&31 for s in(0,5,10)],1);v=(rgb>>3).astype(int);same=(tim(b)==rgb).all(2);i=idx(b).copy()
    d=np.vstack([((r[:,None]-P)**2).sum(2).argmin(1)[None] for r in v]).astype(np.uint8);i[~same]=d[~same];return setidx(b,i)
def palettes(old,new):
    """pictures that shared a palette on the disc must still share one"""
    from gunpairs import hdr
    G={}
    for k in old:
        h=hdr(old[k])
        if h and h[1]:
            c=lambda b:b[parts(b)[1]:][:2*parts(b)[2]]
            G.setdefault((h[1],c(old[k])),set()).add(c(new[k]))
    bad=[k[0] for k,v in G.items() if len(v)>1];assert not bad,('shared palettes split',bad)
def lzput(d,p,b):
    """repack b into the slot at p of program d"""
    old,e=unlz(d,p)
    while e&3:assert d[e]==0;e+=1
    z=pack(b);assert len(b)==len(old) and len(z)<=e-p and unlz(z,0)[0]==b,(hex(p),len(z),e-p);d[p:e]=z.ljust(e-p,b'\0');return f'{len(z)}/{e-p}'
def archive(rel,new,tight=False):
    d=src(rel);al=load('build/files/'+rel if os.path.exists('build/files/'+rel) else 'work/jp/'+rel)
    def build(s,e,path):
        t=table(d,s,e)
        if t is None:
            if path not in new:
                if not tight or not al[path][0]:return d[s:e]
                c=pack(al[path][3]);c+=b'\0'*(-len(c)%4);return c if len(c)<e-s else d[s:e]
            assert len(new[path])==len(al[path][3]);c=pack(new[path]);return c+b'\0'*(-len(c)%4)
        o=[];off=[];pos=t[0]
        for i,a in enumerate(t):
            f=s+(t[i+1] if i+1<len(t) else e-s);off.append(pos);c=build(s+a,f,path+(i,)) if f>s+a else b'';o.append(c);pos+=len(c)
        return struct.pack('<I',len(t))+struct.pack('<%dI'%len(t),*off)+d[s+4+4*len(t):s+t[0]]+b''.join(o)
    r=build(0,len(d),());chk={p:(unlz(r,s) or (r[s:e],))[0] for p,s,e in leaves(r)}
    for k in al:
        if k in new:assert chk[k]==new[k]
        else:assert chk[k].rstrip(b'\0')==al[k][3].rstrip(b'\0'),k
    palettes({k:v[3] for k,v in load('work/jp/'+rel).items()},chk);out(rel,r,size(rel))
def g3():
    d=open('work/pb3/PRGBIN.BIN','rb').read()
    def us(base):
        o={}
        for p,s,e in leaves(d[base:base+900000]):
            r=unlz(d,base+s)
            if r:o[p]=r[0]
        return o
    for f,base,ks in (('MEMCARD',0x139000,[((0,0,i),)*2 for i in range(6)]+[((0,1,0),)*2,((0,1,1),)*2]),('PARTY',0x401000,[((0,169),(0,171)),((0,170),(0,172))]),
                      ('TEAM',0x4cd000,[((0,0,105),)*2,((0,0,106),)*2,((0,1,7),)*2])):
        rel=f'G3DATA/SELECT/{f}.BIN';J=load('work/jp/'+rel);U=us(base);new={}
        for j,u in ks:
            b,v=J[j][3],U[u];new[j]=swap(b,v) if f!='MEMCARD' or j[1] or j[2]<3 else v
            if f=='MEMCARD' and not j[1] and j[2]>=3:                                    # lower half of the title: this disc's copyright lines, the US logo above them
                t=tim(v).copy();t[CUT3:]=tim(b)[CUT3:];new[j]=onto(swap(b,v),t)     # all six pieces share one palette in the game
        if f=='MEMCARD':merge(new,[(0,0,i) for i in range(6)],MERGE3)
        SHEET.extend((f'{f} {j}',J[j][3],new[j]) for j in new);archive(rel,new,f=='MEMCARD')
CUT3=66;MERGE3=12
def merge(new,K,n):
    """merge the n closest pairs of shades in a palette that pictures K share"""
    q=pal256(new[K[0]]);assert all(pal256(new[k]).tobytes()==q.tobytes() for k in K);I={k:idx(new[k]) for k in K};C=sum(np.bincount(i.ravel(),minlength=256) for i in I.values()).astype(float)
    P=np.stack([(q>>s&31).astype(float) for s in(0,5,10)],1);mp=np.arange(256);live=np.nonzero(C)[0].tolist()
    for _ in range(n):
        A=np.array(live);d=((P[A][:,None]-P[A][None])**2).sum(2)+1e9*((q[A]==0)[:,None]!=(q[A]==0)[None]);d=d*np.sqrt(np.minimum(C[A][:,None],C[A][None]));d[np.tril_indices(len(A))]=1e18
        i,j=np.unravel_index(d.argmin(),d.shape);a,b=(A[i],A[j]) if C[A[i]]>=C[A[j]] else (A[j],A[i]);mp[mp==b]=a;C[a]+=C[b];live.remove(b)
    e=max(np.abs(P[mp[i]]-P[i]).max() for i in np.nonzero(np.arange(256)!=mp)[0]);print('merged',n,'shades; largest change',e,'of 31')
    for k in K:new[k]=setidx(new[k],mp[I[k]].astype(np.uint8))
def pal256(b):return np.frombuffer(b,'<u2',256,parts(b)[1])
def title2():
    rel='G2DATA/TITLE/TITLE.BIN';J=load('work/jp/'+rel);U=load('work/pb2/TITLE.BIN');new={}
    for k in((0,0),(0,1)):
        b=J[k][3];t=tim(U[k][3]).copy();t[CUT2:]=tim(b)[CUT2:];new[k]=quant(b,t);SHEET.append(('G2 title',b,new[k]))
    archive(rel,new)
CUT2=180
def anim():
    """GunBullet's exploding logo: the US frames are larger, so the closest shades are merged until the file fits its old space"""
    rel='G1DATA/STAGE/00/STGDAT00.BIN';J=load('work/jp/'+rel);U=load('work/pb1/STG0/STAGE00.BIN');K=[(0,i) for i in range(5,11)]+[(1,1)]
    sz=lambda b:-(-len(pack(b))//4)*4
    q=np.frombuffer(U[K[0]][3],'<u2',256,parts(U[K[0]][3])[1]);I={k:idx(U[k][3]) for k in K};C=sum(np.bincount(i.ravel(),minlength=256) for i in I.values());used=[int(c) for c in np.nonzero(C)[0]]
    assert all(U[k][3][parts(U[k][3])[1]:][:512]==q.tobytes() for k in K)
    rgb=np.stack([(q>>s&31).astype(int) for s in(0,5,10)],1);mp=np.arange(256);tab=load('work/jp/'+rel);head=size(rel)-sum(v[2]-v[1] for v in tab.values());room=size(rel)-head-sum(sz(J[k][3]) for k in J if k not in K);n=0
    while True:
        if n%3==0:
            v={k:setidx(U[k][3],mp[I[k]]) for k in K}
            if sum(map(sz,v.values()))<=room:break
        w=lambda a:sum(C[c] for c in used if mp[c]==a);live=sorted({int(mp[c]) for c in used})
        _,a,b=min((((rgb[a]-rgb[b])**2).sum()*min(w(a),w(b))**.5,a,b) for i,a in enumerate(live) for b in live[i+1:] if (q[a]==0)==(q[b]==0))
        a,b=(a,b) if w(a)>=w(b) else (b,a);mp[mp==b]=a;n+=1
    print('logo animation: shades',len(used),'->',len(used)-n);new={k:J[k][3] for k in J}
    for k in K:new[k]=swap(J[k][3],v[k]);SHEET.append((f'anim {k}',J[k][3],new[k]))
    archive(rel,new)
def quest():
    from story1 import blocks,stretch
    for f,k in(('QDCTIM1',2),('QDCTIM2',8),('QDCTIM3',18),('QDCTIM4',2),('QDOTIM0',30)):
        rel=f'G1DATA/QUEST/{f}.BIN';d=bytearray(open('work/jp/'+rel,'rb').read());A=blocks(bytes(d));U=blocks(open(f'work/pb1/QUEST/{f}.BIN','rb').read())
        assert len(A)==len(U);e=A[k+1][0] if k+1<len(A) else len(d);a=A[k][0];b=swap(A[k][1],U[k][1]);q=stretch(b,e-a);assert q,(f,len(pack(b)),e-a)
        d[a:e]=q;C=blocks(bytes(d));assert [x for i,x in enumerate(C) if i!=k]==[x for i,x in enumerate(A) if i!=k] and C[k]==(a,b);SHEET.append((f,A[k][1],b));out(rel,bytes(d),size(rel))
def text(d,p,old,new):
    o=old.encode('cp932');n=new.encode('cp932')
    if d[p:p+len(n)]==n:return
    assert d[p:p+len(o)]==o and d[p+len(o)]==0,hex(p);z=len(o)
    while d[p+z]==0 and z<len(n):z+=1
    assert len(n)<=z and d[p+z]==0,(new,len(n),z);d[p:p+max(z,len(o))]=n.ljust(max(z,len(o)),b'\0')
def programs():
    # GunBullet: title screen, loading screen, credits heading, save heading
    rel='PROGBIN/GAME01.BIN';d=bytearray(src(rel));jp=open('work/jp/'+rel,'rb').read();u=open('work/pb1/PRG/DEMO.PRG','rb').read();s=open('work/pb1/SLUS_004.81','rb').read()
    b=unlz(jp,0x5d5868)[0];v=unlz(u,0x24cc)[0];t=tim(v).copy();t[CUT1:]=tim(b)[CUT1:];n=quant(b,t);print(' title',lzput(d,0x5d5868,n));SHEET.append(('G1 title',b,n))
    for p,q in zip((0x657054,0x6585d4,0x659b74,0x65b034),(0x6b06c,0x6c510,0x6d9d8,0x6ef00)):
        b=unlz(jp,p)[0];n=swap(b,unlz(s,q)[0]);print(' loading',lzput(d,p,n));SHEET.append(('G1 load',b,n))
    text(d,0x82ab86,'A_GUNBULLET STAFF','A_POINTBLANK STAFF');text(d,0x842760,'ＧＵＮＢＵＬＬＥＴ－','ＰＯＩＮＴＢＬＡＮＫ');out(rel,bytes(d),size(rel))
    rel='PROGBIN/GAME02.BIN';d=bytearray(src(rel));jp=open('work/jp/'+rel,'rb').read();import glob;s=open([p for p in glob.glob('work/pb2/**/RSS.BIN',recursive=True)][0],'rb').read()
    for p,q in zip((0x589fe4,0x58c7e0,0x58ea44,0x590ae8),(0x64f68,0x67264,0x69270,0x6b1ec)):
        b=unlz(jp,p)[0];n=swap(b,unlz(s,q)[0]);print(' loading',lzput(d,p,n));SHEET.append(('G2 load',b,n))
    text(d,0x681b4e,'B_PS GUNBARL STAFF','B_POINTBLANK STAFF');text(d,0x68bb90,'ガンバァール：セーブデータです','ＰＯＩＮＴ　ＢＬＡＮＫ　２');out(rel,bytes(d),size(rel))
    rel='PROGBIN/GAME03.BIN';d=bytearray(src(rel));text(d,0x59f6a8,'ガンバリィーナ　セーブデータ','ＰＯＩＮＴ　ＢＬＡＮＫ　３');jp=open('work/jp/'+rel,'rb').read()
    h=[q*4 for q in np.nonzero(np.frombuffer(jp[:len(jp)//4*4],'<u4')==1452)[0].tolist()];h=[q for q in h if (lambda r:r and len(r[0])==1452 and r[0][:12]==b'\2\0\0\0\x0c\0\0\0\x8c\5\0\0')(unlz(jp,q))];assert len(h)==20   # "Press START!" buttons: ten Japanese, then the same ten in English
    for i in range(10):print(' button',lzput(d,h[i],unlz(jp,h[10+i])[0]))
    out(rel,bytes(d),size(rel))
    rel='SLPS_251.65';d=bytearray(src(rel));text(d,0x2eac18,'　ガンバリコレクション　ｐｌｕｓ　タイムクライシス',SAVE);out(rel,bytes(d),size(rel))
CUT1=134
SAVE='Ｐｏｉｎｔ　Ｂｌａｎｋ　＋　Ｔｉｍｅ　Ｃｒｉｓｉｓ'
# ---- collection menu pictures
def repal(b,rgba,n=256):
    """RGBA (alpha 0-255) into texture b with a palette of its own; alpha is stored 0-128"""
    w,h,psm,co,cs,po,ps=ptex.info(b);assert psm==0x13 and rgba.shape==(h,w,4)
    v=rgba.astype(float);v[...,3]=np.rint(v[...,3]*128/255);v[v[...,3]<4]=0;f=v.reshape(-1,4)
    u,c=np.unique(np.rint(f/[4,4,4,8]),axis=0,return_counts=True);u=u*[4,4,4,8];u=u[(u[:,3]>0)|(u.sum(1)==0)];rs=np.random.RandomState(0)
    opaque=f[f[:,3]>0];k=opaque[rs.permutation(len(opaque))[:20000]];W=np.array([1,1,1,1.6]);C=k[rs.permutation(len(k))[:n-1]]*W
    P,_=kmeans2(k*W,C,iter=20,minit='matrix',missing='warn');P=np.vstack([np.zeros(4),np.rint(P/W)]).clip(0,[255,255,255,128])
    i=np.concatenate([((g[:,None]*W-P*W)**2).sum(2).argmin(1) for g in np.array_split(f,64)]);i[f[:,3]==0]=0
    q=np.zeros((256,4),np.uint8);q[:len(P)]=P;a=np.arange(256);z=np.zeros_like(q);z[(a&~0x18)|((a&8)<<1)|((a&16)>>1)]=q
    o=bytearray(b);o[co:co+1024]=z.tobytes();o[po:po+w*h]=i.astype(np.uint8).tobytes();o=bytes(o);assert ptex.info(o)==ptex.info(b);return o
def sepia(im):
    """a logo in the book's brown print"""
    a=np.asarray(im).astype(float);l=a[...,:3]@[.35,.5,.15]/255;P=np.array([(60,16,4),(150,62,14),(214,128,48),(255,226,160),(255,250,226)],float)
    o=np.stack([np.interp(l,[0,.25,.5,.8,1],P[:,k]) for k in range(3)]+[a[...,3]],2);return Image.fromarray(o.astype(np.uint8),'RGBA')
def carve(a,name,cx,cy,w,rot,flip,src_=None,box=None,glow=True):
    from PIL import ImageFilter
    im=Image.fromarray(np.dstack([a[...,:3],np.full(a.shape[:2],255)]).astype(np.uint8),'RGBA')
    if box:                                                                              # clear the old logo: matching parchment from the other half of the spread
        x0,y0,x1,y1=box;m=Image.new('L',im.size);m.paste(255,(x0+3,y0+3,x1-3,y1-3));m=m.filter(ImageFilter.GaussianBlur(2));im.paste(im.transform(im.size,Image.AFFINE,(1,0,-src_,0,1,0)),(0,0),m)
    L=sepia(Image.open(ART+name+'.png'));L=L.resize((w*4,round(L.height*w*4/L.width)),Image.LANCZOS)
    if flip:L=L.transpose(Image.FLIP_LEFT_RIGHT);rot=-rot
    L=L.rotate(rot,Image.BICUBIC,expand=True);L=L.resize((L.width//4,L.height//4),Image.LANCZOS);p=(round(cx-L.width/2),round(cy-L.height/2))
    if glow:
        g=Image.new('L',im.size);g.paste(L.getchannel('A'),p);g=g.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2)).point(lambda v:int(v*.75));im.paste((255,232,170,255),(0,0),g)
    im.alpha_composite(L,p);o=a.copy();o[...,:3]=np.asarray(im)[...,:3];return o
def shell():
    done=set()
    for f,COL in((1,256),(1,224),(1,192),(1,160),(10,256),(11,256),(11,160),(11,112),(11,80),(11,56),(12,256),(12,160),(12,112)):
        rel=f'DATA/TITLE/TITLE{f}.BIN';d=src(rel);new={}
        if f in done:continue
        mark=len(SHEET)
        J={p:b for p,_,b,_ in wleaves(open('work/jp/'+rel,'rb').read())}
        for p,_,b,_ in wleaves(d):
            if b[16:24].split(b'\0')[0].upper() in(b'COVER1',b'R-PAGE1',b'R-PAGE2'):b=J[p]      # always start from the untouched page
            if b[:4]!=b'P2IG':continue
            n=b[16:24].split(b'\0')[0].decode('latin1').upper();q=None
            if (f,n) in LOGO:q=repal(b,np.asarray(Image.open(ART+LOGO[f,n]+'.png').convert('RGBA')),COL)
            elif f==1 and n=='COVER1':
                a=ptex.read(b);a=carve(a,'cut1',44,167,37,8,False,glow=False);a=carve(a,'cut3',147,159,29,0,False,glow=False);a=carve(a,'cut2',76,209,32,0,False,glow=False);q=ptex.write(b,a)
            elif f==1 and n=='R-PAGE2':q=ptex.write(b,carve(ptex.read(b),'cut3',147,163,54,4,False,88,(112,144,186,186)))
            elif f==1 and n=='R-PAGE1':
                a=carve(ptex.read(b),'cut1',154,164,54,8,True,88,(124,144,184,186));q=ptex.write(b,carve(a,'cut2',142,211,56,6,True,88,(108,191,180,234)))
            if q:new[p]=q;SHEET.append((f'T{f} {n}',b,q))
        r=rebuild(d,new);assert {p:b for p,_,b,_ in wleaves(r)}=={p:new.get(p,b) for p,_,b,_ in wleaves(d)}
        if len(r)<=size(rel):done.add(f);print(COL,'colours');out(rel,r,size(rel))
        else:print(rel,COL,'colours: over by',len(r)-size(rel));del SHEET[mark:]
    assert done=={1,10,11,12}
LOGO={(1,'GUNVARI'):'title',(10,'GUNBULLE'):'new_GUNBULLE',(11,'GUNBARL'):'new_GUNBARL',(12,'GUNBALIN'):'new_GUNBALIN'}
SHEET=[]
def job(n):globals()[n]();return SHEET
def main():
    with ProcessPoolExecutor(6) as ex:S=sum(ex.map(job,('shell','g3','quest','programs','title2','anim')),[])
    if '--sheet' not in sys.argv:return
    W=Image.new('RGB',(1560,3000),(90,90,90));x=y=h=0
    for t,a,b in S:
        for q in(a,b):
            if q[:4]==b'P2IG':c=ptex.read(q).astype(float);k=np.minimum(c[...,3:]/128,1);i=Image.fromarray((c[...,:3]*k+90*(1-k)).astype(np.uint8))
            else:i=Image.fromarray(tim(q))
            i.thumbnail((256,256))
            if x+i.width>1560:x=0;y+=h+4;h=0
            W.paste(i,(x,y));x+=i.width+3;h=max(h,i.height)
    W.crop((0,0,1560,min(3000,y+h))).save('build/brand.png')
if __name__=='__main__':main()
