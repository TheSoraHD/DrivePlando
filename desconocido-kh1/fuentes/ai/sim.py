"""Runs the bdscript with a mock of the game: checks logic, stack use, endless loops, freed handles."""
import re,sys,math,random,struct,collections
T=open('B_EX3010_b_ex.bdscript',encoding='utf-8-sig').read(); ws=int(re.search(r'WorkSize: (\d+)',T)[1]); text,bss=T.split(' section .text\n')[1].split('section .bss')
code=[];lab={};
for l in text.split('\n'):
    l=l.split(';')[0].rstrip(); m=re.match(r'(\w+):',l)
    if m: lab[m[1]]=len(code); continue
    if not l.strip(): continue
    m=re.match(r" db '(.*?)'",l)
    if m: code.append(['db',m[1]]); continue
    code.append(l.strip().replace(',',' ').split())
WB={};o=0
for l in bss.split('\n'):
    m=re.match(r'(\w+):',l)
    if m: WB[m[1]]=o
    m=re.match(r' resb (\d+)',l)
    if m: o+=int(m[1])
assert o==ws,(o,ws)
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1); HP0=float(sys.argv[2]) if len(sys.argv)>2 else 1
mem={}; nxt=[0x100000]  # address -> value (dword granularity)
def new(n): a=nxt[0]; nxt[0]+=(n+31)//16*16; return a
W=new(ws); OBJ=new(16); MO=77
S=dict(t=0,hp=1000.0*HP0,pos=[0.,0.,-300.],dir=[0.,0.,1.,1.],mo=0,mt=0.,anim=0,act=None,push=None,hidden=0)
P=[0.,0.,600.]; LEN=collections.defaultdict(lambda:40.,{200:188,202:14,210:32,211:36,212:32,213:38,214:62,215:32,216:68,217:54,218:74,219:38,220:70,221:34,222:22,226:24,227:32,228:92,229:122,230:16,231:216,232:76,237:120,238:60,239:64})
log=[];h=[1000];alive={'fx':{},'atk':{}};stats=collections.Counter();mx=[0]
def setv(a,v):
    for i in range(4): mem[a+4*i]=float((list(v)+[1.0])[i])
