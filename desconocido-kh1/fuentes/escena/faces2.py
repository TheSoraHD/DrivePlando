"""faces2.py out item...  item = 104C:60 (ours) or v3:100 (KH2's own EEX09103A at tick 100): the face alone, front view, head removed from the movement"""
import sys; A=sys.argv[2:]; OUT=sys.argv[1]; sys.argv=['x','1']
sys.path.insert(0,'/home/user/kh1boss/scene')
from preview import *
import h500,p100
HB=np.array(h500.W); HP=h500.par; HL=[np.array(h500.B[i][1])[[0,1,2,4,5,6,8,9,10]] for i in range(284)]
def van(k,t):
    J=json.load(open(f'/tmp/w/van/EEX0910{k}A.anb.json')); L=np.array(HL)
    for b,c,v in J['Pose']:
        if 142<=b<198: L[b,c]=v
    for b,c,q in J['Fwd']:
        if 142<=b<198: L[b,c]=np.interp(t,[x[0] for x in q],[x[1] for x in q])
    W=HB.copy()
    for b in range(142,198): W[b]=p100.mat(L[b,:3],L[b,3:6],L[b,6:])@W[HP[b]]
    return W
def f(a):
    n,t=a.split(':'); t=int(t)
    if n[0]=='v': W=van(n[1],t)
    else: W=SP['W_EEX90'+n]; W=W[min(t,len(W)-1)]; W=W@np.linalg.inv(np.linalg.inv(HB[140])@W[140])
    P=smesh.skin(W); uv=smesh.UV/4096; c=np.array([0,143.5,2]); e=c+np.array([6,0,60])
    T=[(ns+int(smesh.TX[i]),0,[(P[3*i+j],uv[3*i+j],(130,130,130,128)) for j in range(3)]) for i in range(smesh.n)]
    im=render(T,texs,tuple(e),tuple(c),480,480,18); ImageDraw.Draw(im).text((2,0),a,fill='black'); return im
if __name__=='__main__':
    with mp.Pool() as p: I=p.map(f,A)
    c=4; o=Image.new('RGB',(480*c,480*((len(I)+c-1)//c))); [o.paste(q,(i%c*480,i//c*480)) for i,q in enumerate(I)]; o.save(OUT)
