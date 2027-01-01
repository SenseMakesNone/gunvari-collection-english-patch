"""Draw the English collection-shell graphics and write rebuilt containers to build/files.
shellart.py [ENGLISH_FILTER]  -> build/files/DATA/TITLE/*.BIN and preview build/preview.png"""
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path[:0]=[R+'/tools',R+'/patch']
from wplz import leaves;from wpack import rebuild;import ptex
from shell_text import T,DX
F='C:/Windows/Fonts/'
def mask(size,text,font,px,maxw,cx,cy,sq=1.0):
    """4x supersampled centred single line, shrunk horizontally if wider than maxw."""
    f=ImageFont.truetype(F+font,px*4);l,_,r,_=f.getbbox(text);t=f.getbbox('H')[1]-8*px//10;b=f.getbbox('H')[3]+8*px//10;m=Image.new('L',(r-l+8,b-t+8));ImageDraw.Draw(m).text((4-l,4-t),text,font=f,fill=255)
    w=min(maxw,round(m.width/4*sq));h=round(m.height/4);m=m.resize((w,h),Image.LANCZOS);o=Image.new('L',size);o.paste(m,(round(cx-w/2),round(cy-h/2)));return o
def over(a,m,rgb):
    k=np.asarray(m,float)[...,None]/255;a[...,:3]=a[...,:3]*(1-k)+np.array(rgb)*k
    a[...,3]=np.maximum(a[...,3],np.where(k[...,0]>.02,128,0))
def grow(m,n):return m.filter(ImageFilter.MaxFilter(2*n+1))
def shift(m,x,y):
    o=Image.new('L',m.size);o.paste(m,(x,y));return o
def clear(a,x0,y0,x1,y1):
    t=np.linspace(0,1,x1-x0)[None,:,None];a[y0:y1,x0:x1]=a[y0:y1,x0-1:x0]*(1-t)+a[y0:y1,x1:x1+1]*t
