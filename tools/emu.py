"""Drive the project's own PCSX2 copy (build/pcsx2) without touching the desktop mouse or keyboard.

emu.py start ISO            start and print pid
emu.py do STEP...           steps: a key name (X Z Return Up Down Left Right Q S), w<seconds>, shot:<name>, Key*<hold seconds>, at:x,y (shell cursor, 512x384 space)
emu.py stop                 close only the PCSX2 process started by this script
"""
import ctypes as C,ctypes.wintypes as W,glob,os,shutil,subprocess,sys,time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));E=os.path.join(ROOT,'build','pcsx2');PID=os.path.join(ROOT,'build','emu.pid')
u=C.windll.user32;u.PostMessageW.argtypes=[W.HWND,W.UINT,C.c_size_t,C.c_ssize_t]
VK=dict(Up=0x26,Down=0x28,Left=0x25,Right=0x27,Return=0x0d,F8=0x77,Backspace=8,**{c:ord(c) for c in 'XZQSKABCNJLIM'})
def windows():
    pid=int(open(PID).read());r=[]
    @C.WINFUNCTYPE(W.BOOL,W.HWND,W.LPARAM)
    def cb(h,_):
        p=W.DWORD();u.GetWindowThreadProcessId(h,C.byref(p))
        if p.value==pid and u.IsWindowVisible(h):
            b=C.create_unicode_buffer(300);u.GetWindowTextW(h,b,300);q=W.RECT();u.GetWindowRect(h,C.byref(q));r.append((h,b.value,q.right-q.left,q.bottom-q.top))
        return True
    u.EnumWindows(cb,0);return r
def targets():
    out=[]
    for h,*_ in windows():
        out.append(h)
        @C.WINFUNCTYPE(W.BOOL,W.HWND,W.LPARAM)
        def cb(c,_):out.append(c);return True
        u.EnumChildWindows(h,cb,0)
    return out
def key(k,hold=.12):
    v=VK[k];sc=u.MapVirtualKeyW(v,0);ext=(1<<24) if k in('Up','Down','Left','Right') else 0
    t=targets()[-1:]
    for h in t:u.PostMessageW(h,0x100,v,1|sc<<16|ext)
    time.sleep(hold)
    for h in t:u.PostMessageW(h,0x101,v,1|sc<<16|ext|3<<30)
def mv(a,b):
    for _ in range(50):
        try:os.replace(a,b);return
        except PermissionError:time.sleep(.1)
    raise PermissionError(a)
def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a=sys.argv[1]
    if a=='start':
        p=subprocess.Popen([os.path.join(E,'pcsx2-qt.exe'),'-batch','-nogui','-fastboot','--',os.path.abspath(sys.argv[2])],cwd=E);open(PID,'w').write(str(p.pid));print('pid',p.pid)
    elif a=='win':print(windows(),targets())
    elif a=='stop':
        pid=open(PID).read();o=subprocess.run(['tasklist','/fi','PID eq '+pid,'/fo','csv','/nh'],capture_output=True,text=True).stdout
        if 'pcsx2' in o.lower():subprocess.run(['taskkill','/f','/pid',pid]);
    elif a=='do':
        for s in sys.argv[2:]:
            if s[0]=='w' and s[1:].replace('.','').isdigit():time.sleep(float(s[1:]))
            elif s.startswith('shot:'):
                S=os.path.join(E,'snaps');old=set(glob.glob(S+'/**/*.png',recursive=True));key('F8');n=None
                for _ in range(40):
                    time.sleep(.1);d=set(glob.glob(S+'/**/*.png',recursive=True))-old
                    if d:n=d.pop();break
                if n:
                    time.sleep(.4);os.makedirs(os.path.join(ROOT,'build','shots'),exist_ok=True);mv(n,os.path.join(ROOT,'build','shots',s[5:]+'.png'));print('shot',s[5:])
                else:print('no shot')
            elif s.startswith('aim:'):  # GunCon 2 pointer, 512x384 space
                x,y=map(float,s[4:].split(','));h=targets()[-1];q=W.RECT();u.GetClientRect(h,C.byref(q));H=q.bottom;Wd=min(q.right,H*4/3);X=int((q.right-Wd)/2+x/512*Wd);Y=int(y/384*H)
                for k in(3,0):u.PostMessageW(h,0x200,0,(Y<<16)|(X+k));time.sleep(.1)
            elif s.startswith('fire:'):  # aim, then hold the left button briefly
                x,y=map(float,s[5:].split(','));h=targets()[-1];q=W.RECT();u.GetClientRect(h,C.byref(q));H=q.bottom;Wd=min(q.right,H*4/3);l=(int(y/384*H)<<16)|int((q.right-Wd)/2+x/512*Wd)
                u.PostMessageW(h,0x200,0,l+2);time.sleep(.1);u.PostMessageW(h,0x200,0,l);time.sleep(.1);u.PostMessageW(h,0x201,1,l);time.sleep(.2);u.PostMessageW(h,0x202,0,l);time.sleep(.2)
            elif s.startswith(('save:','load:')):  # emulator save state, slot 1-9
                sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
                from pine import Pine
                Pine().state(s[0]=='s',int(s[5:]));time.sleep(1.5)
            elif s.startswith('cur:'):  # GunBarl's pad cursor, 512x384 picture space
                sys.path.insert(0,os.path.join(ROOT,'tools'));from pine import Pine
                x,y=map(float,s[4:].split(','));P=Pine();P.w32(0x9c244c,int((y+13)/1.766)<<16|int(x*320/512));P.s.close();time.sleep(.25)
            elif s.startswith('at:'):
                sys.path.insert(0,os.path.join(ROOT,'tools'));import struct;from pine import Pine
                x,y=map(float,s[3:].split(','));P=Pine();fx=struct.unpack('<I',struct.pack('<f',(x-256)/256*4.15))[0];fy=struct.unpack('<I',struct.pack('<f',(y-192)/192*3))[0]
                for _ in range(2):
                    for a in(0x427a70,0x427a7c):P.w32(a,fx);P.w32(a+4,fy)
                P.s.close();time.sleep(.25)
            elif '*' in s:k,t=s.split('*');key(k,float(t));time.sleep(.2)
            else:key(s);time.sleep(.3)
if __name__=='__main__':main()
