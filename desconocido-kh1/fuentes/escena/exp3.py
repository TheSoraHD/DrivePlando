# bones, mesh, textures -> flat binary for the C# writer; motions -> reduced linear keys
import sys,json,struct,base64; sys.path.insert(0,'/tmp/w'); sys.path.insert(0,'/home/user/gaithern/kh1-evdl-tools/anim')
import numpy as np, kh1_mesh, kh1_pose as P
K='/home/user/kh1boss/'; OUT=K+'conv/'
data=open(K+'xa_ex_3010.mdls','rb').read(); model=P.read_model_from_data(data)
Z=np.load('/tmp/w/poses.npz'); M=np.load('/tmp/w/mesh.npz'); par=[p if p<1023 else -1 for p in M['par']]
def eul(R):  # R: ...,3,3 row-vector, R=Rx*Ry*Rz
    y=np.arcsin(np.clip(-R[...,0,2],-1,1)); c=np.abs(np.cos(y))>1e-5
    x=np.where(c,np.arctan2(R[...,1,2],R[...,2,2]),0); z=np.where(c,np.arctan2(R[...,0,1],R[...,0,0]),np.arctan2(-R[...,1,0],R[...,1,1]))
    return np.stack([x,y,z],-1)
def local(W):
    L=W.copy()
    for b,p in enumerate(par):
        if p>=0: L[...,b,:,:]=W[...,b,:,:]@np.linalg.inv(W[...,p,:,:])
    s=np.linalg.norm(L[...,:3,:3],axis=-1); return s,eul(L[...,:3,:3]/s[...,None]),L[...,3,:3]
def cont(E):  # E: t,3 : pick the closest equivalent euler triple each frame
    E=E.copy()
    for t in range(1,len(E)):
        a=E[t]; b=np.array([a[0]+np.pi,np.pi-a[1],a[2]+np.pi]); best=None
        for c in (a,b):
            c=c+2*np.pi*np.round((E[t-1]-c)/(2*np.pi)); d=np.abs(c-E[t-1]).sum()
            if best is None or d<best[0]: best=(d,c)
        E[t]=best[1]
    return E
def rdp(t,v,tol):
    keep={0,len(v)-1}; st=[(0,len(v)-1)]
    while st:
        a,b=st.pop()
        if b-a<2: continue
        i=np.arange(a+1,b); e=np.abs(v[i]-(v[a]+(v[b]-v[a])*(t[i]-t[a])/(t[b]-t[a]))); k=e.argmax()
        if e[k]>tol: k=a+1+k; keep.add(k); st+=[(a,k),(k,b)]
    return sorted(keep)
bind=[]
for j,p in zip(model['joints'],par): bind.append([p]+j['scale']+j['rotation']+j['translation'])
dic=json.load(open(K+'conv/dict.json'))
mot=[]; tot=0
RZ=np.diag([1.,-1,-1,1]); import exp as X
par=[-1]+[p+1 for p in par]
bind=[[-1,1,1,1,0,0,0,0,0,0]]+[[p]+b[1:] for p,b in zip(par[1:],bind)]
LOOP={0:0,1:0,2:None,11:0,24:0,31:0}
for i in range(33):
    W=Z[f'W{i}']; t=Z[f't{i}'].astype(float); rp=np.array(X.one(i)[3]); rk=np.stack([rp[:,0],-rp[:,1],-rp[:,2]],1)
    W=W@RZ; T0=np.tile(np.eye(4),(len(W),1,1)); T0[:,3,:3]=rk; W=np.concatenate([T0[:,None],W],1)
    s,e,tr=local(W); pose=[];cur=[]
    for b in range(len(par)):
        E=cont(e[:,b]); 
        for ch,(v,tol) in enumerate([(s[:,b,0],8e-3),(s[:,b,1],8e-3),(s[:,b,2],8e-3),(E[:,0],9e-3),(E[:,1],9e-3),(E[:,2],9e-3),(tr[:,b,0],.2),(tr[:,b,1],.2),(tr[:,b,2],.2)]):
            if np.ptp(v)<=tol: pose.append([b,ch,float(v[0])])
            else:
                k=rdp(t,v,tol); assert len(k)<256; cur.append([b,ch,[[float(t[q]),float(v[q])] for q in k]]); tot+=len(k)
    p=np.einsum('ni,tnij->tnj',M['vp'],W[:,M['vb']+1])[...,:3]
    r0=[ [ch for ch,c in enumerate(cur) if c[0]==0 and c[1]==k] for k in (6,7,8)]
    np.save(f'/tmp/w/ref{i}.npy',p[[0,len(p)//3,len(p)-1]].astype(np.float32))
    mot.append(dict(chk=[float(t[q]) for q in (0,len(p)//3,len(p)-1)],ret=0 if LOOP.get(i) is not None else int(t[-1]),root=[q[0] if q else -1 for q in r0],rend=[float(q) for q in rk[-1]],anim=i,frames=int(t[-1]),ids=[int(a) for a,x in dic.items() if x==i and int(a)<264],pose=pose,curves=cur,lo=p.min((0,1)).tolist(),hi=p.max((0,1)).tolist()))
    print(i,len(cur),sum(len(c[2]) for c in cur),'scale',s.min().round(3),s.max().round(3))
tx=[]
for x in kh1_mesh.read_textures(data):
    r=np.frombuffer(kh1_mesh.texture_rgba(data,x),np.uint8).reshape(-1,4); u,ix=np.unique(r,axis=0,return_inverse=True); assert len(u)<=256
    pal=np.zeros((256,4),np.uint8); pal[:len(u)]=u
    tx.append(dict(w=x['width'],h=x['height'],idx=base64.b64encode(ix.astype(np.uint8).tobytes()).decode(),pal=base64.b64encode(pal.tobytes()).decode(),amin=int(r[:,3].min())))
json.dump(dict(bones=[[int(b[0])]+[float(q) for q in b[1:]] for b in bind],vb=(M['vb']+1).tolist(),vp=M['vp'][:,:3].tolist(),uv=M['uv'].tolist(),tri=M['tri'].tolist(),tex=M['tex'].tolist(),textures=tx,motions=mot),open(OUT+'in.json','w'))
print('keys',tot,'alpha',[a['amin'] for a in tx],'uv',M['uv'].min(0),M['uv'].max(0))
