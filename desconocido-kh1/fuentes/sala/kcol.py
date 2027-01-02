import struct,collections
def load(path,which):
    d=open(path,'rb').read(); b=struct.unpack_from('<I',d,0x10 if which=='A' else 0x58)[0]
    h=struct.unpack_from('<18I',d,b); g=lambda k:(b+h[2*k],h[2*k+1])
    o,s=g(1); V=[struct.unpack_from('<3f',d,o+i*12) for i in range(s//12)]
    o,s=g(2); N=[struct.unpack_from('<4h',d,o+i*8) for i in range(s//8)]
    o,s=g(3); F=[struct.unpack_from('<4hHBBfHH',d,o+i*20) for i in range(s//20)]
    return h,V,N,F
if __name__=='__main__':
    for m in ('10','12'):
        for w in 'AB':
            h,V,N,F=load('kh1/pc00_%s.bin'%m,w)
            print(m,w,[hex(x) for x in h[:18]],len(V),len(N),len(F)); 
            bad=[f for f in F if max(f[:4])>=len(V) or f[4]>=len(N)]
            print(' bad',len(bad))
            c=collections.defaultdict(lambda:[0,[1e9]*3,[-1e9]*3])
            for f in F:
                e=c[f[5],f[6],f[8],f[9]];e[0]+=1
                for i in f[:4]:
                    if i<0: continue
                    for k in range(3): e[1][k]=min(e[1][k],V[i][k]);e[2][k]=max(e[2][k],V[i][k])
            for k in sorted(c): print('  ',k,c[k][0],[round(x) for x in c[k][1]],[round(x) for x in c[k][2]])
