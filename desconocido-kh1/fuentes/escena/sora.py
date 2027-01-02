"""KH1's scene motions of Sora (pc13_o031/o041.evm, 293 and 408 bones) and his floating motion (xa_ex_3010.mset) -> KH2's Sora (P_EX100, 228 bones).
Both rest in the same T pose, so each KH2 bone takes the world rotation its KH1 partner has gained since that pose. Height: the lowest point of both meshes is matched."""
import sys,io,json,struct,contextlib; sys.path.insert(0,'/home/user/kh1boss/scene'); sys.path.insert(0,'/home/user/gaithern/kh1-evdl-tools/anim')
import numpy as np, multiprocessing as mp, m293 as A, kh1_mesh, kh1_mset, kh1_pose as P, smesh
with contextlib.redirect_stderr(io.StringIO()): import p100
K='/home/user/kh1boss/'; RZ=np.diag([1.,-1,-1,1])
def norm(M): return M/np.linalg.norm(M,axis=-1,keepdims=True)
B2=np.array(p100.W); par=p100.par; L2=np.array([p100.B[i][1][8:11] for i in range(228)])
r=[]
for j in A.MODEL['joints']: L=p100.mat(j['scale'],j['rotation'],j['translation']); r.append(L if j['parent']>=1023 else L@r[j['parent']])
B1=np.array(r); S=102.6/92.66
SRC={0:0,1:2,3:3,10:43,12:44,14:47,17:50,39:17,41:18,43:21,46:24,64:69,66:70,67:77,68:78,136:145,139:150,
 74:195,77:198,79:199,81:202,84:205,86:206,87:208,90:209,92:210,93:213,95:214,96:215,97:218,99:219,100:220,101:223,103:224,104:225,105:228,107:229,108:230,
 166:90,169:93,171:94,173:97,176:100,178:101,179:104,182:105,184:106,185:109,187:110,188:111,189:114,191:115,192:116,193:119,195:120,196:121,197:124,199:125,200:126}
src=[]
for b in range(228): src.append(SRC.get(b,src[par[b]] if b else 0))
V1,_=kh1_mesh.read_geometry(open(A.U+'d09611b6-xa_ex_0010.mdls','rb').read()); vb=np.array([v['bone'] for v in V1]); vp=np.array([v['position']+[1] for v in V1])
def turn(a,b):   # smallest rotation that takes direction a to direction b (row vectors)
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; k=np.array([[0,v[2],-v[1]],[-v[2],0,v[0]],[v[1],-v[0],0]]); r=np.eye(3)+k+k@k/(1+c); assert abs(a@r-b).max()<1e-9; return r
# the thumbs are the one part that does not rest alike: forward in KH1, along the fingers in KH2
C=np.tile(np.eye(3),(228,1,1))
for bs,nx,k0,k1 in(((87,88,89),(88,91),208,209),((90,91),(91,92),209,210),((92,),(91,92),210,211),((179,180,181),(180,183),104,105),((182,183),(183,184),105,106),((184,),(183,184),106,107)):
    for b in bs: C[b]=turn(B2[nx[1],3,:3]-B2[nx[0],3,:3],B1[k1,3,:3]-B1[k0,3,:3])
D0=np.transpose(norm(B1[:,:3,:3]),(0,2,1))
def retarget(m,t):
    W,root=A.pose(m,t); W=W@RZ; fl=1 if m is not FL else .45   # the float rises 230 in KH1; less here, so that Sora does not drop far when let go
    if fl<1: d=np.array([0,(W[0,3,1]-92)*(fl-1),0]) if W[0,3,1]>92 else np.zeros(3); W=W.copy(); W[:,3,:3]+=d
    root=np.array([root[0],-root[1],-root[2]]); D=D0@norm(W[:,:3,:3])
    R=np.array([norm(B2[b,:3,:3])@C[b]@D[src[b]] for b in range(228)])
    T=np.zeros((228,3)); p=W[0,3,:3]; T[0]=root+(p-root)*S; T[0,1]=p[1]*S
    for b in range(1,228): T[b]=L2[b]@R[par[b]]+T[par[b]]
    O=np.tile(np.eye(4),(228,1,1)); O[:,:3,:3]=R; O[:,3,:3]=T
    lo1=np.einsum('ni,nij->nj',vp,W[vb])[:,1].min(); lo2=smesh.skin(O)[:,1].min(); d=lo1*S-lo2; O[:,3,1]+=d
    return O,d
