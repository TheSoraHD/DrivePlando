import sys; sys.path.insert(0,'/tmp/w'); 
import sys; A=sys.argv; sys.argv=['x']
from xr2 import b,R0
from capstone import *
import re
md=Cs(CS_ARCH_X86,CS_MODE_64)
def funcs(lo,hi):
    i=lo-R0
    while i<hi-R0:
        if b[i-1]==0xcc and b[i]!=0xcc and (i+R0)%16==0:
            j=i
            while not(b[j]==0xcc and (b[j+1]==0xcc or (j+1)%16==0)): j+=1
            yield i+R0,j+R0; i=j
        i+=1
if __name__=='__main__':
    pats=A[3:]
    for s,e in funcs(int(A[1],16),int(A[2],16)):
        t='\n'.join(x.mnemonic+' '+x.op_str for x in md.disasm(b[s-R0:e-R0],s))
        if all(re.search(p,t) for p in pats): print(hex(s),hex(e))
