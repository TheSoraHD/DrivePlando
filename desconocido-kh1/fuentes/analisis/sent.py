import sys; sys.path.insert(0,'/tmp/w')
from em import rows,u
from collections import Counter,defaultdict
L=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,17,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,36,37,38,39,40,41,45,46,49]
for f in sys.argv[1:]:
    C=Counter(); bad=defaultdict(Counter); last=Counter()
    for i,h,E in rows(f):
        for j,(eh,pr,b,B) in enumerate(E):
            life=u(eh,24,'2I'); 
            for q in pr:
                T=[u(b,B+q[3]+k*q[1],'I')[0] if q[1] else None for k in range(q[2])]
                if q[1]==0: C['size0']+=1; continue
                nx=u(b,B+q[3]+q[2]*q[1],'I')[0]
                C['n=%s'%min(q[2],3)]+=1; last[hex(T[-1])]+=1
                # danger: the dword after the last record equals a frame time reached later or now
                if T[-1]<0x10000000 : bad[L[i] if 'all' in f or 'known' in f else i][(q[0],q[2],hex(T[-1]),hex(nx))]+=1
    print(f,dict(C),last.most_common(12))
    for k,v in bad.items():
        g=[(x,c) for x,c in v.items() if int(x[3],16)%0x1000==0 and int(x[3],16)<0x70000000]
        print(k,'no sentinel',sum(v.values()),'next looks like a time:',g[:12])
