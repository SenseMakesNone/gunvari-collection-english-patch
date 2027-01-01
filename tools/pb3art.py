"""GunBalina (Point Blank 3) menus, messages and stage captions: US pictures (or, where a sheet is the same as GunBarl's, the
version already made for GunBarl) under the Japanese picture headers. Writes build/files/G3DATA/... Runs after gunart.py and
before brand.py, which reads MEMCARD, PARTY and TEAM from here. --sheet writes build/pb3art.pkl"""
import collections,difflib,glob,os,struct,sys,pickle
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R);sys.path.insert(0,'tools')
from gunlz import table,leaves,unlz,tim,pack
from gunpairs import hdr,load
from gunart import idx,setidx,pal,parts,fit,ink,place
SEL={'ARCADE':0x1a4000,'DURAB':0x2be800,'EVAL':0x228000,'HISCORE':0x5ad000,'MEMCARD':0x139000,'OPTION':0x100800,'PARTY':0x401000,'SELEVAL1':0x24a800,'SELEVAL2':0x277000,'SELMODE':0x172000,'TEAM':0x4cd000,'TNMT':0x448800,'TRAIN':0x544000,'VS':0x37c800}
# pictures left alone: PS2 hardware drawings, art without words, English already right, and what brand.py replaces
rng=lambda p,a,b:{p+(i,) for i in range(a,b)}
KEEP={'ARCADE':rng((3,0),0,4)|{(3,0,18)},'DURAB':{(0,0,18)}|rng((0,1),0,12)|rng((0,1),24,29),'EVAL':rng((0,),0,12),'HISCORE':rng((0,0),0,20),
 'MEMCARD':rng((0,0),0,6)|{(0,1,0),(0,1,1),(0,1,39),(0,1,40)},'OPTION':{(0,0,i) for i in(15,17,24,25,41,52,53,121)},'PARTY':{(0,169),(0,170)},
 'TEAM':rng((0,0),0,12)|rng((0,0),27,32)|{(0,0,105),(0,0,106),(0,1,7),(0,0,24),(0,0,25),(0,0,52)},'TNMT':rng((0,0),0,12)|rng((0,0),27,32)|{(0,0,24),(0,0,25),(0,0,52),(0,0,105),(0,0,106),(0,1,5),(0,1,7)},'SELMODE':{(0,0,138)},'TRAIN':{(1,56),(1,57)}}
COMMON=[(0,0,i) for i in(0,1,2,6,9,25,45,46)]+[(0,1,i) for i in(42,43,47,48,49,*range(51,60),60,63,66,67)]+[(0,2,i) for i in(0,1,6,7,8,9,11,12,13,14,15)]
STAGE={18:[(2,0,i) for i in range(36,46)]+[(2,0,64),(2,0,77)],27:[(2,0,i) for i in range(16,27)],31:[(2,0,101)],42:[(2,0,i) for i in range(126,133)],
 47:[(2,0,i) for i in range(58,70)],50:[(2,0,i) for i in range(57,67)]+[(2,0,76)],68:[(2,0,i) for i in range(85,95)]+[(2,0,98),(2,0,105)],69:[(2,0,63),(2,0,64)]}
