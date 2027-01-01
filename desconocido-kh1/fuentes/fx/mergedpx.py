"""One scene DPX out of two: effects of BASE plus effect N of EXTRA, as number M. usage: mergedpx.py BASE EXTRA N M OUT"""
import struct,sys
def rd(f):
    d=open(f,'rb').read(); n=struct.unpack_from('<I',d,12)[0]; E=[list(struct.unpack_from('<8I',d,16+32*i)) for i in range(n)]; o=16+32*n; k=struct.unpack_from('<I',d,o)[0]; P=struct.unpack_from(f'<{k}I',d,o+4); Z=P[1:]+(len(d),)
    return E,{p:d[p:z] for p,z in zip(P,Z)}
b,x,n,m,out=sys.argv[1:6]; E,B=rd(b); E2,B2=rd(x); e=[q for q in E2 if q[2]==int(n)]; assert len(e)==1 and not any(q[2]==int(m) for q in E); e=e[0][:]
blk=list(B.values())+[B2[e[0]]]; ix={p:i for i,p in enumerate(B)}; rows=[[ix[q[0]]]+q[1:] for q in E]+[[len(B),e[1],int(m)]+e[3:]]
h=16+32*len(rows)+4+4*len(blk); h+=-h%16; off=[]; t=h
for c in blk: t+=-t%16; off.append(t); t+=len(c)
o=struct.pack('<4I',0x82,0,0,len(rows))+b''.join(struct.pack('<8I',off[r[0]],*r[1:]) for r in rows)+struct.pack(f'<{len(blk)+1}I',len(blk),*off)
for c,a in zip(blk,off): o=o.ljust(a,b'\0')+c
open(out,'wb').write(o)
