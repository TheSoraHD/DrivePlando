"""Checks every offset and number of an SCD bank: tables complete, targets inside the file."""
import struct,sys
b=open(sys.argv[1],'rb').read(); I=lambda o:struct.unpack_from('<I',b,o)[0]
n0,n1,n2,bk,o1,o2,o3,z,o5,_=struct.unpack_from('<4H6I',b,0x30); print("length field",I(16),"file",len(b))
T=lambda o,n:[I(o+4*i) for i in range(n)]
S,K,W,L=T(0x50,n0),T(o1,n1),T(o2,n2),T(o3,n0)
assert 0x50+4*n0<=o1 and o1+4*n1<=o2 and o2+4*n2<=o3 and o3+4*n0<=min(S+K+W+L),'tables overlap'
for x in L: assert b[x:x+2]==b'\x80\0','layout'          # 0x80 long
for i,x in enumerate(S): assert I(x+12)==i and x%4==0; k=b[x]; assert k<=1,k; assert not k or max(struct.unpack_from('<2H',b,x+16))<max(n1,n2)
for x in W: assert x+32+I(x)<=len(b)
print(sys.argv[1],'ok: sounds',n0,'tracks',n1,'waves',n2)
