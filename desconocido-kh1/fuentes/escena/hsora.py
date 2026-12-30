"""Sora's scene motions for KH2's detailed model (H_EX500, 284 bones). Body: sora.py's result (bones 0-141 are the same, 142-227 of P_EX100 are 198-283).
Face: KH1's own face curves (408-bone model xa_ex_7010). Each face bone takes the movement of its KH1 partner relative to the head; the eyelids go between
KH2's own open and closed shapes (EEX09101A) by how far KH1's have closed. Shots that KH1 plays with the simple model have no face curves: calm face, with blinks."""
import sys,io,json,contextlib; sys.path.insert(0,'/home/user/kh1boss/scene')
import numpy as np, multiprocessing as mp, m293 as A
with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()): import sora as S, f7010 as F, h500 as H, hmesh, p100
N=284; HB=np.array(H.W); HP=H.par; KB=F.W; RZ=S.RZ
HL=np.array([p100.mat(H.B[i][1][0:3],H.B[i][1][4:7],H.B[i][1][8:11]) for i in range(N)])
q=A.slot('o031',0); h=A.slot('o031',4); g=A.slot('o041',4)
FACE={'103C':(h,0xca),'104C':(h,0xca),'105C':(h,0xcb),'106C':(h,0xcc),'107C':(h,0xcd),'108C':(h,0xce),'109C':(h,0xcf),'110C':(h,0xcf),'111C':(h,0xd0),
 '122C':(g,0xca),'126C':(g,0xcd),'127C':(g,0xce),'128C':(g,0xcf),'129C':(g,0xd0)}
# KH2 bone: KH1 partners (averaged)
M={144:[198],145:[199],146:[200,201],148:[203],149:[204],150:[205,206],185:[207],152:[160,161],153:[162,163],155:[165,166],156:[167,168],
 158:[291],160:[306],162:[308],164:[296],166:[302],184:[220],190:[210,211],191:[212,298],192:[212,298],194:[215,216],195:[217,304],196:[217,304],182:[152],187:[155]}
LIPS={160,162,164,166,184,190,191,192,194,195,196}; MOUTH=LIPS|{158,144,145,146,148,149,150,185}   # measured from KH1's calm face; its frown is what KH2's rest pose already has
nz=lambda M_:M_/np.linalg.norm(M_,axis=-1,keepdims=True)
def U(m,t):   # KH1 pose with the head's own movement taken out
    W=np.array(A.P.pose_from_data(F.M,m,float(t),floor_height=None)['world_matrices']).reshape(-1,4,4)@RZ
    return W@np.linalg.inv(np.linalg.inv(KB[151])@W[151])
TEETH=[167,197]; TR=.8; ROT=.5; EYE=(.55,.75,.75)   # size of the lips' movement and turn; KH1's eyes turn more than KH2's lids allow (vanilla: 0.26 up, 0.36 aside)
ARCH={184:(0,.42,0),190:(0,.40,0),194:(0,.40,0),191:(0,-.38,-.05),192:(0,-.38,-.05),195:(0,-.38,-.05),196:(0,-.38,-.05)}   # KH1's open mouth is an arch: upper lip high and flat, corners low
def gap(X): return float(np.clip(((X[220][3,1]-X[308][3,1])-(CALM[220][3,1]-CALM[308][3,1]))/1.1,0,1))   # how open KH1's mouth is
CALM=U(h(0xcf),0)         # KH1's closed, resting mouth: that is what KH2's bind pose has
V=json.load(open('/tmp/w/van/EEX09101A.anb.json')); LID=[169,170,171,172,173,174,176,177,178,179,180,181]
OPEN={}; SHUT={}
for b,c,v in V['Pose']:
    if b in LID: OPEN[b,c]=SHUT[b,c]=v
kk=[k for b,c,k in V['Fwd'] if (b,c)==(170,7)][0]; tb=min(kk,key=lambda x:x[1])[0]
for b,c,k in V['Fwd']:
    if b in LID: t=[x[0] for x in k]; v=[x[1] for x in k]; OPEN[b,c]=v[0]; SHUT[b,c]=float(np.interp(tb,t,v))
def base(b,c): return H.B[b][1][[0,1,2,4,5,6,8,9,10][c]]
def lid(b,c,k):
    o=OPEN.get((b,c),base(b,c)); s=SHUT.get((b,c),base(b,c)); return o+(s-o)*k
TL={}
for t_ in TEETH:
    v_=[base(t_,c) for c in range(9)]
    for b,c,x in V['Pose']:
        if b==t_: v_[c]=x
    TL[t_]=p100.mat(v_[:3],v_[3:6],v_[6:])
def axis(R):  # small rotation -> vector and back
    a=np.array([R[1,2]-R[2,1],R[2,0]-R[0,2],R[0,1]-R[1,0]])/2; n=np.linalg.norm(a); th=np.arctan2(n,(np.trace(R)-1)/2); return a/n*th if n>1e-9 else a*0
def rodr(a):
    th=np.linalg.norm(a)
    if th<1e-9: return np.eye(3)
    x,y,z=a/th; K=np.array([[0,z,-y],[-z,0,x],[y,-x,0]]); return np.eye(3)+np.sin(th)*K+(1-np.cos(th))*K@K
def blink(t):  # 0 open, 1 shut: one blink of 8 ticks (30 a second) from tick t on
    return np.interp(t,[0,2,4,8],[0,1,1,0],left=0,right=0)
