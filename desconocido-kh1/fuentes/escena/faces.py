import sys; A=sys.argv[2:]; OUT=sys.argv[1]; sys.argv=['x','1']
sys.path.insert(0,'/home/user/kh1boss/scene')
from preview import *
def f(a):
    n,t=a.split(':'); t=int(t); W=SP['W_EEX90'+n]; W=W[min(t,len(W)-1)]; P=smesh.skin(W); h=W[140]; uv=smesh.UV/4096
    M0=np.linalg.inv(np.array(HH[140]))@h; fw=np.array([0,0,1])@M0[:3,:3]; c=np.array([0,148,2,1])@M0; c=c[:3]; e=c+fw*62+np.array([1,0,0])@M0[:3,:3]*14
    T=[(ns+int(smesh.TX[i]),0,[(P[3*i+j],uv[3*i+j],(130,130,130,128)) for j in range(3)]) for i in range(smesh.n)]
    im=render(T,texs,tuple(e),tuple(c),300,300,34); ImageDraw.Draw(im).text((2,0),a,fill='white'); return im
import h500; HH=h500.W
if __name__=='__main__':
    with mp.Pool() as p: I=p.map(f,A)
    c=6; o=Image.new('RGB',(300*c,300*((len(I)+c-1)//c))); [o.paste(q,(i%c*300,i//c*300)) for i,q in enumerate(I)]; o.save(OUT)
