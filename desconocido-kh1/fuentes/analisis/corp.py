import sys,os,hashlib
sys.path.insert(0,'/tmp/w')
from dd import *
from collections import defaultdict
def scan(paths):
    S=defaultdict(set); info=defaultdict(list); seen=set()
    for f in paths:
        try: d=open(f,'rb').read()
        except: continue
        i=d.find(b'PAX_')
        while i>=0:
            p=d[i:]; h=hashlib.md5(p[:4096]+p[4096:8192]).digest()
            if h not in seen:
                seen.add(h)
                try:
                    x,D,E=dpds(p)
                    for b in D:
                        L=lists(b); 
                        assert u(b,0,'I')[0]==0x96
                        info['tbp'].append(min([u(b,t,'H')[0] for t in L[1]] or [0])); info['verts'].append(max([u(b,o+32,'H')[0] for o in L[3]] or [0]))
                        for P in L[0]:
                            B=P+0x110; el=u(b,B+12,'I')[0]; hs=u(b,B+el+4,f'{u(b,B+el,"I")[0]}I'); info['f0'].append((u(b,P+0xf0,'I')[0],len(hs),os.path.basename(f)))
                            for hh in hs:
                                for j in range(u(b,B+hh+0x26,'h')[0]): q=u(b,B+hh+0x28+16*j,'IHHII'); S[q[0]].add(q[1])
                except Exception as e: info['err'].append((f,repr(e)))
            i=d.find(b'PAX_',i+4)
    return S,info,len(seen)
if __name__=='__main__':
    fs=[os.path.join(a,f) for r in('zurphing','seriouspan','DrivePlando','DrivePlandoOST') for a,_,F in os.walk('/home/user/'+r) if '.git' not in a for f in F if not f.lower().endswith(('.png','.dds','.scd','.wav','.anb'))]+['/tmp/w/kh2/hb550.a.us']
    S,I,n=scan(fs); O,J,_=scan(['/home/user/kh1boss/fx/all.a.us']); Q,R,_=scan(['/home/user/kh1boss/fx/full.a.us'])
    print('files with pax',n,'err',len(I['err']),I['err'][:3]); print('programs',{k:sorted(v) for k,v in sorted(S.items())})
    print('ours not in corpus',{k:sorted(v) for k,v in sorted(O.items()) if k not in S}); print('size differs',{k:(sorted(v),sorted(S[k])) for k,v in sorted(O.items()) if k in S and v-S[k]})
    print('min tbp',sorted(set(I['tbp']))[:12],'max verts',sorted(I['verts'])[-6:],'ours',sorted(J['verts'])); print('f0 max',sorted(I['f0'])[-8:]); print('ours f0',sorted(J['f0'])[-12:])
    print('test7 programs not in corpus',[k for k in Q if k not in S])
