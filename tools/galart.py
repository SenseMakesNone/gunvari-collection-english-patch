"""Gallery texts, Notice (DATA/TITLE/TITLE10-17) and Extra Stage pictures (DATA/STAGE/STG01-04) in English. Text: patch/gallery_data.py.
Runs before brand.py, which adds the three logos to TITLE10-12. Preview: build/galart.png"""
import os,sys,re
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R);sys.path[:0]=['tools','patch']
import ptex,swiz
from wplz import leaves
from wpack import rebuild
from gallery_data import ROWS,CAP,PANEL,WORD
F='C:/Windows/Fonts/'
font=lambda n,s:ImageFont.truetype(F+n,s)
def rgba(b):return ptex.palette(b)[swiz.indices(b)]
def store(b,new):
    """nearest colour of the picture's own palette; untouched pixels keep their index"""
    p=ptex.palette(b).astype(int);i=swiz.indices(b).copy();ch=(p[i]!=new).any(2);u,inv=np.unique(new[ch].astype(int),axis=0,return_inverse=True)
    if len(u):d=(p[None]-u[:,None])**2;d[...,3]*=4;i[ch]=d.sum(2).argmin(1)[inv.reshape(-1)]
    if b[12]&8 and ptex.info(b)[2]==0x13:
        w,h,psm,co,cs,po,ps=ptex.info(b);f=np.zeros(w*h,np.uint8);f[swiz.order(w,h,8).reshape(-1)]=i.reshape(-1);o=bytearray(b);o[po:po+len(f)]=f.tobytes();o=bytes(o);assert (swiz.indices(o)==i).all();return o
    if b[12]&8:return swiz.write(b,i)
    f=i.reshape(-1).astype(np.uint8)
    if ptex.info(b)[2]==0x14:f=f[::2]|f[1::2]<<4
    po=ptex.info(b)[5];o=bytearray(b);o[po:po+len(f)]=f.tobytes();return bytes(o)
def wrap(t,f,w):
    L=[''];
    for x in t.split(' '):
        n=(L[-1]+' '+x) if L[-1] else x
        if f.getlength(n)<=w:L[-1]=n
        else:L.append(x)
    return L
def text(b,lines,f,x,y0,step,colour):
    """light lettering on an empty picture"""
    w,h=ptex.info(b)[:2];m=Image.new('L',(w,h));d=ImageDraw.Draw(m)
    for n,l in enumerate(lines):
        assert x+f.getlength(l)<=w-2,(l,f.getlength(l));d.text((x,y0+n*step),l,font=f,fill=255,anchor='ls')
    k=np.asarray(m).astype(float)[...,None]/255;a=np.zeros((h,w,4));p=ptex.palette(b)
    a[...,:3]=k*np.array(colour)
    soft=len(np.unique(p[:,3]))>4;a[...,3]=k[...,0]*128 if soft else np.where(k[...,0]>.35,128,0)
    return store(b,np.rint(a).astype(int))
def put(S,t,fn,px,box,grow=0,ss=4):
    """mask of text centred in box, squeezed to its width"""
    x0,y0,x1,y1=box;f=font(fn,px*ss);l,_,r,_=f.getbbox(t);tp=f.getbbox('H')[1];bt=f.getbbox('H')[3];m=Image.new('L',(r-l+4*ss,bt-tp+4*ss));ImageDraw.Draw(m).text((2*ss-l,2*ss-tp),t,font=f,fill=255)
    w=min(x1-x0,round(m.width/ss));m=m.resize((w,round(m.height/ss)),Image.LANCZOS);o=Image.new('L',S);o.paste(m,(round((x0+x1-w)/2),round((y0+y1-m.height)/2)))
    return o.filter(ImageFilter.MaxFilter(2*grow+1)) if grow else o
def mix(a,m,c):
    k=np.asarray(m).astype(float)[...,None]/255;a[...,:3]=a[...,:3]*(1-k)+np.array(c)*k;a[...,3]=np.maximum(a[...,3],np.where(k[...,0]>.3,a[...,3].max() if a[...,3].max() else 128,0))
