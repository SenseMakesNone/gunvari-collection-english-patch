"""Locate text runs in program files, in ASCII, SJIS and the font-tile index codes."""
import re,sys,glob,os
sys.stdout.reconfigure(encoding='utf-8')
mode=sys.argv[1]
if mode=='us':
    fs=['work/pb1/SLUS_004.81']+sorted(glob.glob('work/pb1/PRG/*.PRG'))+sorted(glob.glob('work/pb1/QUEST/*.PRG'))+sorted(glob.glob('work/pb1/STG[01]/*.PRG'))+['work/pb2/SLUS_007.96']+sorted(glob.glob('work/pb2/PRG*/*.PRG'))[:40]+['work/pb3/SLUS_013.54','work/pb3/PRGBIN.BIN']
    for f in fs:
        d=open(f,'rb').read()
        a=[m.group().decode() for m in re.finditer(rb"[\x20-\x7e]{8,}",d)]
        a=[s for s in a if re.search(r'\b(shoot|the|you|target|bullet|time|your|select|don.t)\b',s,re.I)]
        w=[m.group().decode('cp932','replace') for m in re.finditer(rb'(?:\x82[\x4f-\x9a]|\x81[\x40-\x7e\x80-\xac]){6,}',d)]
        w=[s for s in w if re.search('[ａ-ｚＡ-Ｚ]{3}',s)]
        # generic: "shoot"/"target" as fixed-shift codes of 1 or 2 bytes
        sh=[]
        for word in('Shoot','target','bullet','SHOOT'):
            v=[ord(c)-ord(word[1]) if c.islower()==word[1].islower() else None for c in word]
            for st in(1,2):
                pat=b''
                import struct
                L=[ord(c) for c in word[1:]];b0=L[0]
                for i in range(0,len(d)-st*len(L)) if len(d)<600000 else ():
                    x=d[i]
                    if d[i+st]-x==L[1]-b0 and d[i+2*st]-x==L[2]-b0 and d[i+3*st]-x==L[3]-b0 and (st==1 or d[i+1]==d[i+3]==d[i+5]) :
                        sh.append((word,st,hex(i),x-b0));break
        if a or w or sh:print(os.path.basename(f),'ascii',len(a),a[:5],'wide',len(w),w[:5],'shift',sh[:4])
