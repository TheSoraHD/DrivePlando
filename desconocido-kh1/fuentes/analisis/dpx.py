import struct,sys
u=lambda d,o,f='I':struct.unpack_from('<'+f,d,o)
class Dpx:
    def __init__(s,d):
        s.d=d; s.magic,_,_,s.n=u(d,0,'4I'); s.eff=[]
        for i in range(s.n): s.eff.append(u(d,16+32*i,'8I'))
        o=16+32*s.n; s.nd=u(d,o)[0]; s.dpd=u(d,o+4,f'{s.nd}I'); s.o=o
if __name__=='__main__':
    for f in sys.argv[1:]:
        d=open(f,'rb').read()
        if f.endswith('mdls'): d=d[0x92980:0x92980+1562240]
        elif d[:3]==b'BAR':
            sys.path.insert(0,'/tmp/w'); from lsbar import bar
            e=[e for e in bar(d) if e[0]==18][0]; d=d[e[3]:e[3]+e[4]]; h=u(d,0,'4I'); print('pax',[hex(x) for x in h]); d=d[h[3]:]
        x=Dpx(d); print(f,hex(x.magic),x.n,'dpds',x.nd,[hex(q) for q in x.dpd]);
        for e in x.eff[:6]: print('  ',e)
        for p in x.dpd: print('   dpd',hex(p),[hex(q) for q in u(d,p,'8I')])