VSMAP={39:34,41:36,72:67,78:73,81:76,85:84,86:85,87:86,88:87,89:88,**{i:i-1 for i in(91,93,95,97,99,101,103,105,107,109,111,113,115,117,119,121,123,125,126,127,128,129,130,131,132,133,140,141,142,143)},7:2,8:3,9:4,10:5,11:6,12:7,13:8}
M73={(2,3,5):(2,3,0),(2,3,6):(2,3,1),(2,3,7):(2,3,2)}
C='Memory Card (PS2)';S='MEMORY CARD slot 1'
REM=['Do not remove the',C,'or the controller.']
CARD={12:['Checking the',C+'.','Please wait.'],13:[f'No {C}','found in',S+'.'],14:['Cannot access the',C+' in',S+'.'],15:[f'The {C}',f'in {S}','is unformatted.','Do you wish to format it?'],
 16:['Formatting.']+REM,17:['Format completed.'],18:['Format failed.'],19:['New data will be saved to the',C+' in',S+'.','Is that OK?'],20:['The data on the '+'Memory Card','(PS2) in '+S,'will be overwritten.','Is that OK?'],
 21:['Saving.']+REM,22:['Save completed.'],23:['Save failed.'],24:[f'The {C}',f'in {S}','does not have enough space','to save this game.','A new save needs at least','180 KB of free space.'],25:['Cancel saving?'],26:['Save Progress?'],27:['Continue TOURNAMENT?'],28:['Continue TEAM BATTLE?'],
 29:['Data will be loaded.','Is that OK?'],30:['Loading.']+REM,31:['Load completed.'],32:['Load failed.'],33:['There is no data','for this game.'],34:['Cancel loading?'],
 42:[f'No {C} found',f'in {S}.','At least 180 KB of free space','is needed to save this game.','Start the game anyway?'],43:['Cannot access the',C+' in',S+'.','Start the game anyway?'],
 44:[f'The {C}',f'in {S}','does not have enough space.','At least 180 KB of free space','is needed to save this game.','Start the game anyway?'],45:['Auto load failed.'],46:['This save data is corrupted.','Please delete it in the','"PlayStation 2" console\'s','Browser.']}
# lines with a number drawn in by the program: the gap has to stay where the Japanese one is ({..} = coloured like the player's name)
GAPS={'PARTY':{186:['Your total score goes up',' 0% as a handicap.'],204:['Your total score goes down',' 0% as a handicap.'],188:['  {Player}, please choose','a character.'],190:['Life Handicap:','You have   lives.'],192:['Register    {Player}','with these settings.'],
  200:[' {P}:Use {P}\'s controller.'],201:[' {P} controller will be used.']},
 'TEAM':{(0,0,110):[' {P}:Set {P}\'s Guncon 2.'],(0,0,111):['  {Player}: Guncon 2 setup.'],(0,0,115):["  {Player}, it's your turn!",'Shoot START when you are ready!']}}
GAPS['PARTY']={(0,k):v for k,v in GAPS['PARTY'].items()}
KNOWN={('DURAB',(0,0,51)):['You can view','the High Score Ranking.'],('DURAB',(0,0,52)):['Return to Mode Select.'],('DURAB',(0,0,53)):['Start out from here!',"Let's see",'if you can reach the top!'],('DURAB',(0,0,54)):['Try this difficulty','to boost your confidence!','Good Luck!'],
 ('DURAB',(0,0,55)):["It's real tough!",'Reach the top','and brag to your friends!'],('DURAB',(0,0,56)):['The ultimate challenge!','Are you ready?'],('DURAB',(0,1,158)):['Enough Practice?','Move on to Beginner Level!'],('DURAB',(0,1,159)):['Not bad! Try Advanced Level!'],('DURAB',(0,1,160)):['Master of Advanced Level!','Move on to Insane Level!'],('DURAB',(0,1,161)):['Cool! Excellent work!'],
 ('SELMODE',(0,0,113)):['Choose from 4 difficulty','levels and test your skills!'],('SELMODE',(0,0,117)):["It's party time!",'Play with more than 2 Players!'],('SELMODE',(0,0,115)):["Play until you're out of lives!",'For 1 Player only.'],('MEMCARD',(0,1,12)):['Checking MEMORY CARD.','Do not remove MEMORY CARD!'],('MEMCARD',(0,1,13)):['No MEMORY CARD inserted.','Please insert MEMORY CARD','into MEMORY CARD slot 1.'],
 ('MEMCARD',(0,1,27)):['Continue TOURNAMENT?'],('MEMCARD',(0,1,28)):['Continue TEAM BATTLE?'],('TEAM',(0,1,17)):['Shout out "POINT BLANK 3"!'],('TEAM',(0,1,20)):['Sing your favorite song','out loud!'],('SELMODE',(0,0,118)):['Set various Options.','You can save and load too!'],('PARTY',(0,185)):['Score Handicap:','No Score Handicap.']}
