import struct,numpy as np
b=open('/tmp/w/h500.bin','rb').read(); n=struct.unpack_from('<i',b)[0]; o=4; VI=[];VP=[];VW=[];VV=[];UV=[];TX=[]
for i in range(n*3):
    t,u,v,k=struct.unpack_from('<iffi',b,o); o+=16; TX.append(t); UV.append((u,v))
    for j in range(k):
        q=struct.unpack_from('<i4f',b,o); o+=20; VI.append(i); VP.append(q[0]); VW.append((*q[1:4],q[4])); 
VI=np.array(VI);VP=np.array(VP);VW=np.array(VW);UV=np.array(UV);TX=np.array(TX)[::3]
print(n,'tris w',VW[:,3].min(),VW[:,3].max(),'uv',UV.min(0),UV.max(0))
def skin(W):   # W: bones,4,4 -> 3n,3
    # position part is already multiplied by the weight in KH2 (checked with the bind pose)
    p=np.zeros((n*3,3)); np.add.at(p,VI,np.einsum('ni,nij->nj',VW,W[VP])[:,:3]); return p
