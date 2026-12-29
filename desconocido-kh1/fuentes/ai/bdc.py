"""Tiny compiler: a typed subset of Python -> BDX assembler (bdscript).
Types: i (int / pointer), f (float), v (vector, 16 bytes, 16-aligned). Parameters: name:i|f|v (default i)."""
import ast
SYS={ # name: (group, index, result type or None)
'attack_new':(2,10,'i'),'attack_radius':(2,11,None),'attack_pos':(2,12,None),'attack_hit':(2,14,'i'),'attack_pax':(2,22,None),
'motion_change':(1,12,None),'motion_start':(1,11,None),'motion_end':(1,14,'i'),'motion_id':(1,15,'i'),'motion_len':(1,67,'f'),
'fadein':(1,20,None),'fadeout':(1,19,None),'flag':(1,70,None),'unflag':(1,71,None),'ft':(0,3,'f'),
'pos':(1,147,'v'),'dir_':(1,201,'v'),'set_dir':(1,79,None),'wish_dir':(1,4,None),'move':(1,111,None),'tgt':(2,23,'i'),'tpos':(1,120,'v'),
'texist':(1,140,'i'),'vadd':(0,4,'v'),'vsub':(0,5,'v'),'vlen':(0,6,'f'),'vnorm':(0,7,'f'),'roty':(0,13,'v'),'vmul':(0,36,'v'),'vaddf':(0,45,None),
'randf':(0,17,'f'),'randr':(0,18,'f'),'act':(1,8,None),'push':(1,9,None),'karma':(2,76,None),'sheet':(1,84,'i'),'hp':(1,228,'i'),'hprate':(1,230,'f'),
'bone':(1,83,'v'),'fx':(1,21,'i'),'fx_bind':(1,87,'i'),'fx_pos':(1,22,'i'),'fx_setpos':(0,38,None),'fx_setdir':(0,41,None),'fx_kill':(0,51,None),'fx_act':(0,50,'i'),'fx_setscale':(0,39,None),'attack_free':(2,13,None),'fx_loopend':(0,44,None),'obj_se':(1,318,None),'fx_stop':(0,85,None),'fx_fade':(0,52,None),
'reflected':(2,39,'i'),'player':(1,3,'i'),'setpos':(1,148,None),'sethp':(1,233,None),'cmdtop':(1,237,None),'addhp':(1,155,'i'),'strike':(2,17,None),'hook':(1,112,None),'can_cmd':(1,221,'i'),'idle':(1,74,None),'capture':(1,29,'i'),'reset_pos':(1,153,None),'motion_push':(1,13,None),'light_new':(1,181,'i'),'light_flag':(1,182,None),'light_color':(1,183,None),'light_out':(1,184,None)}
class Fn: pass
class Compiler:
    def __init__(s,src,externs,strings,globs,consts):
        s.ext=externs; s.str=strings; s.g=globs; s.c=consts; s.fns={}; s.n=0
        s.tree=[f for f in ast.parse(src).body if isinstance(f,ast.FunctionDef)]
        for f in s.tree: s.fns[f.name]=([(a.arg,a.annotation.id if a.annotation else 'i') for a in f.args.args],f.returns.id if f.returns else None)
    def lab(s): s.n+=1; return f'Z{s.n}'
    def alloc(s,t):
        if t=='v': s.top=(s.top+15)//16*16; o=s.top; s.top+=16
        else: o=s.top; s.top+=4
        s.mx=max(s.mx,s.top); return o
    def e(s,*l): s.out+=[' '+x for x in l]
    def compile(s):
        r=[]
        for f in s.tree: r+=s.fn(f)
        return '\n'.join(r)+'\n'
    def fn(s,f):
        args,s.ret=s.fns[f.name]; best=None
        # two passes: the gosub frame size depends on the final frame size
        s.A=4; n0=s.n
        for _ in range(2):
            s.n=n0; s.out=[]; s.top=s.mx=0; s.vars={}; s.loops=[]; s.name=f.name
            for a,t in args: s.vars[a]=(s.alloc(t),t)
            for a,t in reversed(args): s.e(f'memcpyToSp 16, {s.vars[a][0]}' if t=='v' else f'popToSp {s.vars[a][0]}')
            s.body(f.body)
            if not isinstance(f.body[-1],ast.Return):
                assert s.ret is None,f.name; s.e('ret')
            s.A=(s.mx//4+2+3)//4*4
        return [f'{f.name}:']+s.out
    def body(s,b):
        for x in b: s.stmt(x)
    def var(s,n,t):
        if n not in s.vars: s.vars[n]=(s.alloc(t),t)
        assert s.vars[n][1]==t,(s.name,n,t,s.vars[n]); return s.vars[n][0]
    def stmt(s,x):
        if isinstance(x,ast.AugAssign): x=ast.Assign([x.target],ast.BinOp(ast.copy_location(ast.Name(x.target.id,ast.Load()),x) if isinstance(x.target,ast.Name) else x.target,x.op,x.value))
        if isinstance(x,ast.Assign):
            T=x.targets[0]
            if isinstance(T,ast.Name):
                if T.id in s.g: s.x(x.value); s.e(f'popToWp {s.g[T.id]}'); return
                # reserve new variables before the temporaries of the expression
                k=s.top; t=s.peek(x.value); o=s.var(T.id,t); keep=s.top; assert s.x(x.value)==t
                s.e(f'memcpyToSp 16, {o}' if t=='v' else f'popToSp {o}'); s.top=keep; return
            assert isinstance(T,ast.Subscript); keep=s.top
            p=s.addr(T); t=s.x(x.value); s.e('memcpy 16' if t=='v' else 'memcpy 0'); s.top=keep; return
        keep=s.top
        if isinstance(x,ast.Expr):
            if isinstance(x.value,ast.Constant): return
            if s.x(x.value,True) is not None: s.e('drop')
            s.top=keep
        elif isinstance(x,ast.If):
            a,b=s.lab(),s.lab(); s.cond(x.test,a); s.top=keep; s.body(x.body)
            if x.orelse: s.e(f'jmp {b}')
            s.out.append(a+':')
            if x.orelse: s.body(x.orelse); s.out.append(b+':')
        elif isinstance(x,ast.While):
            a,b=s.lab(),s.lab(); s.out.append(a+':'); s.cond(x.test,b); s.top=keep; s.loops.append((a,b)); s.body(x.body); s.loops.pop(); s.e(f'jmp {a}'); s.out.append(b+':')
        elif isinstance(x,ast.Break): s.e(f'jmp {s.loops[-1][1]}')
        elif isinstance(x,ast.Pass): pass
        elif isinstance(x,ast.Return):
            if x.value: assert s.x(x.value)==s.ret,(s.name,'return')
            else: assert s.ret is None
            s.e('ret'); s.top=keep
        else: raise Exception(ast.dump(x))
    def cond(s,t,no):
        "jump to `no` when false"
        if isinstance(t,ast.Constant): 
            if not t.value: s.e(f'jmp {no}')
            return
        if isinstance(t,ast.BoolOp):
            if isinstance(t.op,ast.And):
                for v in t.values: s.cond(v,no)
            else:
                yes=s.lab()
                for v in t.values[:-1]: nx=s.lab(); s.cond(v,nx); s.e(f'jmp {yes}'); s.out.append(nx+':')
                s.cond(t.values[-1],no); s.out.append(yes+':')
            return
        assert s.x(t)=='i'; s.e(f'jz {no}')
    def peek(s,x):
        sv=(s.out,s.top,s.mx,s.n,dict(s.vars)); s.out=[]; t=s.x(x); s.out,s.top,s.mx,s.n,s.vars=sv; assert t,(s.name,ast.dump(x)); return t
    def addr(s,x):
        s.x(x.value); k=x.slice
        if isinstance(k,ast.Tuple): k=k.elts[0]
        assert isinstance(k,ast.Constant)
        if k.value: s.e(f'pushImm {k.value}','add')
    def x(s,x,stm=False):
        if isinstance(x,ast.Constant):
            if isinstance(x.value,str): s.e(f'pushFromPAi {s.str(x.value)}'); return 'i'
            if isinstance(x.value,float): s.e(f'pushImmf {x.value:.7g}'); return 'f'
            s.e(f'pushImm {int(x.value)}'); return 'i'
        if isinstance(x,ast.Name):
            if x.id in s.c: return s.x(ast.Constant(s.c[x.id]))
            if x.id in s.g: s.e(f'pushFromFWp {s.g[x.id]}'); return 'i'
            if x.id in s.fns and x.id not in s.vars: s.e(f'pushImm {x.id}'); return 'i'
            o,t=s.vars[x.id]; s.e(('pushFromPSp ' if t=='v' else 'pushFromFSp ')+str(o)); return t
        if isinstance(x,ast.UnaryOp):
            if isinstance(x.op,ast.USub):
                if isinstance(x.operand,ast.Constant): return s.x(ast.Constant(-x.operand.value))
                t=s.x(x.operand); s.e('negf' if t=='f' else 'neg'); return t
            assert isinstance(x.op,ast.Not) and s.x(x.operand)=='i'; s.e('eqz'); return 'i'
        if isinstance(x,ast.BinOp):
            a=s.x(x.left); b=s.x(x.right); assert a==b and a in 'if',(s.name,ast.unparse(x),a,b)
            s.e({ast.Add:'add',ast.Sub:'sub',ast.Mult:'mul',ast.Div:'div'}[type(x.op)]+('f' if a=='f' else '')); return a
        if isinstance(x,ast.Compare):
            o=type(x.ops[0]); l,r=x.left,x.comparators[0]
            if o is ast.Gt and s.peek(l)=='i': l,r,o=r,l,ast.Lt   # there is no integer "> 0" test in use
            a=s.x(l); b=s.x(r); assert a==b and a in 'if',(s.name,ast.unparse(x),a,b)
            s.e('subf' if a=='f' else 'sub')
            s.e(({ast.Lt:'infzf',ast.Gt:'supzf',ast.LtE:'infoezf',ast.GtE:'supoezf'} if a=='f' else {ast.Lt:'msb',ast.GtE:'msbi',ast.LtE:'info',ast.Eq:'eqz',ast.NotEq:'neqz'})[o]); return 'i'
        if isinstance(x,ast.Subscript):   # p[off] int, p[off,f] float, p[off,v] vector (pointer into the block)
            k=x.slice; t='i'
            if isinstance(k,ast.Tuple): t=k.elts[1].id; k=k.elts[0]
            s.x(x.value)
            if t=='v':
                if k.value: s.e(f'pushImm {k.value}','add')
            else: s.e(f'fetchValue {k.value}')
            return t
        assert isinstance(x,ast.Call),ast.dump(x); n=x.func.id
        if n=='yield_': s.e('halt'); return None
        if n=='itof': assert s.x(x.args[0])=='i'; s.e('citf'); return 'f'
        if n=='ftoi': assert s.x(x.args[0])=='f'; s.e('cfti'); return 'i'
        if n=='vec':
            o=s.alloc('v')
            for i,a in enumerate(x.args): assert s.x(a)=='f'; s.e(f'popToSp {o+4*i}')
            s.e(f'pushFromPSp {o}'); return 'v'
        if n in('sin','cos'): assert s.x(x.args[0])=='f'; s.e(n); return 'f'
        ts=[s.x(a) for a in x.args]
        if n in SYS: g,i,r=SYS[n]; s.e(f'syscall {g}, {i}')
        else:
            a,r=s.fns.get(n) or s.ext[n]; want=[t for _,t in a] if n in s.fns else a
            assert ts==want,(s.name,n,ts,want); s.e(f'gosub {s.A}, {n}')
        if r=='v' and not stm: o=s.alloc('v'); s.e(f'memcpyToSp 16, {o}',f'pushFromPSp {o}')
        return r