HAND={',':['........','........','........','........','.22.....','.22.....','.2......'],'(':['...22...','..22....','..22....','..22....','..22....','..22....','...22...'],'%':['.22..22.','.22.22..','...22...','..22....','.22.22..','22..22..','........'],
 '8':['.2222...','22..22..','22..22..','.2222...','22..22..','22..22..','.2222...'],'0':['.2222...','22..22..','22..22..','22..22..','22..22..','22..22..','.2222...'],"'":['..22....','..22....','..2.....','........','........','........','........']}
HAND[')']=[r[::-1] for r in HAND['(']]
def usleaves(f):
    if f in SEL:
        with open('work/pb3/PRGBIN.BIN','rb') as h:h.seek(SEL[f]);d=h.read(900000)
    else:return None
    o={}
    for p,s,e in leaves(d):
        r=unlz(d,s);o[p]=(bool(r),s,e,r[0] if r else d[s:e])
    return o
def align(l,u):
    """{Japanese path: US path}; groups of another length are matched by picture header"""
    G=lambda t:{g:[p for p in t if p[:-1]==g] for g in dict.fromkeys(p[:-1] for p in t)}
    A,B=G(l),G(u);m={}
    for g,P in A.items():
        Q=B.get(g,[])
        if len(P)==len(Q):m.update(zip(P,Q));continue
        a,b=[[hdr(t[p][3]) or len(t[p][3]) for p in X] for t,X in((l,P),(u,Q))]
        for t,i0,i1,j0,j1 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
            if t in('equal','replace') and i1-i0==j1-j0:m.update(zip(P[i0:i1],Q[j0:j1]))
    return m
def glyphs(us,al):
    """8x8 letters cut out of the US message pictures, checked against each other"""
    G=collections.defaultdict(collections.Counter)
    for (f,p),L in KNOWN.items():
        a=idx(us[f][al[f][p]][3]);w=np.bincount(a[a!=a[-1,-1]]).argmax()
        for n,s in enumerate(L):
            for k,c in enumerate(s):
                g=(a[8*n:8*n+8,8*k:8*k+8]==w)
                if g.shape==(8,8) and (g.any() or c==' '):G[c][g.tobytes()]+=1
    o={}
    for c,v in G.items():
        b,n=v.most_common(1)[0]
        if len(v)>1 and n<=sum(v.values())/2:[print('  letter',repr(c),k,[''.join('.#'[z] for z in r) for r in np.frombuffer(q,bool).reshape(8,8)]) for q,k in v.items()]
        o[c]=np.frombuffer(b,bool).reshape(8,8)
    for c,g in HAND.items():
        if c not in o:o[c]=np.array([[x!='.' for x in r] for r in g]+[[False]*8])
    return o
def write(b,L,G,col=2,dy=4):
    """message lines in the US letters on a Japanese message picture, keeping its colours"""
    h=parts(b)[5];i=np.zeros_like(idx(b));rows=h//16;assert len(L)<=rows,(L,rows)
    for n,s in enumerate(L):
        x=0;c=1 if 0 else 2
        for ch in s:
            if ch in'{}':c=col if ch=='{' else 2;continue
            assert ch in G and x+8<=i.shape[1],(ch,s);y=16*n+dy;i[y:y+8,x:x+8][G[ch]]=c;x+=8
    return setidx(b,i)
def swap(b,u):
    p,q=parts(b),parts(u);o=bytearray(b);n=2*min(p[2],q[2]);o[p[1]:p[1]+n]=u[q[1]:q[1]+n];z=2*p[4]*p[5];o[p[3]:p[3]+z]=u[q[3]:q[3]+z];return bytes(o)