def draw(style,b,en,name):
    a=ptex.read(b).astype(float);h,w=a.shape[:2];S=(w,h)
    if style=='label':
        a[:]=0;m=mask(S,en,'Lato-Bold.ttf',25,w-8,w/2+DX.get(name,0),h/2);a[...,:3]=np.asarray(m)[...,None];a[...,3]=np.where(np.asarray(m)>8,128,0)
    elif style=='msg':
        a[:]=0;f=ImageFont.truetype(F+'tahoma.ttf',15);m=Image.new('L',S);d=ImageDraw.Draw(m)
        for i,l in enumerate(en.split('\n')):
            assert d.textlength(l,font=f)<=238,(name,l);d.text((9,15+16*i),l,font=f,fill=255)
        g=np.asarray(m);a[...,:3]=g[...,None];a[...,3]=np.where((g>8)|(np.asarray(grow(m,1))>90),128,0)
    elif style=='space':
        ic=a[66:94,128:154].copy();ic[(np.abs(ic[...,0]-ic[...,1])<25)&(ic[...,3]<1)]=0;a[:]=0;f=ImageFont.truetype(F+'tahoma.ttf',26);m=Image.new('L',S);d=ImageDraw.Draw(m);at=None
        for i,l in enumerate(en.split('\n')):
            q,_,r=l.partition('@');assert d.textlength(l,font=f)<=w-16,(name,l,d.textlength(l,font=f));d.text((4,26+32*i),q,font=f,fill=255,anchor='ls')
            if r:x=int(4+d.textlength(q,font=f));at=(x,3+32*i);d.text((x+28,26+32*i),r.lstrip(),font=f,fill=255,anchor='ls')
        g=np.asarray(m);a[...,:3]=g[...,None];a[...,3]=np.where((g>8)|(np.asarray(grow(m,1))>90),128,0);x,y=at;a[y:y+28,x:x+26]=ic
    elif style=='strip':
        a[6:h-6,6:w-6]=a[h//2,7];over(a,mask(S,en,'ArchivoNarrow-SemiBold.ttf',34,w-36,w/2,h/2),(255,255,255))
    else:
        # region, font size, fill, outline, shadow
        reg,px,col,ol,sh={'button':((9,9,115,51),27,(255,20,0),(255,190,0),(150,156,152)),
           'bar':((14,13,240,51),32,(255,235,0),None,(130,40,0)),
           'level':((10,11,244,51),30,(255,255,255),(0,0,0),None),
           'pill':((8,13,96,53) if name=='LOAD' else (28,13,120,53),25,(255,175,0),(255,240,60),(120,0,0)),
           'frame':((14,192,240,244),35,None,None,None),
           'guncon':((177,9,248,55),20,(205,208,214),None,None),
           'sign':((22,16,107,48),30,(110,10,5),None,None)}[style]
        if style=='frame':col,ol,sh={'RED':((255,100,0),(255,240,0),(110,0,0)),'YELLOW':((0,0,255),(0,220,255),(150,90,0)),'BLUE':((30,180,0),(70,240,60),(0,0,110)),'GREEN':((255,30,0),(255,120,0),(0,70,0))}[name]
        x0,y0,x1,y1=reg
        if style=='sign':clear(a,*reg)
        else:
            c,n=np.unique(a[y0:y1,x0:x1].reshape(-1,4),axis=0,return_counts=True);a[y0:y1,x0:x1]=c[n.argmax()]
            if style!='guncon':
                for y in list(range(max(0,y0-6),y0))+list(range(y1,min(h,y1+11))):  # bevel rows are flat too: use each row's commonest colour
                    if style=='frame' and y<y0:continue
                    c,n=np.unique(a[y,x0+4:x1-4],axis=0,return_counts=True);a[y,x0+4:x1-4]=c[n.argmax()]
        m=mask(S,en,'Almendra-Bold.ttf' if style=='sign' else 'Montserrat-Black.ttf',px,x1-x0-(2 if style=='guncon' else 10),(x0+x1)/2,(y0+y1)/2)
        o=grow(m,1) if ol else m
        if sh:over(a,shift(o,2,2).filter(ImageFilter.GaussianBlur(1)),sh)
        if ol:over(a,o,ol)
        over(a,m,col)
    return ptex.write(b,np.rint(a).clip(0,255).astype(np.uint8))
def show(b):
    a=ptex.read(b).astype(float);k=np.minimum(a[...,3:]/128,1);return Image.fromarray((a[...,:3]*k+90*(1-k)).astype(np.uint8))
def main():
    only=sys.argv[1] if len(sys.argv)>1 else None;prev=[];orig={}
    for f in sorted({k[0] for k in T}):
        d=open(f'{R}/work/jp/DATA/TITLE/{f}.BIN','rb').read();new={};hit=set()
        for p,o,b,_ in leaves(d):
            if b[:4]!=b'P2IG':continue
            n=b[16:24].split(b'\0')[0].decode('latin1');k=(f,p) if (f,p) in T else (f,n)
            if k not in T:continue
            hit.add(k);st,jp,en=T[k]
            if only and en!=only:continue
            new[p]=draw(st,b,en,n);orig[b]=k;prev.append((show(b),show(new[p])))
        miss={k for k in T if k[0]==f}-hit
        if miss:sys.exit(f'not found: {miss}')
        if not new:continue
        r=rebuild(d,new);back={p:b for p,_,b,_ in leaves(r)}
        assert all(back[p]==new.get(p,b) for p,_,b,_ in leaves(d))
        print(f,len(new),'images, size change',len(r)-len(d));os.makedirs(R+'/build/files/DATA/TITLE',exist_ok=True);open(f'{R}/build/files/DATA/TITLE/{f}.BIN','wb').write(r)
    W=1560;x=y=rh=0;o=Image.new('RGB',(W,3000),(70,0,70))
    for a,b in prev:
        if b.height==256 and b.width==256 and a.width==256:pass
        if x+b.width>W:x=0;y+=rh+4;rh=0
        o.paste(b,(x,y));x+=b.width+4;rh=max(rh,b.height)
    o.crop((0,0,W,min(3000,y+rh))).save(R+'/build/preview.png')
if __name__=='__main__':main()
