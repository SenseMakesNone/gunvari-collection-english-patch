"""Narrow (8x16) letters for the two game fonts.
Stage font (STGCOM and its copies): the 96 half cells in the three empty rows of page 2, in ASCII order.
Menu font (SELCOM 0.24, THMCOM 0.22): half cells of kanji that no text in GunBarl uses."""
import os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
import numpy as np
from fontmock import glyphs,STY
# order chosen (work/order.py) so that no letter with ink in its last column has an inked neighbour: the game samples half a texel too far
CH=' yiKd9Jwzs?8anO(E&QPu6UXZ5-o/,0p)t1NL!WHC4vrhg3qTbVcSR:+"mf.M\'YFG7Dl=kxBejIA2~'
CELL=[0x102,0x103,0x109,0x10a,0x10b,0x113,0x11b,0x11f,0x121,0x125,0x126,0x129,0x132,0x133,0x134,0x135,0x136,0x13c,0x13f,0x145,0x152,0x15d,0x15e,0x171,0x172,
 0x176,0x179,0x185,0x186,0x18b,0x18f,0x1ab,0x1ae,0x1af,0x1bb,0x1c6,0x1c9,0x1d3,0x1d6][:(len(CH)+1)//2]
def shift(m,dy,dx):o=np.zeros_like(m);o[dy:,dx:]=m[:m.shape[0]-dy,:m.shape[1]-dx];return o
def stage(rgb):
    """page 2 of the stage font with the letters added: white with a dark edge below and right, like the game's own"""
    G=glyphs(STY['A'][0]);o=rgb.copy();assert not o[208:].any()
    for n in range(95):
        m=G[chr(32+n)]>=9;s=(shift(m,0,1)|shift(m,1,0)|shift(m,1,1))&~m;y=208+n//32*16;x=n%32*8;c=o[y:y+16,x:x+8];c[m]=(248,)*3;c[s]=DARK
    return o
DARK=(8,8,8)
def menu(rgb):
    G=glyphs(STY['A'][0]);o=rgb.copy();L={0:0,5:80,9:112,12:176,14:248,15:248}
    for n,ch in enumerate(CH):
        c=CELL[n//2]-256;y=c//16*16;x=c%16*16+n%2*8;o[y:y+16,x:x+8]=np.vectorize(L.get)(G[ch].astype(int))[...,None]
        if n==len(CH)-1 and n%2==0:o[y:y+16,x+8:x+16]=0
    return o
def add(S,u):
    for g,f,k in(('1','STGCOM.BIN',(1,57)),('2','STGCOM.BIN',(1,54)),('2','STGDAT76.BIN',(5,5))):S[g,f,k]=stage(u.jp(g,f,*k)) if (g,f,k) in u.A else stage(raw(g,f,k))
    for k,t in((26,'ABC'),(30,'Hiragana'),(31,'Katakana')):S['2','THMCOM.BIN',(0,k)]=button(t,u.jp('2','THMCOM.BIN',0,k))
    for f,k in(('SELCOM.BIN',(0,24)),('THMCOM.BIN',(0,22))):S['2',f,k]=menu(raw('2',f,k))
def button(t,like):
    """dark lettering on the grey button, in place of the alphabet names on GunBarl's name entry"""
    from PIL import Image,ImageDraw,ImageFont
    m=Image.new('L',(200,40));ImageDraw.Draw(m).text((20,4),t,font=ImageFont.truetype('C:/Windows/Fonts/comicbd.ttf',17),fill=255);m=m.crop(m.getbbox())
    if m.width>52:m=m.resize((52,m.height),Image.LANCZOS)
    a=np.asarray(m)/255.;o=np.zeros_like(like);h,w=a.shape;H,W=o.shape[:2];y=(H-h)//2;x=(W-w)//2
    v=(206*(1-a)+8*a);v[a<.08]=0;o[y:y+h,x:x+w]=v[...,None].astype(np.uint8);return o
def raw(g,f,k):
    import glob
    from gunpairs import load
    from gunart import tim
    p,=glob.glob(f'{R}/work/jp/G{g}DATA/**/{f}',recursive=True);return tim(load(p)[k][3])