E3=open(K+'xa_ex_3010.mset','rb').read(); c=bytearray(E3[0x12e300-0x80:]); struct.pack_into('<2I',c,0,3,128)
FL=kh1_mset.read_motion(bytes(c),kh1_mset.motion_table_offsets(bytes(c))[0])
a=A.slot('o041',0); q=A.slot('o031',0); h=A.slot('o031',4); g=A.slot('o041',4); ref=a(0xcd); H=lambda i:A.to293(h(i),ref); G=lambda i:A.to293(g(i),ref)
lin=lambda sp,n:[(0,0.),(round(n/sp),float(n))]     # (tick, KH1 unit = 1/30 s)
L={'101C':(q(0xc9),lin(1,120)),'102C':(q(0xc8),lin(1,60)),'103C':(H(0xca),[(0,0.),(120,60.),(420,60.)]),'104C':(H(0xca),lin(1,157)),'105C':(H(0xcb),lin(1,141)),'106C':(H(0xcc),lin(1,95)),
 '107C':(H(0xcd),lin(1,75)),'108C':(H(0xce),lin(1,57)),'109C':(H(0xcf),[(0,0.),(120,60.),(160,70.),(161,0.25),(440,70.)]),'110C':(H(0xcf),lin(.5,70)),'111C':(H(0xd0),lin(1,93)),
 '121C':(a(0xc9),lin(1,36)),'122C':(G(0xca),[(0,0.),(60,60.),(200,60.)]),'123C':(a(0xcb),lin(1.3,90)),'124C':(a(0xcc),lin(.5,54)),'125C':(a(0xcc),lin(1,54)),'126C':(a(0xcd),lin(1,151)),'127C':(a(0xce),lin(1,134)),'128C':(a(0xcf),lin(1,106)),'129C':(G(0xd0),lin(1,175)),'FLOT':(FL,[(0,0.),(55,55.),(75,50.)])}
def one(n):
    m,M=L[n]; ts=np.arange(0,M[-1][0]+1); u=np.interp(ts,[x[0] for x in M],[x[1] for x in M])*2; W=[];D=[]
    for x in u: w,d=retarget(m,x); W.append(w); D.append(d)
    D=np.array(D); W=np.array(W); w=np.hanning(9)[1:-1]; w/=w.sum(); E=np.convolve(np.pad(D,3,'edge'),w,'valid'); W[:,:,3,1]+=(E-D)[:,None]   # the correction moves smoothly
    return n,ts*2.,W,E
if __name__=='__main__':
    src_=open('/tmp/w/exp3.py').read(); ns=dict(np=np,par=par); exec(src_[src_.index('def eul'):src_.index('bind=[]')],ns); mot=[]; keep={}
    with mp.Pool() as pool: RR=pool.map(one,list(L),chunksize=1)
    for n,t,W,D in RR:
        keep['W_EEX90'+n]=W.astype(np.float32); s,e_,tr=ns['local'](W); pose=[];cur=[]
        for b in range(228):
            E=ns['cont'](e_[:,b]); 
            for ch in range(3): pose.append([b,ch,1.0])
            for ch,v,tol in((3,E[:,0],6e-3),(4,E[:,1],6e-3),(5,E[:,2],6e-3),(6,tr[:,b,0],.1 if b==0 else .5),(7,tr[:,b,1],.1 if b==0 else .5),(8,tr[:,b,2],.1 if b==0 else .5)):
                if np.ptp(v)<=tol: pose.append([b,ch,float(v.mean())])
                else: k=ns['rdp'](t,v,tol); assert len(k)<256,(n,b,ch); cur.append([b,ch,[[float(t[x]),float(v[x])] for x in k]])
        assert abs(s-1).max()<1e-3
        p=np.array([smesh.skin(x) for x in W[::4]])
        mot.append(dict(name=n if n=='FLOT' else 'EEX90'+n,ret=int(t[-1]) if n=='FLOT' else 0,root=[-1]*3,rend=[0.]*3,frames=int(t[-1]),pose=pose,curves=cur,lo=(p.min((0,1))-20).tolist(),hi=(p.max((0,1))+20).tolist()))
        print(n,'ticks',t[-1]/2,'keys',sum(len(x[2]) for x in cur),'hip',W[0,0,3,:3].round(),W[-1,0,3,:3].round(),'shift',D.min().round(1),D.max().round(1),'max step',np.abs(np.diff(D)).max().round(2) if len(D)>1 else 0,'lo',p.min((0,1)).round(),'hi',p.max((0,1)).round())
    np.savez(K+'scene/sposes.npz',**keep); json.dump(dict(nb=228,motions=mot),open(K+'scene/smot.json','w'))
