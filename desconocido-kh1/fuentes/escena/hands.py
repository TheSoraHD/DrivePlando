"""hands.py out motion:tick:side:view... : close-up of a hand; k1 as motion prefix = KH1's own mesh (kNAME)"""
import sys; A_=sys.argv[2:]; OUT_=sys.argv[1]; sys.argv=['x','1']
sys.path.insert(0,'/home/user/kh1boss/scene')
from preview import *
import sora as S
F1=[t for t in S._]if hasattr(S,'_') else S.kh1_mesh.read_geometry(open(S.A.U+'d09611b6-xa_ex_0010.mdls','rb').read())[1]
def g(a):
    n,t,sd,vw=a.split(':'); t=int(t); k1=n[0]=='k'; n=n.lstrip('k'); R=sd=='R'
    if k1:
        m,K_=S.L[n]; u=np.interp(t,[x[0] for x in K_],[x[1] for x in K_])*2; W=S.A.pose(m,u)[0]@S.RZ; P=np.einsum('ni,nij->nj',S.vp,W[S.vb])[:,:3]; h=W[90+0 if not R else 90]; h=W[HK[sd]]; tri=np.array([[q for q in (x['vertices'] if isinstance(x,dict) else x)][:3] for x in F1])
        T=[(len(texs)-1,0,[(P[v],(0,0),(sh,sh,sh,128)) for v in tr]) for tr in tri for sh in [int(60+120*abs(nrm(P[tr])))]]
    else:
        m,K_=S.L[n]; u=np.interp(t,[x[0] for x in K_],[x[1] for x in K_])*2; O=S.retarget(m,u)[0]; import h500; W=np.array(h500.W); W[:142]=O[:142]; W[198:]=O[142:]; P=smesh.skin(W); h=W[234 if R else 86]; uv=smesh.UV/4096
        T=[(ns+int(smesh.TX[i]),0,[(P[3*i+j],uv[3*i+j],(130,130,130,128)) for j in range(3)]) for i in range(smesh.n)]
    c=h[3,:3]; d={'a':[1,0,0],'b':[0,1,0],'c':[0,0,1],'d':[-1,0,0],'e':[0,-1,0],'f':[0,0,-1]}[vw]; d=np.array(d)@(h[:3,:3]/np.linalg.norm(h[:3,:3],axis=1)[:,None]); X=(np.array([1,0,0])@h[:3,:3]); c=c+X/np.linalg.norm(X)*5*1
    im=render(T,texs,tuple(c+d*60+np.array([.1,.2,.1])),tuple(c),320,320,24); ImageDraw.Draw(im).text((2,0),a,fill='black'); return im
def nrm(p): v=np.cross(p[1]-p[0],p[2]-p[0]); return (v/(np.linalg.norm(v)+1e-9))@np.array([.5,.7,.5])
HK={'R':None,'L':None}
if __name__=='__main__':
    B1=S.B1
    for s_,x in(('R',1),('L',-1)): pass
    print(type(F1),F1[:1]); src=S.src; HK['R']=src[178]; HK['L']=src[86]; print(HK)
    I=[g(a) for a in A_]
    c=6; o=Image.new('RGB',(320*c,320*((len(I)+c-1)//c))); [o.paste(q,(i%c*320,i//c*320)) for i,q in enumerate(I)]; o.save(OUT_)
