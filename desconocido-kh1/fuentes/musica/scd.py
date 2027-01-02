import struct,sys
def pages(b):
    p=0;R=[]
    while p<len(b) and b[p:p+4]==b'OggS':
        n=b[p+26]; s=b[p+27:p+27+n]; g=struct.unpack_from('<q',b,p+6)[0]; L=27+n+sum(s); R.append((p,g,L,b[p+5],sum(1 for x in s if x<255))); p+=L
    return R,p
if __name__=='__main__':
    for f in sys.argv[1:]:
        d=open(f,'rb').read(); o=struct.unpack_from('<I',d,0x3c)[0]; e=struct.unpack_from('<I',d,o)[0]; h=struct.unpack_from('<8I',d,e); x=e+32
        if h[7]: x+=struct.unpack_from('<I',d,x+4)[0]
        q=struct.unpack_from('<4B2If5I'.replace('5I','4I'),d,x); sk=q[7];hs=q[8]; T=struct.unpack_from(f'<{sk//4}I',d,x+32); H=d[x+32+sk:x+32+sk+hs]; st=e+32+h[6]; D=d[st:st+h[0]]; k=q[2]
        if k: H=bytes(c^k for c in H)
        print(f[-20:],h,q,'hdr',H[:4],'data',D[:4],'datalen',len(D),'after',len(d)-st-len(D))
        P,end=pages(D); G={p:i for i,(p,*_) in enumerate(P)}; HP,_=pages(H); print(' hdr pages',[(a,b_,c) for a,b_,c,*_ in HP],'pages',len(P),'end',end,'table n',len(T),'all page starts',all(t in G for t in T),'dur',P[-1][1]/h[2] if P else None)
        if P: print('  first',P[:3],'loops',[ (l,l in G,P[G[l]-1][1] if l in G else None) for l in h[4:6]],'table->gran before',[ (P[G[t]-1][1] if t in G and G[t] else 0) for t in T[:8]],'idx',[G.get(t) for t in T[:6]])
