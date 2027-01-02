import struct,sys,numpy as np
b=open('/mnt/user-data/uploads/8b9e014c-H_EX500.mdlx','rb').read()
n=struct.unpack_from('<I',b,4)[0]
for i in range(n):
    t,ix,nm,o,s=struct.unpack_from('<HH4sII',b,16+16*i); print(t,ix,nm,o,s,file=sys.stderr)
    if t==4: base=o+0x90
bc=struct.unpack_from('<H',b,base+0x10)[0]; bo=struct.unpack_from('<I',b,base+0x14)[0]
B=[]
for i in range(bc):
    q=struct.unpack_from('<4h4i',b,base+bo+64*i) if 0 else struct.unpack_from('<hhhhii',b,base+bo+64*i)
    f=struct.unpack_from('<12f',b,base+bo+64*i+16)
    B.append((q,f))
def mat(s,r,t):
    cx,sx=np.cos(r[0]),np.sin(r[0]);cy,sy=np.cos(r[1]),np.sin(r[1]);cz,sz=np.cos(r[2]),np.sin(r[2])
    X=np.array([[1,0,0],[0,cx,sx],[0,-sx,cx]]);Y=np.array([[cy,0,-sy],[0,1,0],[sy,0,cy]]);Z=np.array([[cz,sz,0],[-sz,cz,0],[0,0,1]])
    M=np.eye(4);M[:3,:3]=np.diag(s)@X@Y@Z;M[3,:3]=t;return M
par=[];W=[]
for i,(q,f) in enumerate(B):
    p=q[2] if len(sys.argv)<0 else q[2]
    par.append(p); L=mat(f[0:3],f[4:7],f[8:11]); W.append(L if p<0 else L@W[p])
if __name__=='__main__':
    print(bc,hex(bo)); 
    for i in range(bc): print(i,B[i][0],par[i],W[i][3,:3].round(1),'t',np.round(B[i][1][8:11],1),'r',np.round(B[i][1][4:7],2))