def canvas(b,u):
    """US picture of another size: ink squeezed into the Japanese frame, US colours"""
    p,q=parts(b),parts(u);assert p[0]==q[0]==0;i=idx(u);H,W=idx(b).shape;bg=i[0,0]
    if i.shape[0]<=H and i.shape[1]<=W:o=np.full((H,W),bg,np.uint8);o[:i.shape[0],:i.shape[1]]=i
    else:
        t=tim(u);t=t[:H];x=np.nonzero(t.any((0,2)))[0];t=t[:,x[0]:x[-1]+1];w=min(W-2,t.shape[1]);t=np.asarray(Image.fromarray(t).resize((w,t.shape[0]),Image.LANCZOS));P=tim(u);o=np.full((H,W),bg,np.uint8)
        v=pal(u)[:16].astype(int);P=np.stack([(v>>s&31)<<3 for s in(0,5,10)],1);d=((t[:,:,None].astype(int)-P)**2).sum(3).argmin(2);d[(t<40).all(2)]=bg;X=(W-w)//2;Y=(H-t.shape[0])//2;o[Y:Y+t.shape[0],X:X+w]=d
    s=setidx(b,o);n=2*min(p[2],q[2]);s=bytearray(s);s[p[1]:p[1]+n]=u[q[1]:q[1]+n];return bytes(s)
