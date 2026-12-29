# who references a global (rip-relative disp32), any instruction
import sys,struct
from xr2 import b,R0,start
t=int(sys.argv[1],16)
for i in range(len(b)-8):
    d=struct.unpack_from('<i',b,i)[0]
    for tail in(0,1,2,4):
        if d+i+4+tail+R0==t and (b[i-1]&0xc7)==5: print(hex(i+R0),b[i-3:i].hex(),'fn',hex(start(i+R0)))