def getv(a): return [mem.get(a+4*i,0.) for i in range(4)]
def tv(v): a=new(16); setv(a,v); return a
class Th:
    def __init__(s,l,args): s.sp=[new(4096)]; s.base=s.sp[0]; s.st=list(args); s.pc=lab[l] if isinstance(l,str) else l; s.ra=[]; s.gen=s.run()
    def run(s):
        n=0; st=s.st
        while 1:
            c=code[s.pc]; s.pc+=1; k=c[0]; sp=s.sp[-1]; n+=1
            if n>20000: raise Exception('endless loop at '+str(max((l for l in lab if lab[l]<=s.pc),key=lab.get)))
            assert len(st)<100
            if k=='pushImm': st.append(int(c[1]) if re.match(r'-?\d+$',c[1]) else lab[c[1]])
            elif k=='pushImmf': st.append(float(c[1]))
            elif k=='pushFromFSp': st.append(mem.get(sp+int(c[1]),0))
            elif k=='pushFromPSp': st.append(sp+int(c[1]))
            elif k=='pushFromFSpVal': st.append(mem.get(mem[sp]+int(c[1]),0))
            elif k=='pushFromPSpVal': st.append(mem[sp]+int(c[1]))
            elif k=='pushFromFWp': st.append(mem.get(W+WB[c[1]],0))
            elif k=='pushFromPWp': st.append(W+WB[c[1]])
            elif k=='pushFromPAi': st.append(lab[c[1]])
            elif k=='popToSp': mem[sp+int(c[1])]=st.pop(); mx[0]=max(mx[0],sp+int(c[1])+4-s.base)
            elif k=='popToSpVal': mem[mem[sp]+int(c[1])]=st.pop()
            elif k=='popToWp': mem[W+WB[c[1]]]=st.pop()
            elif k in('memcpyToSp','memcpyToSpVal'):
                a=st.pop(); v=[mem.get(a+i,0) for i in range(0,int(c[1]),4)]; d=(sp if k=='memcpyToSp' else mem[sp])+int(c[2])
                if k=='memcpyToSp': assert int(c[2])%4==0; mx[0]=max(mx[0],d+16-s.base)
                for i,x in enumerate(v): mem[d+4*i]=x
            elif k=='memcpy':
                v=st.pop(); a=st.pop()
                if c[1]=='0': mem[a]=v
                else:
                    x=[mem.get(v+i,0) for i in range(0,int(c[1]),4)]
                    for i,y in enumerate(x): mem[a+4*i]=y
            elif k=='fetchValue': st.append(mem.get(st.pop()+int(c[1]),0))
            elif k=='drop': st.pop()
            elif k=='dup': st.append(st[-1])
            elif k in('add','addf','sub','subf','mul','mulf','div','divf','eqzv','neqzv'):
                b=st.pop();a=st.pop()
                if k[-1]=='f': assert isinstance(a,float) and isinstance(b,float),(k,a,b,s.pc)
                elif k in('add','sub','mul'): assert isinstance(a,int) and isinstance(b,int),(k,a,b,s.pc)
                st.append({'add':lambda:a+b,'sub':lambda:a-b,'mul':lambda:a*b,'div':lambda:a/b if k=='divf' else a//b,'eqz':lambda:int(bool(a) and bool(b)),'neq':lambda:int(bool(a) or bool(b))}[k[:3]]())
            elif k in('eqz','neqz','infzf','supzf','infoezf','supoezf','msb','msbi','info'):
                a=st.pop(); st.append(int({'eqz':a==0,'neqz':a!=0,'infzf':a<0,'supzf':a>0,'infoezf':a<=0,'supoezf':a>=0,'msb':a<0,'msbi':a>=0,'info':a<=0}[k]))
            elif k=='citf': st.append(float(st.pop()))
            elif k=='cfti': st.append(int(st.pop()))
            elif k=='sin': st.append(math.sin(st.pop()))
            elif k=='cos': st.append(math.cos(st.pop()))
            elif k=='jz': s.pc=s.pc if st.pop() else lab[c[1]]
            elif k=='jnz': s.pc=lab[c[1]] if st.pop() else s.pc
            elif k=='jmp': s.pc=lab[c[1]]
            elif k=='gosub': s.ra.append(s.pc); s.sp.append(sp+4*int(c[1])); s.pc=lab[c[2]]
            elif k=='ret':
                if not s.ra: assert not st,st; return
                s.pc=s.ra.pop(); s.sp.pop()
            elif k=='halt': n=0; yield
            elif k=='syscall': sysc(st,int(c[1]),int(c[2]))
            else: raise Exception(k)
NOFX=float(sys.argv[5]) if len(sys.argv)>5 else 0.
ths=[]; FXN={}; OWN=set(); LOOP=set(); PL=dict(mo=0,hp=80,pos=None); SEALED=[0]
USEL=[0,1,2,3,4,7,8,9,10,11,12,13,14,15,17,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,36,37,38,39,40,41,42,43,45,46,48,49,51,68,69,70,71,133]; LIFE={i:120 for i,n in enumerate(USEL) if n not in(0,1,2,13,20,21,26,31,32,33,133,34,39,41,42,43,51,68,70,71)}
def isf(*a): assert all(isinstance(x,float) for x in a),a
def pops(st,n): r=st[-n:] if n else []; del st[len(st)-n:]; return r
def sysc(st,a,b):
    k=(a,b); stats[k]+=1
    if k==(0,2): log.append((S['t'],code[pops(st,1)[0]][1])); return
    if k==(0,3): st.append(1.0)
    elif k==(2,23): pops(st,1); st.append(55)
    elif k==(1,120): assert pops(st,1)[0]==55; st.append(tv(P))
    elif k==(1,140): pops(st,1); st.append(1)
    elif k==(1,147): a_=pops(st,1)[0]; st.append(tv(P if mem.get(a_+4)==99 else S['pos']))
    elif k==(1,201): pops(st,1); st.append(tv(S['dir']))
    elif k==(0,5): p,q=map(getv,pops(st,2)); st.append(tv([x-y for x,y in zip(p,q)]))
    elif k==(0,4): p,q=map(getv,pops(st,2)); st.append(tv([x+y for x,y in zip(p,q)]))
    elif k==(0,6): st.append(math.hypot(*getv(pops(st,1)[0])[:3]))
    elif k==(0,7): p=pops(st,1)[0]; v=getv(p); l=math.hypot(*v[:3]); assert l<1e6; setv(p,[x/(l or 1) for x in v[:3]]+[l]); st.append(l)
    elif k==(0,13): p,r=pops(st,2); isf(r); v=getv(p); st.append(tv([v[0]*math.cos(r)+v[2]*math.sin(r),v[1],-v[0]*math.sin(r)+v[2]*math.cos(r),v[3]]))
    elif k==(0,36): p,f=pops(st,2); isf(f); st.append(tv([x*f for x in getv(p)]))
    elif k==(0,45): p,q,f=pops(st,3); isf(f); setv(p,[x+y*f for x,y in zip(getv(p)[:3],getv(q)[:3])]+[1.])
    elif k==(1,111):
        o_,v,f=pops(st,3); isf(f); v=getv(v); assert abs(math.hypot(*v[:3])-1)<.01,v; S['mv']=[x*f for x in v[:3]]
    elif k in((1,4),(1,79)): o_,v=pops(st,2); v=getv(v); S['dir']=v; assert abs(math.hypot(*v[:3])-1)<.01,v
    elif k in((1,12),(1,11)): 
        m,i,f=pops(st,3); isf(f)
        if m==99: PL['mo']=i
        else: assert m==MO; S['mo'],S['mt']=i,0.; S.setdefault('seen',collections.Counter())[i]+=1
    elif k==(1,14): st[-1]=int(S['mt']>=LEN[S['mo']]-1)
    elif k==(1,3): st.append(99)
    elif k==(2,39): assert pops(st,1)[0] in alive['atk']; st.append(int(random.random()<.01))
    elif k==(1,233): a_,v,i=pops(st,3); assert a_==89 and v>0; PL['hp']=v; stats['drain']+=1
    elif k==(1,155): o_,v,x,y=pops(st,4); assert mem.get(o_+4)==99 and v==-1; PL['hp']+=v; assert PL['hp']>0; stats['drain']+=1; st.append(0)
    elif k==(2,17): x,o_,p_,q_=pops(st,4); assert x in alive['atk'] and mem.get(o_+4)==99; stats['strikes']+=1
    elif k==(1,237): v=pops(st,5); assert sorted(v[:4]) in([103]*4,[722,722,722,723]); SEALED[0]+=1; r_=random.random(); S['key']=(S['t'],723) if r_<.004 and v[0]!=103 else (S['t'],722) if r_<.02 and v[0]!=103 else S.get('key')
    elif k==(1,112): o_,f,arg=pops(st,3); assert mem.get(o_+4)==99 and arg and not S.get('hook'); S['hook']=Th(f,[PO,arg]); stats['hook']+=1
    elif k==(1,221): o_,c_,x=pops(st,3); assert mem.get(o_+4)==99 and c_==672; st.append(1)
    elif k==(1,29): c_,o_,m_,f_=pops(st,4); isf(f_); assert mem.get(c_+4)==MO and mem.get(o_+4)==99 and m_==252; PL['mo']=252; stats['capture']+=1; st.append(1)
    elif k==(1,153): o_,v=pops(st,2); assert mem.get(o_+4)==99 and len(getv(v))==4
    elif k==(1,13): m_,i_,f_=pops(st,3); isf(f_); assert m_==99 and i_==0
    elif k==(2,92): st.append(int(pops(st,1)[0]==2))
    elif k==(1,74): assert mem.get(pops(st,1)[0]+4)==99; PL['mo']=0
    elif k==(1,15) and st[-1]==99: st[-1]=PL['mo']
    elif k==(1,15): assert st[-1]==MO; st[-1]=S['mo']
    elif k==(1,67): o_,i=pops(st,2); st.append(LEN[i]/2.0)
    elif k==(0,17): st.append(random.random()*pops(st,1)[0])
    elif k==(0,18): x,y=pops(st,2); isf(x,y); st.append(random.uniform(x,y))
    elif k in((1,8),(1,9)): o_,n=pops(st,2); S['act' if b==8 else 'push']=code[n][1]
    elif k==(1,10): pops(st,1); st.append(int(bool(S['act'] or S.get('cur'))))
    elif k==(1,84): st[-1]=89 if mem.get(st[-1]+4)==99 else 88
    elif k==(1,228): a_=pops(st,2)[0]; st.append(PL['hp'] if a_==89 else int(S['hp']))
    elif k==(1,230): pops(st,2); st.append(S['hp']/1000)
    elif k==(1,181): pops(st,1); assert not S.get('light'); S['light']=777; stats['dark']+=1; st.append(777)
    elif k==(1,182): assert pops(st,2)==[777,1]
    elif k==(1,183): v=pops(st,5); isf(v[4]); assert v[0]==777 and S['light']==777
    elif k==(1,184): v=pops(st,2); isf(v[1]); assert v[0]==777 and S['light']==777; S['light']=0
    elif k==(1,83): pops(st,3); st.append(tv([x+30 for x in S['pos']]))
    elif k in((1,21),(1,87),(1,22)):
        ar=pops(st,{21:4,87:4,22:5}[b]); stats['fx%d'%ar[1]]+=1
        if random.random()<NOFX: st.append(0); return      # no room for another effect
        h[0]+=1; st.append(h[0])
        assert 0<=ar[1]<49,ar; alive['fx'][h[0]]=S['t']; FXN[h[0]]=ar[1]; own=ar[{21:2,87:2,22:3}[b]]==0; own and OWN.add(h[0])
    elif k==(0,50):
        x=pops(st,1)[0]; assert x,'effect 0 passed to is_active: closes the game'; assert x in OWN,'freed effect passed to is_active: %d'%USEL[FXN[x]]
        if x in alive['fx'] and (S['t']-alive['fx'][x]>LIFE.get(FXN[x],99999) or random.random()<.002): alive['fx'].pop(x)   # effects end by themselves
        st.append(int(x in alive['fx']))
    elif k in((0,51),(0,52),(0,85)):          # the game frees the effect: the script may not touch it again
        x=pops(st,3 if b==52 else 1)[0]; assert x,'kill of effect 0'; assert x in OWN,'effect used after it was freed (or never kept): %d'%USEL[FXN[x]]
        if b!=51: assert x in alive['fx'],'stop of a finished effect'
        OWN.discard(x); alive['fx'].pop(x,None)
    elif k==(1,318): x=pops(st,2)[1]; assert x//1000==870 and 0<=x%1000<58; stats['se%d'%(x%1000)]+=1
    elif k in((0,38),(0,41),(0,39)): x,v=pops(st,2); assert x in OWN; assert x in alive['fx']; assert all(abs(q)<1e5 for q in getv(v))
    elif k==(2,10): pops(st,4); h[0]+=1; alive['atk'][h[0]]=S['t']; st.append(h[0]); mx.append(len(alive['atk']))
    elif k==(2,13): alive['atk'].pop(pops(st,1)[0])
    elif k==(2,11): x,r,z=pops(st,3); isf(r,z); assert x in alive['atk']
    elif k==(2,12): x,v=pops(st,2); assert x in alive['atk']; S.setdefault('ap',{})[x]=getv(v)
    elif k==(2,14): x=pops(st,1)[0]; assert x in alive['atk']; st.append(int(math.dist(S['ap'].get(x,[9e9]*3)[:3],[P[0],-60,P[2]])<100 and random.random()<.05))
    elif k==(0,47): n=pops(st,1)[0]; a_=new(n); st.append(a_); [mem.__setitem__(a_+i,0xCDCDCD) for i in range(0,n,4)]
    elif k==(0,48): stats['free']+=1; pops(st,1)
    elif k==(2,20): f,arg=pops(st,2); ths.append(Th(f,[arg])); st.append(1); stats['spawn']+=1
    elif k==(1,131): pass
    elif k==(1,132): pops(st,1)
    elif k in((1,19),(1,20)): m,f=pops(st,2); isf(f); S['hidden']=b==19
    elif k in((1,70),(1,71)): o_,f=pops(st,2); S.setdefault('flags',set()); (S['flags'].add if b==70 else S['flags'].discard)(f)
    elif k==(1,121): pops(st,3)
    elif k==(2,76): isf(pops(st,2)[1])
    elif k==(1,148):
        a_,v=pops(st,2)
        if mem.get(a_+4)==99: PL['pos']=getv(v)[:3]; assert max(map(abs,PL['pos']))<5000
        else: S['pos']=getv(v)[:3]
    elif k==(1,28): pops(st,1); S['left']=1
    elif k in((1,34),(1,301)): st.append(0)
    else: raise Exception(('syscall',k))
mem[OBJ+4]=MO; mem[W]=0; mem[W+4]=MO; OBJ=W; PO=new(16); mem[PO+4]=99
for w in('WPHASE','WCOUNT','WSTEP','WGRAB','WWRONG','WHIDE','WRESTM','WRESTT','WMAGN','WSEAL','WHITF','WHITN','WDARK'): mem[W+WB[w]]=0
acts={}
for m in re.finditer(r"pushFromPAi (\w+)[^\n]*\n pushImm (\d+)\n pushImm (\w+)\n(?: pushImm \w+\n){8} syscall 1, 6",T): acts[code[lab[m[1]]][1]]=(int(m[2]),m[3])
main=Th('TR1',[]); cur=None; FR=int(sys.argv[3]) if len(sys.argv)>3 else 36000; dist=[]; run=lambda t:next(t.gen,'end')
for t in range(FR):
    S['t']=t; S['mv']=None; S['mt']+=1
    if t%600==599 and S.get('cur') and random.random()<.3: S['act']='revenge'
    PL['mo']=68 if t%1500<50 else 0
    if S["mo"] in(0,1,72,74,76,77,200,232) and 3 not in S.get('flags',()) and random.random()<.05: stats['hit']+=1; run(Th('TR6',[2 if random.random()<.3 else 1]))
    ang=t/300; P[0]=500*math.sin(ang); P[2]=600*math.cos(ang*.7)
    if t%30==0: S['hp']=max(1,S['hp']-0.9*HP0)
    if S['act']: n=S['act']; S['act']=None; S['cur']=n; cur=Th(acts[n][1],[OBJ]); stats['act '+n]+=1
    if cur and run(cur)=='end': cur=None; S['cur']=None; assert 3 not in S.get('flags',()) or S['act']=='gravity',n
    if S['act'] is None and cur is None and S['push']: S['act'],S['push']=S['push'],None
    run(main)
    if S.get('hook') and run(S['hook'])=='end': S['hook']=None; assert PL['mo']==0
    if S.get('key',0) and S['key'][0]==t-1: run(Th('TR11',[PO,S['key'][1],OBJ])); stats['freed by command' if S['key'][1]==723 else 'wrong']+=1
    for x in list(ths):
        if run(x)=='end': ths.remove(x)
    if S['mv']: S['pos']=[max(-1500,min(1500,a+b)) for a,b in zip(S['pos'],S['mv'])]
    dist.append(math.dist(S['pos'],P))
print('captures',stats['capture'],'hits',stats['hit'],'freed',stats['freed by command'],'wrong',stats['wrong'],'strikes',stats['strikes']); print('seal ticks',SEALED[0],'drained',stats['drain'],'gravity',stats['act gravity']); print('phase',[mem[W+WB[w]] for w in('WPHASE','WCOUNT','WSTEP')],'hp',S['hp'],'max stack bytes',mx[0],'max attacks',max(mx[1:] or [0]),'threads left',len(ths),'spawn',stats['spawn'],'free',stats['free'],'left fx/atk',len(alive['fx']),len(alive['atk']))
now=S['t']; print('effects never ended',collections.Counter(USEL[FXN[x]] for x,t0 in alive['fx'].items() if now-t0>LIFE.get(FXN[x],99999) or LIFE.get(FXN[x]) is None))
print('kept effects never given back',len(OWN),collections.Counter(USEL[FXN[x]] for x in OWN)); print({k:v for k,v in stats.items() if isinstance(k,str)}); print('motions',dict(sorted(S['seen'].items())),'mean dist',sum(dist)/len(dist))
print([(t//60,n[11:]) for t,n in log if 'act_' in n and 'mode' not in n][:int(sys.argv[4]) if len(sys.argv)>4 else 45])
