"""Read/write memory of the private PCSX2 copy over PINE."""
import socket,struct
class Pine:
    def __init__(s):s.s=socket.create_connection(('127.0.0.1',28011),5)
    def _x(s,b):
        s.s.sendall(struct.pack('<I',len(b)+4)+b);h=s._r(4);n,=struct.unpack('<I',h);d=s._r(n-4)
        if d[0]:raise IOError('PINE error')
        return d[1:]
    def _r(s,n):
        o=b''
        while len(o)<n:
            c=s.s.recv(n-len(o))
            if not c:raise IOError('closed')
            o+=c
        return o
    def read(s,a,n):
        o=[]
        for p in range(a,a+n,8*40000):
            k=min(40000,(a+n-p+7)//8);o.append(s._x(b''.join(struct.pack('<BI',3,p+8*i) for i in range(k))))
        return b''.join(o)[:n]
    def w32(s,a,v):s._x(struct.pack('<BII',6,a,v))
    def f(s,a):return struct.unpack('<f',s.read(a&~7,8)[a&4:][:4])[0]

    def state(s,save,slot):s._x(struct.pack('<BB',9 if save else 10,slot))
