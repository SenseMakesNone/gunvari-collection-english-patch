"""itch.io banner (960x300, drawn at twice the size) and page background (1920x1080) from the translator's logo. Writes release/itch"""
import os,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));O=R+'/release/itch/';D=(0,4,29);CY=(110,235,255);PK=(255,80,240);VI=(110,60,230)
F=lambda z:ImageFont.truetype('C:/Windows/Fonts/Lato-Bold.ttf',z)
def neon(base,draw,glow=1.,core=1.):
    """add line work with a blurred glow; draw(d) paints on black"""
    l=Image.new('RGB',base.size);draw(ImageDraw.Draw(l));o=base
    for r,k in((26,.9*glow),(9,.7*glow),(1,core)):o=ImageChops.add(o,l.filter(ImageFilter.GaussianBlur(r)).point(lambda v,k=k:min(255,int(v*k))))
    return o
def target(d,x,y,r,c,w):
    for q in(1,.62):d.ellipse((x-r*q,y-r*q,x+r*q,y+r*q),outline=c,width=w)
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):d.line((x+a*r*.4,y+b*r*.4,x+a*r*1.25,y+b*r*1.25),fill=c,width=w)
    d.ellipse((x-w*1.6,y-w*1.6,x+w*1.6,y+w*1.6),fill=c)
def logo(o,n,x,y):
    g=np.asarray(Image.open(R+'/patch/logos/sense_makes_none_dark.png').convert('RGB').resize((n,n),Image.LANCZOS)).astype(float);r=np.linspace(-1,1,n)
    m=np.clip((1-np.hypot(*np.meshgrid(r,r)))/.12,0,1)[...,None];b=np.asarray(o.crop((x,y,x+n,y+n))).astype(float);o.paste(Image.fromarray((g*m+b*(1-m)).astype(np.uint8)),(x,y))
def banner():
    W,H=1920,600;o=Image.new('RGB',(W,H),D)
    o=neon(o,lambda d:[target(d,1790,110,120,(20,75,95),4),target(d,1640,540,70,(80,20,80),4)],.5,.8);logo(o,560,40,20);d=ImageDraw.Draw(o)
    d.text((640,185),'Gunvari Collection',font=F(118),fill='white',anchor='lm');d.text((640,310),'+ Time Crisis',font=F(118),fill='white',anchor='lm')
    o=neon(o,lambda d:d.line((644,400,1500,400),fill=PK,width=6));d=ImageDraw.Draw(o)
    d.text((640,465),'English patch for PlayStation 2',font=F(62),fill=CY,anchor='lm');o.save(O+'banner.png')
def background():
    W,H=1920,1080;y,x=np.mgrid[0:H,0:W].astype(float);b=np.zeros((H,W,3))+D
    for cx,cy,s,c,k in((150,220,420,VI,.42),(1800,850,460,VI,.42),(1780,140,300,PK,.13),(120,960,320,CY,.11)):b+=sum(np.exp(-((x-cx)**2+(y-cy-j*H)**2)/(2*s*s)) for j in range(-2,3))[...,None]*np.array(c)*k   # wraps top to bottom
    b+=np.random.default_rng(1).random((H,W,1))-.5                                              # hides colour steps
    o=Image.fromarray(b.clip(0,255).astype(np.uint8));dim=lambda c,k:tuple(int(v*k) for v in c)
    def art(d):
        for X,Y,r,c,k in((235,250,150,CY,.75),(90,640,85,PK,.65),(330,890,110,VI,.9),(1690,300,105,PK,.65),(1840,600,75,CY,.6),(1650,845,155,CY,.7)):[target(d,X,Y+j*H,r,dim(c,k),4) for j in range(3)]
        rn=random.Random(4)
        for _ in range(34):
            X=rn.choice((rn.randint(10,440),rn.randint(1480,1910)));Y=rn.randint(10,1070);q=rn.randint(2,4);c=dim(rn.choice((CY,PK)),.6);[d.ellipse((X-q,Y+j*H-q,X+q,Y+j*H+q),fill=c) for j in range(3)]
    t=Image.new('RGB',(W,H*3));[t.paste(o,(0,j*H)) for j in range(3)];neon(t,art,.8,.8).crop((0,H,W,H*2)).save(O+'background.png')   # repeats down the page without a join
banner();background()
b=Image.open(O+'background.png');p=b.copy();c=Image.new('RGB',(960,1080),(8,10,34));c.paste(Image.open(O+'banner.png').resize((960,300),Image.LANCZOS),(0,0));d=ImageDraw.Draw(c)
for i,t in enumerate(('An unofficial English translation of Gunvari Collection + Time Crisis,','the 2002 PlayStation 2 disc that was only released in Japan.')):d.text((30,335+i*30),t,font=F(20),fill=(230,235,250))
for i,n in enumerate(('2-collection-menu','4-point-blank-2','7-time-crisis','8-pause-screen')):c.paste(Image.open(f'{O}screenshots/{n}.png').convert('RGB').resize((435,326)),(30+i%2*465,415+i//2*346))
p.paste(c,(480,0));p.save(R+'/build/itch_preview.png')
