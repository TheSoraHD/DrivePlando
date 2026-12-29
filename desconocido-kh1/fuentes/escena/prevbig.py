import sys,json,base64,math,numpy as np; sys.path.insert(0,'/home/user/kh1boss/room'); sys.path.insert(0,'/home/user/kh1boss/scene')
from render import loadmap,render; from PIL import Image,ImageDraw; import build as B, multiprocessing as mp
R=B.K+'room14/'; room,_=loadmap(R+'room.map',None); texs=[np.asarray(Image.open(R+'hd/%03d.png'%int(i)).convert('RGBA')) for i in open(R+'order.txt').read().split()]
J=json.load(open(B.K+'conv/in.json')); M=dict(np.load('/tmp/w/mesh.npz')); Z=dict(np.load(B.K+'scene/poses.npz')); nt=len(texs)
for t in J['textures']:
    pal=np.frombuffer(base64.b64decode(t['pal']),np.uint8).reshape(-1,4).copy(); pal[:,3]=np.clip(pal[:,3].astype(int)*2,0,255); texs.append(pal[np.frombuffer(base64.b64decode(t['idx']),np.uint8)].reshape(t['h'],t['w'],4))
texs.append(np.full((1,1,4),(200,60,60,255),np.uint8))
def place(p,x,rot):
    th=math.radians(rot); f=np.array([math.sin(th),0,-math.cos(th)]); r=np.array([-f[2]*-1,0,f[0]*-1]); r=np.cross([0,1,0],f)
    return np.array([x,0,2.])+p[:,[0]]*r+p[:,[1]]*np.array([0,1,0])+p[:,[2]]*f
S={'1':B.S1,'2':B.S2}[sys.argv.pop(1)]
def at(L,t):
    c=[q for q in L if q[0]<=t]; return c[-1] if c else None
def boss(t):
    c=[m for m in S.B if m[0]<=t]
    if not c: return []
    f0,k,l,ms,ls,le,_=c[-1]; u=ms+t-f0
    if ls>=0 and u>le: u=ls+(u-ls)%(le-ls)
    n='EEX9%04dE'%k; ts=Z['t_'+n]/2; i=int(np.abs(ts-min(u,ts[-1])).argmin()); W=Z['W_'+n][i]
    p=np.einsum('ni,nij->nj',M['vp'],W[M['vb']])[:,:3]
    al=at(S.alpha,t); 
    if al and al[1 if t<al[0]+al[3] else 2]<30 and al[2]<30: return []
    ps=at(S.bpos,t); mv=at(S.bmove,t)
    if mv and (not ps or mv[0]>=ps[0]): g=min(t-mv[0],mv[1])/mv[1]; x=mv[2]+(mv[4]-mv[2])*g; r=mv[6]
    else: x,r=ps[1],ps[3]
    p=place(p,x,r); uv=M['uv']
    return [(nt+int(tx),0,[(p[v],uv[v],(150,150,150,128)) for v in tr]) for tr,tx in zip(M['tri'],M['tex'])]
import hmesh as smesh; SP=dict(np.load(B.K+'scene/hposes.npz'))
for q,(w,h) in enumerate(((256,256),(256,128),(256,128),(256,256),(128,128))):
    pal=np.fromfile(f'/tmp/w/st{q}.pal',np.uint8).reshape(-1,4).copy(); pal[:,3]=np.clip(pal[:,3].astype(int)*2,0,255); texs.append(pal[np.fromfile(f'/tmp/w/st{q}.idx',np.uint8)].reshape(h,w,4))
ns=len(texs)-5
def sora(t):
    f0,x,z,r,mo,loop,st,_=at(S.sora,t); x,z,r=at([q for q in S.sora if q[1] is not None],t)[1:4]; al=at(S.salpha,t)
    if al and al[2]<30: return []
    u=st+t-f0; W=SP['W_'+mo[:-1]+'C']
    if loop and u>=loop[1]: u=loop[0]+(u-loop[0])%(loop[1]-loop[0])
    P=place(smesh.skin(W[min(u,len(W)-1)]),x,r)+np.array([0,0,z]); uv=smesh.UV/4096
    return [(ns+int(smesh.TX[i]),0,[(P[3*i+j],uv[3*i+j],(130,130,130,128)) for j in range(3)]) for i in range(smesh.n)]
def one(t):
    st,e,k,sp,o0,cards=[q for q in S.shots if q[0]<=t][-1]; g=lambda p:(p[0],-p[1],B.Z0-p[2]); T=[]
    if cards:
        u=t-st
        for n,c in cards:
            if u<n: break
            u-=n
        eye,at_=[(q[0],q[1],q[2]+B.Z0) for q in B.V.camera(c)]; fv=41.
        T=[x for x in room if abs(x[2][0][0][1]+c[1])<900 and abs(x[2][0][0][0]-c[0])<1500]
    else: eye,at_,fov=B.samp(B.cam(k),(t-st)*sp+o0); fv=B.FOV(fov); T=[x for x in room if abs(x[2][0][0][1])<15000]+boss(t)+sora(t)
    im=render(T,texs,g(eye),g(at_),1152,648,fv); d=ImageDraw.Draw(im); d.rectangle((0,0,130,12),fill=0); d.text((2,0),f't{t} cam{k} {st}-{e}',fill='white')
    for a,b,x in S.text:
        if a<=t<b: d.text((90,190),x,fill='yellow')
    fx=[]
    for ty,f,n,w in S.fx:
        if f<=t: fx=fx+[n] if ty=='on' else [q for q in fx if q!=n]
    d.text((300,0),'fx '+str(fx),fill='cyan'); return im
if __name__=='__main__':
    T=[int(x) for x in sys.argv[2:]] or [t for q in S.shots for t in ((q[0]*3+q[1])//4,(q[0]+3*q[1])//4)]
    with mp.Pool() as p: I=p.map(one,T)
    c=2; o=Image.new('RGB',(1152*c,648*((len(I)+c-1)//c))); [o.paste(q,(i%c*1152,i//c*648)) for i,q in enumerate(I)]; o.save(sys.argv[1])
