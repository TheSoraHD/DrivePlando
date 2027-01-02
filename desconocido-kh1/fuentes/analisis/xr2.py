import sys,struct
sys.argv=sys.argv
import re
b=open('/mnt/user-data/uploads/1f0aed80-kh2-codigo.bin','rb').read();R0=0x1000
def start(a):
    i=a-R0
    while not (b[i-1]==0xcc and b[i-2]==0xcc and b[i]!=0xcc) and not (b[i-1]==0xcc and i%16==0): i-=1
    return i+R0
for t in sys.argv[1:]:
    t=int(t,16); print('refs to',hex(t))
    for i in range(len(b)-6):
        if b[i] in(0xe8,0xe9) and struct.unpack_from('<i',b,i+1)[0]+i+5+R0==t: print('  call',hex(i+R0),'fn',hex(start(i+R0)))
        elif b[i]==0x8d and (b[i+1]&0xc7)==5 and struct.unpack_from('<i',b,i+2)[0]+i+6+R0==t: print('  lea',hex(i+R0),'fn',hex(start(i+R0)))
