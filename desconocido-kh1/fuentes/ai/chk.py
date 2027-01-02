import re,sys
f=sys.argv[1]; T=open(f,encoding='utf-8-sig').read().replace('\r','').split(' section .text\n')[1].split('section .bss')[0]
sysc={}
import glob
for g in glob.glob('/home/user/DrivePlando/files/ai/*.bdscript'):
    for a,b,i,o in re.findall(r'syscall (\d+), (\d+) ; \S+ \((\d+) in, (\d+) out\)',open(g).read()): sysc[a,b]=(int(i),int(o))
sysc['1','55']=(5,0)
code=[];lab={}
for l in T.split('\n'):
    l=l.split(';')[0].rstrip()
    m=re.match(r'(\w+):',l)
    if m: lab[m[1]]=len(code); continue
    if l.strip() and not l.strip().startswith('db'): code.append(l.strip().replace(',',' ').split())
def args(e):   # popToSp count at entry
    n=0
    while code[lab[e]+n][0]=='popToSp': n+=1
    return n
memo={}
def ret(e):
    if e in memo: return memo[e]
    memo[e]=None; seen={}; todo=[(lab[e],0)]; res=set(); bad=[]
    while todo:
        p,d=todo.pop()
        if p in seen:
            if seen[p]!=d: bad.append((e,'merge',p,seen[p],d,code[p]))
            continue
        seen[p]=d; o=code[p]; k=o[0]; nx=[p+1]
        if k.startswith('pushFrom') or k in('pushImm','pushImmf','dup'): d+=1
        elif k in('popToSp','popToWp','popToSpVal','memcpyToSp','memcpyToSpVal','memcpyToWp','drop','add','sub','mul','addf','subf','mulf','divf','eqzv','neqzv','div'): d-=1
        elif k=='memcpy': d-=2
        elif k in('jz','jnz'): d-=1; nx.append(lab[o[1]])
        elif k=='jmp': nx=[lab[o[1]]]
        elif k=='gosub':
            r=ret(o[2]); d+= -args(o[2])+(r or 0)
            if o[2]=='L2766': nx=[]
        elif k=='syscall': i,q=sysc[o[1],o[2]]; d+=q-i
        elif k=='ret': res.add(d+args(e)); nx=[]
        elif k not in('eqz','neqz','infzf','supzf','infoezf','supoezf','msb','msbi','info','halt','fetchValue','citf','cfti','degr','sin','cos','neg','negf'): print('?',o)
        todo+=[(n,d) for n in nx]
    memo[e]=res.pop()-0 if len(res)==1 else (0 if not res else ('AMB',res))
    if isinstance(memo[e],int): memo[e]-=0
    out.extend(bad); return memo[e] if isinstance(memo[e],int) else 0
out=[]
ents=[l for l in lab if re.match(r'(L\d+|TR\d+|[A-Z]+)$',l) and lab[l]<len(code) and code[lab[l]][0].startswith(('popToSp','pushFrom','gosub'))]
tgt={o[2] for o in code if o[0]=='gosub'}|{o[1] for o in code if o[0]=='pushImm' and o[1] in lab}|{'TR0','TR1','TR13'}
for e in sorted(tgt):
    r=ret(e); 
    if not re.match(r'L\d',e) or not isinstance(memo[e],int): print(e,'args',args(e),'returns',memo[e])
print('problems',out); print('syscalls missing none; code',len(code))