def panel(b,t):
    a=rgba(b).astype(float);h,w=a.shape[:2];bg=a[0,0].copy();red=a.reshape(-1,4)[(a.reshape(-1,4)[:,0]-a.reshape(-1,4)[:,1]).argmax()][:3].copy();a[:]=bg;ss=4;f=font('ArchivoNarrow-SemiBold.ttf',40*ss);parts=re.split('[{}]',t)
    W=sum(f.getlength(p) for p in parts)/ss;s=min(1,(w-40)/W);x=(w-W*s)/2
    for n,p in enumerate(parts):
        L=f.getlength(p);m=Image.new('L',(int(L)+8,h*ss));ImageDraw.Draw(m).text((0,46*ss),p,font=f,fill=255,anchor='ls');m=m.resize((max(1,round(m.width/ss*s)),h),Image.LANCZOS);o=Image.new('L',(w,h));o.paste(m,(round(x),0));mix(a,o,red if n%2 else (0,0,0));x+=L/ss*s
    a[...,3]=bg[3];return store(b,np.rint(a).astype(int))
def clear(a,x0,y0,x1,y1):
    t=np.linspace(0,1,x1-x0)[None,:,None];a[y0:y1,x0:x1]=a[y0:y1,x0-1:x0]*(1-t)+a[y0:y1,x1:x1+1]*t
