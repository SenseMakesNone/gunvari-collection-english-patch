"""Applies the .xdelta patch without any other program (needs Python 3.8 or later).
   python apply_patch.py "original.iso" "patch.xdelta" "patched.iso"
Your original is only read. The result is checked window by window and by MD5."""
import hashlib,os,sys,zlib
SOURCE='c8477afb80b0780e11b229167b3c3bf2'
def main():
    if len(sys.argv)!=4:sys.exit(__doc__)
    src,pat,out=sys.argv[1:]
    if os.path.exists(out):sys.exit('The output file already exists: '+out)
    print('Checking the original...');h=hashlib.md5()
    with open(src,'rb') as f:
        while b:=f.read(1<<24):h.update(b)
    if h.hexdigest()!=SOURCE:sys.exit('This is not the ISO the patch was made for.\n  expected MD5 '+SOURCE+'\n  found        '+h.hexdigest())
    p=open(pat,'rb').read();assert p[:5]==b'\xd6\xc3\xc4\0\0','not a patch of this kind';i=5;h=hashlib.md5()
    def num():
        nonlocal i
        n=0
        while 1:
            c=p[i];i+=1;n=n<<7|c&127
            if c<128:return n
    print('Patching...')
    with open(src,'rb') as s,open(out,'wb') as o:
        while i<len(p):
            assert p[i]==5;i+=1;sl=num();sp=num();num();n=num();assert p[i]==0;i+=1;dl=num();il=num();al=num();ck=int.from_bytes(p[i:i+4],'big');i+=4
            d=i;a=d+dl+il;ie=a;i=d+dl;end=a+al;s.seek(sp);S=s.read(sl);t=bytearray()
            while i<ie:
                c=p[i];i+=1;l=num()
                if c==1:t+=p[d:d+l];d+=l
                elif c==19:
                    k=i;i=a;q=num();a=i;i=k;assert q+l<=sl;t+=S[q:q+l]
                else:raise ValueError('unknown instruction')
            assert len(t)==n and zlib.adler32(t)==ck,'damaged patch';o.write(t);h.update(t);i=end
    print('Done. MD5 of the patched ISO:',h.hexdigest())
if __name__=='__main__':main()
