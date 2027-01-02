import struct,sys
from collections import Counter
AR={0x60:0,0x08:1,0x0a:1,0x0d:1,0x12:1,0x13:1,0x1a:1,0x20:1,0x22:1,0x24:1,0x26:1,0x28:1,0x31:1,0x34:1,0x35:1,0x3c:1,0x3e:1,0x58:1,0x5d:1,0x0c:2,0x11:2,0x19:2,0x47:2,0x40:3,0x48:3,0x50:3,0x00:0,0x02:0,0x03:0,0x10:0,0x18:0,0x5c:0}
def parse(f):
    d=open(f,'rb').read(); n=d[8]; vol=d[12]; pp=struct.unpack_from('<H',d,14)[0]; p=0x20; T=[]
    for _ in range(n):
        s=struct.unpack_from('<I',d,p)[0]; b=d[p+4:p+4+s]; p+=4+s; i=0;t=0;ev=[]
        while i<len(b):
            v=0
            while 1:
                c=b[i]; i+=1; v=v<<7|c&0x7f
                if c<0x80: break
            t+=v; c=b[i]; i+=1
            assert c in AR,(hex(c),i,b[i-8:i+8].hex(),len(T))
            ev.append((t,c,*b[i:i+AR[c]])); i+=AR[c]
            if c==0: break
        T.append((ev,len(b)-i))
    return T,pp,vol
if __name__=='__main__':
    for f in sys.argv[1:]:
        T,pp,vol=parse(f); print(f,pp,vol)
        for k,(e,r) in enumerate(T):
            C=Counter(hex(x[1]) for x in e); print(k,'rest',r,'end',e[-1][0],'loop',[(x[0],x[1]) for x in e if x[1] in(2,3)],'prog',[x[2] for x in e if x[1]==0x20][:6],dict(C))
            o=[tuple(x) for x in e if x[1] not in(0x10,0x11,0x12,0x13,0x18,0x1a,0x24,0x22,0x26,2,3,0,0x20,0x3c)]; print('    ',o[:14])
