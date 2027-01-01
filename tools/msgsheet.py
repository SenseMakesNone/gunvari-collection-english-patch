"""Draw every message exactly as the game groups it (read from the patched programs' own line lists). build/messages_*.png"""
import os,re,struct,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));B=0x450200
E=open('build/files/SLPS_251.65','rb').read();tab=[E[0x231f38+2*i:0x231f38+2*i+2] for i in range(300)]
def cell(c):                         # same steps as the patched routine, reading the same bytes
    if c[0]<0x80:
        h=lambda x:np.frombuffer(E,np.uint8,64,0x232198+128+(x-32)*64).reshape(16,4)
        b=np.hstack([h(c[0]),h(c[1])])
    elif c in tab:b=np.frombuffer(E,np.uint8,128,0x232198+128*tab.index(c)).reshape(16,8)
    else:return np.zeros((15,16),np.uint8)
    return np.stack([b>>4,b&15],2).reshape(16,16)[:15]*17
fo=ImageFont.load_default()
for g,tabs in(('GAME01',[(0xaad680,0xaad8f8),(0xa32e78,0xa33000)]),('GAME02',[(0x9e4728,0x9e4a40)])):
    d=open(f'build/files/PROGBIN/{g}.BIN','rb').read();G=[];cur=[]
    for a,b in tabs:
        for p in struct.unpack_from(f'<{(b-a)//4}I',d,a-B):
            if any(l+B<=p<h+B for l,h in((0x5e27b8,0x5e2c78),(0x65cbe0,0x65d480),(0x593948,0x594528))):
                cur.append(p-B)
            else:
                if cur:G.append(cur)
                cur=[]
    if cur:G.append(cur);cur=[]
    if g=='GAME01':                  # lists built in code: consecutive line loads, one group per 6 lines (options) or 2 (party)
        G+=[[0x83fca0+32*i for i in range(6)],[0x83fd60+32*i for i in range(5)],[0x83fe00+32*i for i in range(6)],[0x83fec0,0x83fee0,0x83ff00],[0x83ff20,0x83ff40],
            [0x83ff60,0x83ff80,0x83ffa0,0x83ffc0],[0x83ffe0,0x83ff80,0x840000,0x840020,0x840040],[0x840060,0x840080,0x8400a0,0x840040],[0x8400c0,0x8400e0],[0x840100,0x840120,0x840140,0x840160],[0x840180,0x8401a0]]
        o=0x841258;G+=[[o,o+32],[o+64,o+96],[o+128,o+160],[o+192,o+160],[o+224,o+256],[o+288,o+320],[o+352,o+384],[o+416,o+448],[o+480,o+512],[o+480,o+544]]+[[o+576+64*i,o+608+64*i] for i in range(15)]
        G+=[[0x667f10,0x667f30],[0x667f50]]
    else:G+=[[0x59b258],[0x59b278]]
    C=5;R=-(-len(G)//C);H=17*7+16;im=Image.new('L',(C*250,R*H),25);dr=ImageDraw.Draw(im)
    for i,L in enumerate(G):
        x,y=i%C*250+8,i//C*H+12;dr.rectangle((x-3,y-2,x+227,y+17*len(L)),fill=60);dr.text((x,y-13),hex(L[0]),font=fo,fill=150)
        for r,o in enumerate(L):
            s=d[o:d.index(0,o)]
            for k in range(0,len(s),2):
                c=cell(s[k:k+2]);X=x+k*8;Y=y+17*r;im.paste(255,(X,Y),Image.fromarray(c))
    im.save(f'build/messages_{g}.png');print(g,len(G),'messages',im.size)