def lids(X): return np.array([np.clip((.22-(X[k][3,1]-KB[k][3,1]))/2.07,-.15,1) for k in(174,188)])
def face(X,W):   # W: the body's pose; returns it with KH1's expression X on
    W=np.array(W); head=np.linalg.inv(HB[140])@W[140]
    Y={}; go=gap(X)
    for b,ks in M.items():
        R0=CALM if b in MOUTH else KB
        d=np.mean([X[k][3,:3]-R0[k][3,:3] for k in ks],0); r=np.mean([axis(nz(R0[k][:3,:3]).T@nz(X[k][:3,:3])) for k in ks],0)
        if b in LIPS: d=d*TR+go*np.array(ARCH.get(b,(0,0,0))); r=r*ROT
        if b in(144,145,146,148,149,150,185): d=d*.8
        if b in(182,187): r=r*np.array(EYE)
        Z=np.eye(4); Z[:3,:3]=HB[b][:3,:3]@rodr(r); Z[3,:3]=HB[b][3,:3]+d; Y[b]=Z@head
    for b in range(142,198): W[b]=Y[b] if b in Y else (TL[b] if b in TEETH else HL[b])@W[HP[b]]   # teeth: fixed to the head and to the jaw, as KH2 does
    # clenched teeth behind open lips (KH1's bared teeth): the lower row stays just above the lower lip and the upper row comes down in front of it
    hi=np.linalg.inv(head); tip=(np.array([0,140.15,5.48,1])@np.linalg.inv(HB[167])@W[167]@hi)[1]; s_=max(0,tip-(Y[162]@hi)[3,1]-.65)*go; q_=max(0,s_-.25)*.45; s_=min(s_,.25+.1*max(0,s_-.25))
    for b,dy in((167,-s_),(197,-q_)): m_=np.eye(4); m_[3,1]=dy; W[b]=W[b]@hi@m_@head
    k=lids(X)
    for b in LID: v=[lid(b,c,k[0 if b<175 else 1]) for c in range(9)]; W[b]=p100.mat(v[:3],v[3:6],v[6:])@W[HP[b]]
    return W
def one(n):
    m,Q=S.L[n]; last=Q[-1][0]; ts=np.arange(0,last+1); u=np.interp(ts,[x[0] for x in Q],[x[1] for x in Q])*2; f=FACE.get(n); fm=f[0](f[1]) if f else None
    _,T2,W0,_=S.one(n); O=np.zeros((len(ts),N,4,4)); LK=np.zeros((len(ts),2)); prev=-1; ts_still=None; pu=None
    for i,x in enumerate(u):
        W=np.zeros((N,4,4)); W[:142]=W0[i,:142]; W[198:]=W0[i,142:]
        X=U(fm,x) if fm else None; head=np.linalg.inv(HB[140])@W[140]
        for b in range(142,198): W[b]=HL[b]@W[HP[b]]                    # rest pose of the face on the moving head
        if X is not None:
            W=face(X,W)
            LK[i]=lids(X)
        O[i]=W
    # blinks where KH1 has none to give: the simple model, and the long holds of ours
    still=np.zeros(len(ts),bool)
    if fm is None: still[:]=True
    else:
        hold=np.concatenate([[False],np.abs(np.diff(u))<.05]); still=hold
    k=np.where(still)[0]
    if len(k)>30:
        for a in range(int(k[0])+(14 if len(k)<60 else 25),int(k[-1])-8,83): LK=np.maximum(LK,np.array([blink(t-a) for t in ts])[:,None]*still[:,None])
    LV={}
    for b in LID:
        w=LK[:,0 if b<175 else 1]
        for c in range(9): LV[b,c]=lid(b,c,w)
        P=np.array([p100.mat([LV[b,c][i] for c in range(3)],[LV[b,c][i] for c in(3,4,5)],[LV[b,c][i] for c in(6,7,8)]) for i in range(len(ts))]); O[:,b]=P@O[:,HP[b]]
    return n,ts*2.,O,LV
if __name__=='__main__':
    src_=open('/home/user/kh1boss/scene/exp3.py').read(); ns=dict(np=np,par=HP); exec(src_[src_.index('def eul'):src_.index('bind=[]')],ns); mot=[]; keep={}
    with mp.Pool() as pool: RR=pool.map(one,[n for n in S.L if n!='FLOT'],chunksize=1)
    for n,t,W,LV in RR:
        keep['W_EEX90'+n]=W.astype(np.float32); s,e_,tr=ns['local'](W); pose=[];cur=[]
        for b in range(N):
            fc=142<=b<198; E=ns['cont'](e_[:,b])
            ch=[(c,s[:,b,c],.01) for c in range(3)]+[(c+3,E[:,c],6e-3 if not fc else 8e-3) for c in range(3)]+[(c+6,tr[:,b,c],.1 if b==0 else .02 if fc else .5) for c in range(3)]
            if b in LID: ch=[(c,LV[b,c],.01) for c in range(9)]
            for c,v,tol in ch:
                if not fc and c<3: assert abs(v-1).max()<1e-3,(n,b)
                if np.ptp(v)<=tol: pose.append([b,c,float(v.mean()) if c>2 or fc else 1.])
                else: k=ns['rdp'](t,v,tol); assert len(k)<256,(n,b,c,len(k)); cur.append([b,c,[[float(t[x]),float(v[x])] for x in k]])
        p=np.array([hmesh.skin(x) for x in W[::4]])
        mot.append(dict(name='EEX90'+n,ret=0,root=[-1]*3,rend=[0.]*3,frames=int(t[-1]),pose=pose,curves=cur,lo=(p.min((0,1))-20).tolist(),hi=(p.max((0,1))+20).tolist()))
        print(n,'ticks',t[-1]/2,'keys',sum(len(x[2]) for x in cur),'face',sum(len(x[2]) for x in cur if 142<=x[0]<198),'lo',p.min((0,1)).round(),'hi',p.max((0,1)).round())
    np.savez(S.K+'scene/hposes.npz',**keep); json.dump(dict(nb=N,motions=mot),open(S.K+'scene/hmot.json','w'))