def joined(b1,b2,u1,u2):
    """one line in two pictures: the US line squeezed to the Japanese total width and cut at the same place"""
    t=np.hstack([tim(u1),tim(u2)]);H,W1=idx(b1).shape;W=W1+idx(b2).shape[1]
    if t.shape[1]<W:
        i=np.hstack([idx(u1),idx(u2)]);o=np.full((H,W),i[0,-1],np.uint8);o[:i.shape[0],:i.shape[1]]=i
        if (pal(u1)[:16]!=pal(u2)[:16]).any():return None
    elif t.shape[1]==W:return swap(b1,u1),swap(b2,u2)
    else:
        bg=t[0,0];ik=np.nonzero((np.abs(t.astype(int)-bg)>40).any((0,2)))[0];t=t[:,max(0,ik[0]-2):ik[-1]+3];w=min(W,t.shape[1]);t=np.asarray(Image.fromarray(t).resize((w,t.shape[0]),Image.LANCZOS))
        c=np.empty((H,W,3),np.uint8);c[:]=bg;c[:t.shape[0],(W-w)//2:(W-w)//2+w]=t[:H];v=pal(u1)[:16].astype(int);P=np.stack([(v>>s&31)<<3 for s in(0,5,10)],1);o=((c[:,:,None].astype(int)-P)**2).sum(3).argmin(2)
    r=[]
    for b,i in((b1,o[:,:W1]),(b2,o[:,W1:])):
        s=bytearray(setidx(b,i));p,q=parts(b),parts(u1);s[p[1]:p[1]+32]=u1[q[1]:q[1]+32];r.append(bytes(s))
    return r
def onpal(b,u,rgb):
    s=bytearray(b);p,q=parts(b),parts(u);n=2*min(p[2],q[2]);s[p[1]:p[1]+n]=u[q[1]:q[1]+n];s=bytes(s);return setidx(s,refit(s,rgb))
def thin(b,n=4):
    v=pal(b)[:16].astype(int);g=(v>>5&31)*1.;i=idx(b);used=np.unique(i);lo,hi=g[used].min(),g[used].max();lv=np.linspace(lo,hi,n)
    t=[used[np.abs(g[used]-x).argmin()] for x in lv];m=np.arange(256)
    for c in used:m[c]=t[int(np.abs(g[t]-g[c]).argmin())]
    return setidx(b,m[i].astype(np.uint8))
def paint(b,rgb):return setidx(b,fit(b,rgb))
def reuse():
    """{pixels of a Japanese GunBullet/GunBarl picture: its finished English version}"""
    B={}
    for j in sorted(glob.glob('work/jp/G[12]DATA/**/*.BIN',recursive=True)):
        n=j.replace('work/jp','build/files')
        if not os.path.exists(n):continue
        try:A,C_=load(j),load(n)
        except Exception:continue
        for k in A:
            t=tim(A[k][3])
            if t is not None and A[k][3]!=C_[k][3]:B[t.shape,t.tobytes()]=C_[k][3]
    return B
def packed(b):
    c=pack(b);assert unlz(c,0)[0]==b;return c+b'\0'*(-len(c)%4)
def rebuild(rel,new,C_):
    """archive with the new pictures, C_ = {bytes: packed}; everything unchanged keeps its original bytes"""
    d=open('work/jp/'+rel,'rb').read();al=load('work/jp/'+rel)
    def build(s,e,path):
        t=table(d,s,e)
        if t is None:
            z=al[path][0]
            if not z:
                b=new.get(path,al[path][3]);assert len(b)==e-s;return b
            b=new.get(path)
            if b is not None:return C_[b]
            c=C_.get(al[path][3]);return c if c and len(c)<e-s else d[s:e]
        o=[];off=[];pos=t[0]
        for i,a in enumerate(t):
            f=s+(t[i+1] if i+1<len(t) else e-s);off.append(pos);c=build(s+a,f,path+(i,)) if f>s+a else b'';o.append(c);pos+=len(c)
        return struct.pack('<I',len(t))+struct.pack('<%dI'%len(t),*off)+d[s+4+4*len(t):s+t[0]]+b''.join(o)
    r=build(0,len(d),());chk={p:(unlz(r,s) or (r[s:e],))[0] for p,s,e in leaves(r)};assert chk.keys()==al.keys()
    for k in al:assert chk[k].rstrip(b'\0')==new.get(k,al[k][3]).rstrip(b'\0'),(rel,k)
    if len(r)<=len(d):
        p='build/files/'+rel;os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(r.ljust(len(d),b'\0'))
    return rel,len(new),len(d),len(r)
def shared(rel,al,new):
    """pictures that shared a palette on the disc must still share one: refit the ones that would split"""
    G=collections.defaultdict(list);n=0
    for k,v in al.items():
        h=hdr(v[3])
        if h and h[1]:G[h[1][:2],pal(v[3])[:16].tobytes()].append(k)
    for g,K in G.items():
        q=collections.Counter(pal(new.get(k,al[k][3]))[:16].tobytes() for k in K)
        if len(q)>1:
            keep=[k for k in K if k not in new]
            base=pal(al[keep[0]][3]) if keep else None
            for k in K:
                if k in new:
                    b=al[k][3];t=tim(new[k])
                    if base is None or parts(b)[0]==0:f=setidx(b,refit(b,t));e=int(np.abs(tim(f).astype(int)-t).max());new[k]=f;n+=1;LOG.append((rel,k,e))
    return n
LOG=[];BN=[]
def refit(b,rgb):
    v=pal(b)[:16].astype(int);P=np.stack([(v>>s&31)<<3 for s in(0,5,10)],1);D=((rgb[:,:,None].astype(int)-P)**2).sum(3);i=D.argmin(2);z=np.nonzero(v==0)[0]
    if len(z):i[(rgb==0).all(2)]=z[0]
    return i
def main():
    import gunart
    B=reuse();us={f:usleaves(f) for f in SEL};jp={f:load(f'work/jp/G3DATA/SELECT/{f}.BIN') for f in SEL};al={f:align(jp[f],us[f]) for f in SEL};GAPS['TNMT']={k:v for p,v in GAPS['TEAM'].items() for k,x in jp['TNMT'].items() if x[3]==jp['TEAM'][p][3] or hdr(x[3]) and tim(x[3]).tobytes()==tim(jp['TEAM'][p][3]).tobytes()};assert len(GAPS['TNMT'])==3;G=glyphs(us,al);jobs=[];V=[]
    def pick(b,u):
        if tim(b) is not None and (tim(b).shape,tim(b).tobytes()) in B:return swap(b,B[tim(b).shape,tim(b).tobytes()])
        if u is None or hdr(u) is None:return None
        return swap(b,u) if hdr(b)[2][2:]==hdr(u)[2][2:] and hdr(b)[0]==hdr(u)[0] else canvas(b,u)
    PB2=gunart.US(gunart.PAIRS);un=gunart.units(PB2,'2')
    def sheet48(b):
        """credits / prompts sheet: the GunBarl drawing, Credits on the US sheet"""
        t=tim(us['ARCADE'][al['ARCADE'][3,0,20]][3]).copy();assert t.shape==tim(b).shape;t[:16]=un[:16];hit=un[64:80,0:16].copy();t[64:80,:128]=0;t[48:64,192:]=0   # this disc's unit cells start at multiples of 16
        for x in(0,16,48,64,80,96,112):t[64:80,x:x+16]=hit
        t[64:80,32:48]=un[64:80,32:48];t[48:64,224:240]=t[48:64,240:256]=hit
        return paint(b,t)
    S48=tim(jp['ARCADE'][3,0,20][3])
    for f in SEL:
        new={};l=jp[f];u=us[f];m=al[f];rel=f'G3DATA/SELECT/{f}.BIN';done=set()
        for p,x in l.items():
            b=x[3]
            if not hdr(b) or p in KEEP.get(f,()) or p in done:continue
            q=(0,0,VSMAP[p[2]]) if f=='VS' and p[:2]==(0,0) and p[2] in VSMAP else m.get(p);v=u[q][3] if q in u else None
            if f=='VS' and p[:2]==(0,0) and p[2] not in VSMAP:
                if p[2] in range(92,125) and p[2]%2==0:new[p]=setidx(b,np.full_like(idx(b),idx(b)[0,-1]))
                continue
            if f=='MEMCARD' and p[:2]==(0,1) and p[2] in CARD:new[p]=write(b,CARD[p[2]],G);continue
            if p in GAPS.get(f,()):continue
            if (f,p)==('PARTY',(0,85)):                             # US "OK" button, smaller, on this button's green
                v=us['DURAB'][al['DURAB'][0,0,41]][3];t=np.asarray(Image.fromarray(tim(v)).resize((44,24),Image.LANCZOS));o=bytearray(onpal(b,v,t));i=idx(v)[0,0];q=parts(b)[1];o[q+2*i:q+2*i+2]=pal(b)[idx(b)[0,0]].tobytes();new[p]=bytes(o);continue
            if v==b or len(p)==3 and p[-2]==0 and p[0]>0 and p[-1] in(0,1,2,3,18) and f!='ARCADE':continue     # shot marks and the plain ASCII font
            n=p[:-1]+(p[-1]+1,)
            if (f=='EVAL' and 58<=p[-1]<97 or f=='SELEVAL2' and p[-1]%3==1) and n in l and n in m:
                r=joined(b,l[n][3],v,u[m[n]][3])
                if r:new[p],new[n]=r;done.add(n);continue
            r=pick(b,v)
            if r and tim(b).shape==S48.shape and (tim(b)==S48).all():r=sheet48(b)
            if r and r!=b:new[p]=r
            elif not r:print('  left',f,p,hdr(b))
        for p,L in GAPS.get(f,{}).items():
            b=l[p][3];a=idx(b);c=[int(v) for v in np.unique(a) if v>2 and v!=15];new[p]=write(b,L,G,c[0] if c else 2,0)
        g=lambda i:tim(us[f][m[i]][3])
        if f=='ARCADE':                                             # the number is drawn between the two words
            t=np.zeros_like(tim(l[2,6][3]));place(t,g((2,6))[:,91:],66,0,120,t.shape[0],'l');new[2,6]=onpal(l[2,6][3],us[f][m[2,6]][3],t)
        for k in({'TEAM':[(0,0,54)],'TNMT':[(0,0,225)]}.get(f,())):
            t=np.zeros_like(tim(l[k][3]));w=g(k);place(t,np.hstack([w[:,:27],w[:,84:104]]),2,0,37,t.shape[0],'l');new[k]=onpal(l[k][3],us[f][m[k]][3],t)
        for k in({'PARTY':[(0,175)],'TEAM':[(0,0,119)],'TNMT':[(0,0,248)]}.get(f,())):
            w=idx(us[f][m[k]][3]);t=np.zeros_like(w);t[:,:128]=w[:,:128]                     # sign and digit are separate 16-pixel cells here
            for c in range(4):t[:,136+32*c:152+32*c]=w[:,128+32*c:144+32*c]
            new[k]=setidx(new[k],t)
        if f[:7]=='SELEVAL':                                        # comment lines: fewer in-between shades, so that the file fits
            for k in new:
                if idx(new[k]).shape==(28,256):new[k]=thin(new[k])
        s=shared(rel,l,new);jobs.append((rel,new));V+=[(f'{f} {p}',l[p][3],new[p]) for p in new];print(f,'pictures',len(new),'refitted to a shared palette',s)
    # stages: the captions every stage carries, plus a few of their own
    sd=open('work/pb3/STAGE.BIN','rb').read();starts=[o for o in range(0,len(sd),2048) if table(sd,o,len(sd))];cut=dict(zip(starts,starts[1:]+[len(sd)]));fs=sorted(glob.glob('work/jp/G3DATA/STAGE/*/*.BIN'));assert len(fs)==len(starts)==84
    for j,o in zip(fs,starts):
        rel=j.replace('\\','/').split('work/jp/')[1];n=int(rel[-6:-4]);l=load(j);d=sd[o:cut[o]];u={p:(0,s,e,(unlz(d,s) or (d[s:e],))[0]) for p,s,e in leaves(d)};m=align(l,u);new={}
        for p in COMMON+STAGE.get(n,[])+(list(M73) if n==73 else []):
            b=l[p][3];q=M73.get(p,m.get(p)) if n==73 else m.get(p);r=pick(b,u[q][3] if q in u else None)
            if n==68 and p==(2,0,105):r=pick(b,u[m[2,0,98]][3])
            if p==(0,1,48):r=sheet48(b)
            if p==(0,1,60) and r is None:r=None
            if r and r!=b:new[p]=r
            elif r is None:print('  left',rel,p)
        J1=[p for p in l if p[0]==1 and len(p)==2 and len(l[p][3])==0x800];assert J1==[p for p in u if p[0]==1 and len(p)==2 and len(u[p][3])==0x800],rel
        for p in J1:new[p]=u[p][3];BN.append(p)                                                      # instruction lines, same order on the US disc
        s=shared(rel,l,new);jobs.append((rel,new))
        if n in STAGE or n in(1,73):V+=[(f'{n} {p}',l[p][3],new[p]) for p in new if hdr(l[p][3]) and (n==1 or p not in COMMON)]
        if n==1:print('stage captions',len(new),'refitted',s)
    print('instruction lines',len(BN));print('largest colour error after refitting',sorted(LOG,key=lambda x:-x[2])[:6])
    if '--sheet' in sys.argv:pickle.dump(V,open('build/pb3art.pkl','wb'))
    # every distinct picture is packed once; packed forms are kept between runs (the key is the picture itself)
    import time;T=time.time();CF='work/pb3pack.pkl';C_=pickle.load(open(CF,'rb')) if os.path.exists(CF) else {}
    with ProcessPoolExecutor(8) as ex:
        def need(L):
            L=sorted({b for b in L if b not in C_},key=len,reverse=True)
            for b,c in zip(L,ex.map(packed,L,chunksize=2)):C_[b]=c
        need(v for rel,new in jobs for v in new.values());bad=0;todo=jobs
        for go in(0,1):
            res=list(map(lambda j:rebuild(*j,C_),todo));over=[r for r in res if r[3]>r[2]]
            for r in res:
                if r[3]>r[2] or 'SELECT' in r[0]:print(*r[:3],'->',r[3],'over, repacking the rest' if r[3]>r[2] and not go else 'TOO LONG' if r[3]>r[2] else '')
            if go or not over:break
            n={r[0] for r in over};todo=[j for j in jobs if j[0] in n];need(v[3] for rel,_ in todo for v in load('work/jp/'+rel).values() if v[0])
        pickle.dump(C_,open(CF,'wb'))
    print('packing and rebuilding took',round(time.time()-T),'s')
    if any(r[3]>r[2] for r in res):sys.exit('some files too long')
if __name__=='__main__':main()
