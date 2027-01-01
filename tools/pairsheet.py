"""pairsheet.py OUT.png GAME FILE [from to] : Japanese picture (top) over US picture (bottom)."""
import os,sys,pickle
import numpy as np
from PIL import Image,ImageDraw
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path.insert(0,'tools')
from gunlz import tim
A=pickle.load(open('work/pairs.pkl','rb'));out,g=sys.argv[1:3];fs=sys.argv[3].split(',')
S=float(os.environ.get('S','1'));W=1500;x=y=h=0;P=[]
for r in A:
    if r[0]!=g or r[1].split('.')[0] not in fs or r[5] is None:continue
    a=Image.fromarray(tim(r[6]));b=Image.fromarray(tim(r[7])) if r[8] else Image.new('RGB',(8,8),'red')
    if S!=1:a,b=[i.resize((int(i.width*S),int(i.height*S)),0) for i in(a,b)]
    w=max(a.width,b.width,44);H=12+a.height+3+b.height
    if x+w>W:x=0;y+=h+6;h=0
    P.append((x,y,a,b,'.'.join(map(str,r[2]))+('~' if r[5]!=r[8] else '')));x+=w+5;h=max(h,H)
o=Image.new('RGB',(W,y+h),(70,0,90));d=ImageDraw.Draw(o)
for x,y,a,b,t in P:d.text((x,y),t,fill='yellow');o.paste(a,(x,y+12));o.paste(b,(x,y+15+a.height))
o.save(out);print(out,o.size,len(P))
