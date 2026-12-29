import struct,sys,os,glob
u=lambda b,o,f:struct.unpack_from('<'+f,b,o)
def paxof(d):
    if d[:4]==b'PAX_': return [d]
    if d[:3]!=b'BAR': return []
    return [d[o:o+s] for t,_,n,o,s in (u(d,16+16*i,'HH4sII') for i in range(u(d,4,'I')[0])) if t==18 and s>16]
def dpds(p):
    x=p[u(p,12,'I')[0]:]; n=u(x,12,'I')[0]; q=16+32*n; return x,[x[a:] for a in u(x,q+4,f'{u(x,q,"I")[0]}I')],[u(x,16+32*i,'8I') for i in range(n)]
def lists(b):
    r=4;L=[]
    for k in range(5): z=u(b,r,'I')[0]; L.append(u(b,r+4,f'{z}I')); r+=4+4*z
    return L
def canv(p):
    out=[]
    for b in dpds(p)[1]:
        T=[(u(b,t,'8h'),u(b,t+16,'Q')[0]) for t in lists(b)[1]]; g={}
        for h,v in T: g.setdefault(h[0],[]).append((h[4:8],(1<<((v>>26)&15),1<<((v>>30)&15)),h[3]))
        for k in sorted(g): out.append((len(out),hex(k),g[k]))
    return out
def dds(f):
    b=open(f,'rb').read(148)
    if b[:4]!=b'DDS ': return b[:4]
    h,w=u(b,12,'2I'); return (w,h),b[84:88],'mips',u(b,28,'I')[0],'bpp',u(b,88,'I')[0], u(b,128,'I')[0] if b[84:88]==b'DX10' else ''
if __name__=='__main__':
    for f,r in zip(sys.argv[1::2],sys.argv[2::2]):
        d=open(f,'rb').read(); print('##',f, [(e[0],e[2],e[4]) for e in (u(d,16+16*i,'HH4sII') for i in range(u(d,4,'I')[0]))] if d[:3]==b'BAR' else '')
        for p in paxof(d):
            for c in canv(p): print('  ',c)
        for g in sorted(glob.glob(r+'/**/*',recursive=True)):
            if os.path.isfile(g): print('     ',os.path.relpath(g,r),dds(g) if g.endswith('dds') else os.path.getsize(g))
