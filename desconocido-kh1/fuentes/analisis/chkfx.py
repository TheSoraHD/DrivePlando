import sys; sys.path.insert(0,'/tmp/w')
from em import rows,u
from collections import Counter
for f in sys.argv[1:]:
    C=Counter(); bad=[]
    for i,h,E in rows(f):
        for j,(eh,pr,b,B) in enumerate(E):
            for q in pr:
                if not q[1]: continue
                C[hex(u(b,B+q[3]+q[1]*q[2],'I')[0])]+=1
                t=[u(b,B+q[3]+k*q[1],'I')[0] for k in range(q[2])]
                if t!=sorted(t): bad.append((i,j,q[:3],[hex(v) for v in t]))
    print(f,C,'unordered',bad)
