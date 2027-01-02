"""Steady dark portal: the effect of F_CZ240 (KH2SephirothAS, in turn KH2's Absent Silhouette) with its swirling smoke kept and the wing replaced by a dark oval.
build(src .a.us, folder for the six HD textures) -> PAX bytes"""
import struct,sys,os
import numpy as np
from PIL import Image
sys.path.insert(0,'/tmp/w')
from bl import bar
u=lambda d,o,f='I':struct.unpack_from('<'+f,d,o)
W,H,SCALE=100,156,.8           # half width and height of the oval, before the scale of the whole effect
def noise(h,w,seed,octs=(4,8,16,32)):
    r=np.random.default_rng(seed); o=np.zeros((h,w))
    for k,n in enumerate(octs): o+=np.array(Image.fromarray((r.random((n,n))*255).astype('u1')).resize((w,h),Image.BICUBIC),float)/255*.55**k
    return (o-o.min())/(o.max()-o.min())
def dds(p,a):
    a=np.clip(a,0,255).astype('u1'); h,w=a.shape[:2]; hd=struct.pack('<4s7I44x',b'DDS ',124,0x100f,h,w,w*4,0,1)+struct.pack('<2I4s5I',32,0x41,b'\0'*4,32,0xff0000,0xff00,0xff,0xff000000)+struct.pack('<5I',0x1000,0,0,0,0)
    assert len(hd)==128; open(p,'wb').write(hd+a[...,[2,1,0,3]].tobytes())
def disc(n):
    y,x=np.mgrid[0:n,0:n]; x=(x+.5)/n*2-1; y=(y+.5)/n*2-1; return np.hypot(x,y),np.arctan2(y,x)
sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def paint(o):
    n=512; r,t=disc(n); N=noise(n,n,3); e=r+(N-.5)*.16
    sw=.5+.5*np.sin(3*t+9*np.log(r+.12)+4*N); k=sm(.15,.85,r)*(.35+.65*sw)          # spiral, almost black in the middle
    lo,hi=np.array([7,3,14.]),np.array([86,40,140.]); c=lo+(hi-lo)*k[...,None]
    dds(o+'-0.dds',np.dstack([c,255*(1-sm(.74,.97,e))]))
    g=np.exp(-((e-.80)/.085)**2)*(.45+.55*noise(n,n,5)); dds(o+'-1.dds',np.dstack([np.full((n,n,3),255.),150*g*(1-sm(.9,1,r))]))
    m=128; r,t=disc(m); p=np.exp(-(r/.5)**2)*(.6+.4*noise(m,m,9,(4,8)))*(1-sm(.8,1,r)); f=np.zeros((m,2*m,4)); f[:,:m,:3]=np.array([52,22,88.]); f[:,:m,3]=230*p; dds(o+'-4.dds',f)     # the feathers become puffs of smoke
def build(src,S,o):
    c=bytearray([c for t,d,n,c in bar(open(src,'rb').read()) if t==18][0]); D=u(c,12)[0]; b=D+u(c,D+16)[0]; r=b+4; L=[]
    for k in range(5): n=u(c,r)[0]; L.append([b+v for v in u(c,r+4,f'{n}I')]); r+=4+4*n
    assert [len(l) for l in L]==[1,6,4,2,0]
    for s,a in((1,(W,H)),(2,(W*1.06,H*1.05))):       # four corners in 1/16, then the two corners of the texture
        q=L[2][s]+96; struct.pack_into('<8h',c,q-16,*[int(round(v*16)) for v in(-a[0],-a[1],a[0],-a[1],-a[0],a[1],a[0],a[1])]); struct.pack_into('<4h',c,q,8,8,4088,4088)     # texture corners: 4096 is the whole canvas, whatever its size
    m=L[3][1]; assert u(c,m+0x26,'H')[0]==0x48 or c[m:m+48].count(b'\x48')==1; i=c.index(b'\x48',m,m+48); c[i]=0x44      # smoke that lit up the room: now it covers
    B=L[0][0]+0x110; el=u(c,B+12)[0]; P={}
    for n,h in enumerate(u(c,B+el+4,f'{u(c,B+el)[0]}I')):
        for j in range(u(c,B+h+0x26,'h')[0]):
            pid,ps,ec,pp,uv=u(c,B+h+0x28+16*j,'IHHII'); P[n,pid]=B+pp
        if n==0: struct.pack_into('<I',c,B+h+16,0x7fffffff)     # the white spot behind the wing
    col=lambda n,R,G,Bl: struct.pack_into('<3H',c,P[n,43]+4,R<<7,G<<7,Bl<<7)
    col(1,70,36,110); col(2,70,36,110); col(5,96,40,150); col(6,128,128,128)
    e=16; struct.pack_into('<i',c,e+struct.calcsize('<HHBBhQIf'),-1); struct.pack_into('<3f',c,e+80-7*4,SCALE,SCALE,SCALE)
    os.makedirs(o,exist_ok=True); paint(o)
    for i in(2,3,5): open(o+f'-{i}.dds','wb').write(open(S+f'-{i}.dds','rb').read())
    return bytes(c)
