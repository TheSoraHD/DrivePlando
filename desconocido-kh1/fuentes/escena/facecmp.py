"""facecmp.py out side item... : KH1's own face (top) over ours (bottom) at the same tick; side 0 front, 1 three quarters"""
import sys; A_=sys.argv[3:]; OUT_=sys.argv[1]; SD=float(sys.argv[2]); sys.argv=['x','o','v1:0']
sys.path.insert(0,'/home/user/kh1boss/scene')
import facetest as FT
FA,FO=A_,OUT_
from facetest import *
A_,OUT_=FA,FO
import kh1_mesh as KM
raw=Q.F.raw
SL={}
def packets(d,a,end,V,T,tx):   # weighted model: each vertex starts with its number of bones; sub-packet 2 lists the slot of every weight in order
    while a<end:
        a+=16; tab=[]; late={}; here=[]
        while KM.read_u32(d,a)!=0x8000:
            k,l=KM.struct.unpack_from('<2i',d,a)
            if k==0:
                b_,sl,two=[KM.read_i32(d,a+x) for x in(4,8,12)]; a+=0x80; here.append(b_)
                if two==0: SL[sl]=b_
                else: late[256+8*(two-1)]=b_      # its matrix is loaded when the table says 256+8n
            elif k==2: tab=list(KM.struct.unpack_from(f'<{l//4-4}i',d,a+16)); a+=l
            elif k==1:
                vc,fl=KM.struct.unpack_from('<2i',d,a+8); e=a+l; a+=32; st=[]
                for _ in range(vc):
                    m=KM.read_i32(d,a+12); a+=16; inf=[]
                    for q in range(m): 
                        v_=tab.pop(0)
                        if v_>=256: SL[2]=late.get(v_,(here or [151])[-1]); v_=2
                        inf.append((SL.get(v_,(here or [151])[0]),KM.struct.unpack_from('<4f',d,a))); a+=16
                    if m>1:                       # all the parts of a vertex meet in the bind pose: that settles the doubtful slots
                        C_=[[(b2,(np.array(p2)/p2[3]@Q.KB[b2])[:3]) for b2 in set(here)|{b1}] for b1,p2 in inf]
                        r0=min(C_[0],key=lambda x:sum(min(np.linalg.norm(y[1]-x[1]) for y in c2) for c2 in C_[1:]))
                        inf=[(min(c2,key=lambda y:np.linalg.norm(y[1]-r0[1]))[0],p2) for c2,(b1,p2) in zip(C_,inf)]
                    uv=KM.struct.unpack_from('<2f',d,a); a+=16; st.append(len(V)); V.append(dict(inf=inf,uv=uv))
                    if len(st)>=3: T.append(dict(vertices=st[-3:],texture=tx))
                assert a==e,(hex(a),hex(e))
            else: print('mesh texture',tx,'stopped at',hex(a),'of',hex(end)); return
        a+=32
KM.read_packets=packets
KV,KT=KM.read_geometry(raw); ki,kb,kp=map(np.array,zip(*[(i,b_,p_) for i,v in enumerate(KV) for b_,p_ in v['inf']])); ku=np.array([v['uv'] for v in KV])
TK=len(texs)
for t in KM.read_textures(raw): texs.append(np.frombuffer(KM.texture_rgba(raw,t),'u1').reshape(t['height'],t['width'],4))
def cam(y): 
    a=SD; return np.array([60*np.sin(a),0,60*np.cos(a)])
def h(a):
    n,t=a.split(':'); t=int(t); m,K_=Q.S.L[n]; f=Q.FACE[n]; u=np.interp(t,[x[0] for x in K_],[x[1] for x in K_])*2; X=Q.U(f[0](f[1]),u)
    P=np.zeros((len(KV),3)); np.add.at(P,ki,np.einsum('ni,nij->nj',kp,X[kb])[:,:3]); c=np.array([0,125.5,2])
    T=[(TK+x['texture'],0,[(P[v],ku[v],(130,130,130,128)) for v in vs]) for x in KT for vs in(x['vertices'],x['vertices'][::-1])]
    i1=render(T,texs,tuple(c+cam(0)),tuple(c),480,480,18)
    W=ours(n,t); P=smesh.skin(W); uv=smesh.UV/4096; c=np.array([0,143.5,2])
    T=[(ns+int(smesh.TX[i]),0,[(P[3*i+j],uv[3*i+j],(130,130,130,128)) for j in range(3)]) for i in range(smesh.n)]
    i2=render(T,texs,tuple(c+cam(0)),tuple(c),480,480,18); o=Image.new('RGB',(480,960)); o.paste(i1,(0,0)); o.paste(i2,(0,480)); ImageDraw.Draw(o).text((2,0),a,fill='red'); return o
if __name__=='__main__':
    print(type(texs[0]),getattr(texs[0],'shape',None),ku.min(0),ku.max(0),Q.KB[151][3])
    with mp.Pool() as p: I=p.map(h,A_)
    o=Image.new('RGB',(480*len(I),960)); [o.paste(q,(i*480,0)) for i,q in enumerate(I)]; o.save(OUT_)
