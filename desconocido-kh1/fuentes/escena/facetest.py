"""facetest.py out item... : draws faces straight from hsora's rules, without making the motions"""
import sys; A_=sys.argv[2:]; OUT_=sys.argv[1]; sys.argv=['x','o','v1:0']
sys.path.insert(0,'/home/user/kh1boss/scene')
import hsora as Q
from faces2 import *
A,OUT=A_,OUT_
def ours(n,t):
    m,K_=Q.S.L[n]; f=Q.FACE[n]; u=np.interp(t,[x[0] for x in K_],[x[1] for x in K_])*2; return Q.face(Q.U(f[0](f[1]),u),HB)
def g(a):
    n,t=a.split(':'); W=van(n[1],int(t)) if n[0]=='v' else ours(n,int(t)); P=smesh.skin(W); uv=smesh.UV/4096; c=np.array([0,143.5,2]); e=c+np.array([6,0,60])
    T=[(ns+int(smesh.TX[i]),0,[(P[3*i+j],uv[3*i+j],(130,130,130,128)) for j in range(3)]) for i in range(smesh.n)]
    im=render(T,texs,tuple(e),tuple(c),480,480,18); ImageDraw.Draw(im).text((2,0),a,fill='black'); return im
if __name__=='__main__':
    with mp.Pool() as p: I=p.map(g,A)
    c=4; o=Image.new('RGB',(480*c,480*((len(I)+c-1)//c))); [o.paste(q,(i%c*480,i//c*480)) for i,q in enumerate(I)]; o.save(OUT)
