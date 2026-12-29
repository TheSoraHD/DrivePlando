import sys,io,contextlib;sys.path.insert(0,'/home/user/kh1boss/scene')
import numpy as np, m293 as A, kh1_mesh
import p100
from collections import Counter
raw=open(A.U+'193f4fff-xa_ex_7010.mdls','rb').read(); M=A.P.read_model_from_data(raw)
r=[]
for j in M['joints']: L=p100.mat(j['scale'],j['rotation'],j['translation']); r.append(L if j['parent']>=1023 else L@r[j['parent']])
W=np.array(r)
if __name__=='__main__':
    C=Counter()
    m=A.slot('o031',4)(0xcd); an=Counter(c['bone'] for c in m['channels'])
    r1=[]
    for j in A.MODEL['joints']: L=p100.mat(j['scale'],j['rotation'],j['translation']); r1.append(L if j['parent']>=1023 else L@r1[j['parent']])
    r1=np.array(r1); print('body differs',[ (a,b) for a,b in A.back.items() if np.abs(r1[b]-W[a]).max()>.05][:10])
    for i in range(len(W)):
        if i not in A.back: 
            j=M['joints'][i]; print(i,'p',j['parent'],W[i,3,:3].round(1),'ch',an.get(i,0),'r',np.round(j['rotation'],2),end=' | ')
