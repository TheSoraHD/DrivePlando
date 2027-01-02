import sys,struct,itertools
sys.path.insert(0,'/home/user/kh1boss/se')
from se import S
AR={0x60:0,0x20:1,0x22:1,0x2a:0,0x12:1,0x04:0,0x05:1,0x06:0,0x7f:0,0x5b:1,0x00:0,0x23:2,0x2c:2,0x39:2,0x21:2,0x40:3,0x48:3,0x31:1,0x26:1,0x78:2,0x61:0,0x50:3,0x4d:2,0x4c:1,0x34:1,0x35:1,0x37:1,0x02:0,0x14:1,0x18:0,0x5a:1,0x53:2,0x79:1,0x33:1,0x2b:0,0x41:0,0x43:2,0x64:0,0x3c:0,0x49:0,0x62:2,0x30:0,0x27:2,0x58:1,0x59:1,0x28:1,0x51:0,0x44:1}
def tracks(x):
    n=x[0]; sz=struct.unpack_from(f'<{n}H',x,5); p=5+2*n; o=[]
    for s in sz:
        s&=0x7fff; o.append(x[p:p+s]); p+=s
    return x[1:5],o,x[p:]
class Unk(Exception): pass
def parse(b):
    i=t=0; ev=[]
    while i<len(b):
        v=0
        while 1:
            c=b[i]; i+=1; v=v<<7|c&0x7f
            if c<0x80: break
        t+=v
        if i>=len(b): raise Unk('trail',b.hex(' '))
        c=b[i]; i+=1
        if c not in AR: raise Unk(hex(c),b[max(0,i-9):i-1].hex(' ')+' | '+b[i-1:i+9].hex(' '),[hex(q[1]) for q in ev[-3:]])
        if c in(0x2c,0x27,0x23):
            w=0
            while 1:
                z=b[i]; i+=1; w=w<<7|z&0x7f
                if z<0x80: break
            n_=1; ev.append((v,c,w,*b[i:i+n_])); i+=n_
        else: ev.append((v,c,*b[i:i+AR[c]])); i+=AR[c]
        if c in(0,6) and (c==0 or i==len(b)):
            if any(b[i:]): raise Unk('early end',i,len(b),b.hex(' '))
            return ev
    raise Unk('no end',b.hex(' '))
if __name__=='__main__':
    for i,x in S:
        h,T,r=tracks(x)
        for k,b in enumerate(T):
            try: parse(b)
            except (Unk,IndexError) as e: print(i,k,e.args)
