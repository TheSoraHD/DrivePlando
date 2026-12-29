"""KH1 event motions of the Unknown (xa_ex_3018.mset, pc13_o041.evm slot 5) -> in.json motions for conv; speed baked in."""
import sys,json,struct,ast; sys.path.insert(0,'/tmp/w'); sys.path.insert(0,'/home/user/gaithern/kh1-evdl-tools/anim')
import numpy as np, kh1_mset, kh1_pose as P, multiprocessing as mp
K='/home/user/kh1boss/'
src=open('/tmp/w/exp3.py').read(); ns={}
pre=src[src.index('def eul'):src.index('bind=[]')]   # eul, local, cont, rdp
model=P.read_model_from_data(open(K+'xa_ex_3010.mdls','rb').read()); M=np.load('/tmp/w/mesh.npz')
par0=[p if p<1023 else -1 for p in M['par']]; RZ=np.diag([1.,-1,-1,1])
A=open('/tmp/w/kh1c/xa_ex_3018.mset','rb').read(); AO=kh1_mset.motion_table_offsets(A)
e=open('/tmp/w/kh1/pc13_o041.evm','rb').read(); o=struct.unpack_from('<6I',e,8); B=e[o[5]:]; BO=kh1_mset.motion_table_offsets(B)
# name, data, offset, speed
L=[('EEX90001E',A,AO[0],1.),('EEX90002E',A,AO[1],1.),('EEX90003E',A,AO[2],1.),('EEX90004E',A,AO[3],.7),('EEX90005E',A,AO[4],1.),('EEX90006E',A,AO[5],.5),('EEX90007E',A,AO[6],1.),
   ('EEX90011E',B,BO[1],1.),('EEX90012E',B,BO[2],1.),('EEX90013E',B,BO[3],1.)]
def one(k):
    n,d,of,sp=L[k]; mo=kh1_mset.read_motion(d,of); ts=list(range(0,mo['frames'],2))+[mo['frames']]; ts=sorted(set(ts)); W=[];R=[]
    for t in ts:
        r=P.pose_from_data(model,mo,float(t),floor_height=None); W.append(r['world_matrices']); R.append(r['root_position'])
    return n,[t/sp for t in ts],np.array(W).reshape(len(ts),-1,4,4),np.array(R)
if __name__=='__main__':
    ns=dict(np=np,par=[-1]+[p+1 for p in par0]); exec(pre,ns); par=ns['par']; mot=[]
    with mp.Pool() as p: RR=p.map(one,range(len(L)),chunksize=1)
    np.savez(K+'scene/poses.npz',**{f'{k}_{n}':v for n,t,W,rp in RR for k,v in(('W',W@RZ),('t',np.array(t)),('r',rp))})
    for n,t,W,rp in RR:
        t=np.array(t); rk=np.stack([rp[:,0],-rp[:,1],-rp[:,2]],1); W=W@RZ
        T0=np.tile(np.eye(4),(len(W),1,1)); T0[:,3,:3]=rk; W=np.concatenate([T0[:,None],W],1); s,e_,tr=ns['local'](W); pose=[];cur=[]
        for b in range(len(par)):
            E=ns['cont'](e_[:,b])
            for ch,(v,tol) in enumerate([(s[:,b,0],8e-3),(s[:,b,1],8e-3),(s[:,b,2],8e-3),(E[:,0],7e-3),(E[:,1],7e-3),(E[:,2],7e-3),(tr[:,b,0],.2),(tr[:,b,1],.2),(tr[:,b,2],.2)]):
                if np.ptp(v)<=tol: pose.append([b,ch,float(v[0])])
                else: k=ns['rdp'](t,v,tol); assert len(k)<256; cur.append([b,ch,[[float(t[q]),float(v[q])] for q in k]])
        p=np.einsum('ni,tnij->tnj',M['vp'],W[:,M['vb']+1])[...,:3]; r0=[[c for c,x in enumerate(cur) if x[0]==0 and x[1]==k] for k in(6,7,8)]
        mot.append(dict(name=n,ret=0,root=[q[0] if q else -1 for q in r0],rend=[float(q) for q in rk[-1]],frames=int(round(t[-1])),pose=pose,curves=cur,lo=p.min((0,1)).tolist(),hi=p.max((0,1)).tolist()))
        print(n,'frames30',t[-1]/2,'keys',sum(len(c[2]) for c in cur),'root',rk[0].round(),rk[-1].round(),'lo',p.min((0,1)).round(),'hi',p.max((0,1)).round())
    json.dump(dict(nb=len(par),motions=mot),open(K+'scene/mot.json','w'))
