import struct,sys
sys.path.insert(0,'/tmp/w')
from dpx import Dpx,u
from lsbar import bar
def load(f):
    d=open(f,'rb').read()
    if f.endswith('mdls'): return d[0x92980:0x92980+1562240]
    if d[:3]==b'BAR':
        e=[e for e in bar(d) if e[0]==18][0]; d=d[e[3]:e[3]+e[4]]; return d[u(d,12)[0]:]
    return d
def progs(d):
    r=[]
    x=Dpx(d)
    for di,p in enumerate(x.dpd):
        n=u(d,p+4)[0]
        for k,o in enumerate(u(d,p+8,f'{n}I')):
            b=p+o+0x110; ul,el=u(d,b+8,'2I'); ne=u(d,b+el)[0]
            for q in u(d,b+el+4,f'{ne}I'):
                h=b+q; pc=u(d,h+0x26,'h')[0]
                for j in range(pc): 
                    pid,ps,ec,pp,uv=u(d,h+0x28+16*j,'IHHII'); r.append((di,k,pid,ps,ec,u(d,b+pp,f'{ps//4}I'),h))
    return r
if __name__=='__main__':
    P={}
    for f in sys.argv[1:]:
        for di,k,pid,ps,ec,pr,h in progs(load(f)): P.setdefault(pid,{}).setdefault(f[-14:],set()).add(ps)
    for i in sorted(P): print(i,P[i])
