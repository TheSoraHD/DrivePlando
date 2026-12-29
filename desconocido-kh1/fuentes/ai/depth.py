import re,sys
for f in sys.argv[1:]:
    T=open(f,encoding='utf-8-sig').read().replace('\r','').split(' section .text')[1].split('section .bss')[0]
    code=[];lab={}
    for l in T.split('\n'):
        l=l.split(';')[0].rstrip(); m=re.match(r'(\w+):',l)
        if m: lab[m[1]]=len(code); continue
        if l.strip() and ' db ' not in l: code.append(l.strip().replace(',',' ').split())
    memo={}
    def d(e):
        if e in memo: return memo[e]
        memo[e]=0; seen=set(); todo=[lab[e]]; mx=0
        while todo:
            p=todo.pop()
            if p in seen or p>=len(code): continue
            seen.add(p); c=code[p]
            if c[0] in('popToSp',): mx=max(mx,int(c[1])+4)
            if c[0]=='memcpyToSp': mx=max(mx,int(c[2])+int(c[1]))
            if c[0]=='gosub': mx=max(mx,4*int(c[1])+d(c[2]))
            if c[0] in('jz','jnz','jmp') and c[1] in lab: todo.append(lab[c[1]])
            if c[0] not in('ret','jmp'): todo.append(p+1)
        memo[e]=mx; return mx
    sys.setrecursionlimit(9999)
    ent={x[1] for x in code if x[0]=='pushImm' and x[1] in lab}|{l for l in lab if l.startswith('TR')}
    r=sorted(((d(e),e) for e in ent),reverse=True)[:3]; print(f.split('/')[-1],r)
