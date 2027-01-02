import struct,sys
from collections import defaultdict
u=lambda b,o,f:struct.unpack_from('<'+f,b,o)
def rows(f):
    d=open(f,'rb').read(); o,s=[u(d,16+16*i,'HH4sII')[3:] for i in range(u(d,4,'I')[0]) if u(d,16+16*i,'H')[0]==18][0]; p=d[o:o+s]
    x=p[u(p,12,'I')[0]:]; R=[]
    for i in range(u(x,12,'I')[0]):
        e=u(x,16+32*i,'8I'); b=x[e[0]:]; n=u(b,4,'I')[0]; P=u(b,8,f'{n}I')[e[1]]; B=P+0x110; el=u(b,B+12,'I')[0]
        R.append((i,b[P:P+0x120],[(b[B+h:B+h+0x28],tuple(u(b,B+h+0x28+16*j,'IHHII') for j in range(u(b,B+h+0x26,'h')[0])),b,B) for h in u(b,B+el+4,f'{u(b,B+el,"I")[0]}I')]))
    return R
if __name__=='__main__':
    G=defaultdict(list)
    for t,f in(('K2','/tmp/w/kh2/hb550.a.us'),('K1','fx/all.a.us')):
        for i,h,E in rows(f):
            print(t,'fx',i,'pdata tail',[hex(v) for v in u(h,0xe0,'16I')])
            for j,(eh,pr,b,B) in enumerate(E): G[tuple(q[0] for q in pr)].append((t,i,j,u(eh,0,'4I2I'),u(eh,24,'8h'),[(q[0],hex(q[4])) for q in pr]))
    for k,v in G.items():
        if len({x[0] for x in v})>1:
            print(k)
            for x in v[:14]: print('   ',x[:5],x[5])