def word(b,t,n):
    a=rgba(b).astype(float);h,w=a.shape[:2];S=(w,h);A='ArchivoNarrow-Bold.ttf'
    if n[:4]=='KIRE':clear(a,9,5,w-9,h-5);mix(a,put(S,t,A,18,(5,4,w-5,h-3),1),(20,0,0));mix(a,put(S,t,A,18,(6,4,w-6,h-3)),(255,255,255))
    elif n=='SCORE010':
        q=np.zeros((h,w),bool);q[4:56]=(a[4:56,:,0]>a[4:56,:,1]*.8);q=np.asarray(Image.fromarray(q).convert('L').filter(ImageFilter.MaxFilter(5)))>0;q[:4]=q[58:]=0;q[:,:7]=q[:,w-6:]=0;a[q]=a[~q].mean(0)
        for _ in range(1500):n4=(np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/4;a[q]=n4[q]      # letters removed, surroundings run together
        for i,l in enumerate(t.split('\n')):g=(10,8+22*i,w-10,30+22*i);mix(a,put(S,l,A,21,g,1),(200,20,0));mix(a,put(S,l,A,21,g),(255,240,90))
    elif n=='UTUNA000':
        wh=a[...,:3].min(2)>225
        for y in range(7,h-10):
            q=np.nonzero(wh[y])[0]
            if len(q)>3:a[y,q[0]:q[-1]+1]=(255,255,255,a[h//2,w//2,3])
        for l,g,px in(("DON'T",(12,9,w-28,24),17),('SHOOT!',(12,24,w-24,40),17),('LIFE -1',(12,41,w-30,52),11)):mix(a,put(S,l,A,px,g),(0,0,0))
    else:
        L=t.split('\n');vis=a[a[...,3]>40];ol=None;c=vis[:,:3]
        if n in('SKIP0000','KOUSIN00') or n[:3]=='1.6':ol=(0,0,0) if n!='KOUSIN00' else (70,20,160)
        lum=c.sum(1);fill=c[lum>=lum.max()*.9].mean(0) if len(c) else (255,255,255)
        if ol is None and (lum<90).any():ol=(0,0,0)
        if n=='SKIP0000':ol,fill=(20,20,20),(255,255,255)
        if n[:3]=='1.6':ol,fill=(255,255,255),(0,0,0)                 # black letters with a white rim
        if n=='KOUSIN00':ol,fill=(255,255,255),(130,20,200)
        a[:]=0;px={1:min(h-8,40),2:25}[len(L)]
        if n in('BAR0001',):px=20
        for i,l in enumerate(L):
            g=(3,h*i//len(L),w-3,h*(i+1)//len(L))
            if ol:mix(a,put(S,l,A,px,(4,g[1],w-4,g[3]),2 if h>40 else 1),ol)
            mix(a,put(S,l,A,px,(4,g[1],w-4,g[3])),fill)
        a[...,3]=np.where(a[...,:3].sum(2)+(a[...,3])>40,a[...,3],0)
    return store(b,np.rint(a).clip(0,255).astype(int))
def job(rel):
    d=open('work/jp/DATA/'+rel,'rb').read();n=int(re.search(r'(\d+)\.BIN',rel)[1]);new={};P=[];LV=[(p,b) for p,_,b,_ in leaves(d) if b[:4]==b'P2IG']
    if 'TITLE' in rel:
        rows=[(p,b) for p,b in LV if ptex.info(b)[:2]==(256,16)];caps=[(p,b) for p,b in LV if ptex.info(b)[:2]==(256,128) and p[:2]==(0,3)];f=font('Lato-Bold.ttf',14)
        idx={p[3]:(p,b) for p,b in rows if p[1]!=5};idx.update({'price':(p,b) for p,b in rows if p[1]==5});used=set()
        for a,z,t in ROWS[n]:
            K=[a] if a==z else list(range(a,z+1));L=wrap(t,f,212) if len(K)>1 else [t];assert len(L)<=len(K),(rel,t,len(L),len(K));L+=['']*(len(K)-len(L))
            for k,l in zip(K,L):p,b=idx[k];c=rgba(b);c=c[c[...,3]>100][:,:3];top=c[c.sum(1)>=c.sum(1).max()*.97].mean(0);new[p]=text(b,[l],f,16,12,16,top);used.add(k)
        assert used==set(idx),(rel,used^set(idx))
        if n in CAP:
            assert len(caps)==len(CAP[n]),(rel,len(caps))
            for (p,b),t in zip(caps,CAP[n]):L=wrap(t,f,216);assert len(L)<=5,(rel,L);new[p]=text(b,L,f,12,15,17,(255,255,255))
    else:
        tp,N=PANEL[n];PA=[(p,b) for p,b in LV if p[:2]==(5,1) and ptex.info(b)[0]==512];first={}
        for p,b in PA:
            k=rgba(b)[...,:3].tobytes();num=N[p[2]] if p[2]<len(N) else first[k];first.setdefault(k,num);assert first[k]==num,(rel,p);new[p]=panel(b,tp%num)
        hit=set()
        for p,b in LV:
            nm=b[16:24].split(b'\0')[0].decode('latin1');k=p if p in WORD else nm
            if k in WORD:hit.add(k);new[p]=word(b,WORD[k],nm if k==nm else '1.6' if p[0]==1 else '')
        assert hit==set(WORD),(rel,set(WORD)-hit)
    r=rebuild(d,new);back={p:b for p,_,b,_ in leaves(r)};assert all(back[p]==new.get(p,b) for p,_,b,_ in leaves(d));q='build/files/DATA/'+rel;os.makedirs(os.path.dirname(q),exist_ok=True)
    if len(r)<=len(d):open(q,'wb').write(r.ljust(len(d),b'\0'))
    O=dict(LV);return rel,len(new),len(d),len(r),[(p,rgba(O[p]),rgba(b)) for p,b in new.items()]
def main():
    J=[f'TITLE/TITLE{i}.BIN' for i in range(10,18)]+[f'STAGE/STG0{i}.BIN' for i in(1,2,3,4)];im=Image.new('RGB',(1560,2400),(90,60,120));x=y=rh=0;bad=0
    with ProcessPoolExecutor(6) as ex:
        for rel,c,a,z,P in ex.map(job,J):
            print(rel,c,'pictures',a,'->',z,'TOO LONG' if z>a else '');bad+=z>a
            for p,o,v in P:
                if 'STG0' in rel and rel!='STAGE/STG01.BIN' and p[0]!=5:continue
                t=[]
                for q in((v,) if 'TITLE' in rel else (o,v)):k=np.minimum(q[...,3:]/128.,1);t.append(Image.fromarray((q[...,:3]*k+np.array([90,60,120])*(1-k)).astype(np.uint8)))
                if t[0].width==512:t=t[1:]
                if t[0].height==128 and 'TITLE' in rel:t[0]=t[0].crop((0,0,256,92))
                for i in t:
                    if x+i.width>1560:x=0;y+=rh+3;rh=0
                    im.paste(i,(x,y));x+=i.width+3;rh=max(rh,i.height)
    im.crop((0,0,1560,min(2400,y+rh))).save('build/galart.png')
    if bad:sys.exit('some files too long')
if __name__=='__main__':main()
