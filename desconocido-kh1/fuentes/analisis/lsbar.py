import struct,sys
def bar(d):
    assert d[:3]==b'BAR',d[:8]; n=struct.unpack_from('<I',d,4)[0]
    return [(t,i,nm.rstrip(b'\0').decode('latin1'),o,s) for t,i,nm,o,s in (struct.unpack_from('<HH4sII',d,16+16*k) for k in range(n))]
if __name__=='__main__':
    for f in sys.argv[1:]:
        d=open(f,'rb').read(); print(f,len(d))
        for e in bar(d): print('  ',e, d[e[3]:e[3]+16].hex())
