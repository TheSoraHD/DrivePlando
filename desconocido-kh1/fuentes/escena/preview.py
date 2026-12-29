import sys,json,base64,math,numpy as np; sys.path.insert(0,'/home/user/kh1boss/room'); sys.path.insert(0,'/home/user/kh1boss/scene')
from render import loadmap,render; from PIL import Image,ImageDraw; import build as B, multiprocessing as mp
R=B.K+'room/'; room,_=loadmap(R+'room.map',None); texs=[np.asarray(Image.open(R+'hd/%03d.png'%int(i)).convert('RGBA')) for i in open(R+'order.txt').read().split()]
J=json.load(open(B.K+'conv/in.json')); M=dict(np.load('/tmp/w/mesh.npz')); Z=dict(np.load(B.K+'scene/poses.npz')); nt=len(texs)
for t in J['textures']:
    pal=np.frombuffer(base64.b64decode(t['pal']),np.uint8).reshape(-1,4).copy(); pal[:,3]=np.clip(pal[:,3].astype(int)*2,0,255); texs.append(pal[np.frombuffer(base64.b64decode(t['idx']),np.uint8)].reshape(t['h'],t['w'],4))
texs.append(np.full((1,1,4),(200,60,60,255),np.uint8))
def place(p,x,rot):
    th=math.radians(rot); f=np.array([math.sin(th),0,-math.cos(th)]); r=np.array([-f[2]*-1,0,f[0]*-1]); r=np.cross([0,1,0],f)
    return np.array([x,0,2.])+p[:,[0]]*r+p[:,[1]]*np.array([0,1,0])+p[:,[2]]*f
def boss(t):
    c=[m for m in B.BM if m[0]<=t]
    if not c or 150<=t<225: return []
    f0,k,l,ms,ls,le,_=c[-1]; u=ms+t-f0
    if ls>=0 and u>le: u=ls+(u-ls)%(le-ls)
    n='EEX9%04dE'%k; ts=Z['t_'+n]/2; i=int(np.abs(ts-min(u,ts[-1])).argmin()); W=Z['W_'+n][i]; rt=Z['r_'+n][i]
    p=np.einsum('ni,nij->nj',M['vp'],W[M['vb']])[:,:3]
    mv=[m for m in B.BMOVE if m[0]<=t]; ps=[q for q in B.BPOS if q[0]<=t]
    if ps: x,r=ps[-1][1:]
    else: x=mv[-1][2]-B.W*min(t-mv[-1][0],mv[-1][1]); r=-90
    p=place(p,x,r); a=128; uv=M['uv']
    return [(nt+int(tx),0,[(p[v],uv[v],(150,150,150,a)) for v in tr]) for tr,tx in zip(M['tri'],M['tex'])]
def sora(t):
    x=[s for s in B.SORA if s[0]<=t][-1][1]; o=[]
    def box(w,d,y0,y1,cx=0):
        P=np.array([(sx*w+cx,y,sz*d) for y in(y0,y1) for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))],float); P=place(P,x,-90)
        for q in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)):
            s=60+20*(q[0]%4); 
            for z in((q[0],q[1],q[2]),(q[0],q[2],q[3])): 
                for zz in (z,z[::-1]): o.append((len(texs)-1,0,[(P[i],(0,0),(s+40,s+40,s+40,128)) for i in zz]))
    box(9,9,0,75,-11); box(9,9,0,75,11); box(22,12,75,125); box(16,16,128,165); return o
def one(t):
    i=[c for c,s in enumerate(B.SHOT) if s[0]<=t][-1]; s,e,k,sp,o0=B.SHOT[i]; eye,at,fov=B.samp(B.cam(k),(t-s)*sp+o0)
    g=lambda p:(p[0],-p[1],B.Z0-p[2]); fv=2*math.degrees(math.atan(.75*math.tan(math.radians(fov/2))))
    im=render(room+boss(t)+sora(t),texs,g(eye),g(at),480,270,fv); d=ImageDraw.Draw(im); d.rectangle((0,0,130,12),fill=0); d.text((2,0),f't{t} cam{k} {s}-{e}',fill='white'); 
    for a,b,x in B.TEXT:
        if a<=t<b: d.text((90,235),x,fill='yellow')
    return im
if __name__=='__main__':
    T=[int(x) for x in sys.argv[2:]]
    with mp.Pool() as p: I=p.map(one,T)
    c=4; o=Image.new('RGB',(480*c,270*((len(I)+c-1)//c))); [o.paste(q,(i%c*480,i//c*270)) for i,q in enumerate(I)]; o.save(sys.argv[1])
