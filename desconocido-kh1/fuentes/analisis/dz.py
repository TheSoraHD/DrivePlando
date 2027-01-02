import sys
from capstone import *
b=open('/mnt/user-data/uploads/1f0aed80-kh2-codigo.bin','rb').read(); R0=0x1000
md=Cs(CS_ARCH_X86,CS_MODE_64)
def start(a):   # functions are separated by int3 padding
    i=a-R0
    while not(b[i-1]==0xcc and b[i-2]==0xcc or (b[i-1]==0xcc and i%16==0)): i-=1
    return i+R0
def dis(a,n=80,mark=0):
    for k,x in enumerate(md.disasm(b[a-R0:a-R0+n*8],a)):
        if k>=n: break
        print(('=>' if x.address==mark else '  '),hex(x.address),x.mnemonic,x.op_str)
        if x.mnemonic=='int3': break
if __name__=='__main__':
    a=int(sys.argv[1],16); s=start(a) if len(sys.argv)<4 else a; dis(s,int(sys.argv[2]) if len(sys.argv)>2 else 80,a)
