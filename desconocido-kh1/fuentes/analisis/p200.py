import sys,os,hashlib
sys.path.insert(0,'/tmp/w')
from dd import *
def go(f,want=200):
    d=open(f,'rb').read(); i=d.find(b'PAX_'); seen=set()
    while i>=0:
        p=d[i:]; 
        try: x,D,E=dpds(p)
        except Exception: D=[]
        for bi,b in enumerate(D):
            try: L=lists(b)
            except Exception: continue
            for pi,P in enumerate(L[0]):
                B=P+0x110; el=u(b,B+12,'I')[0]
                for hh in u(b,B+el+4,f'{u(b,B+el,"I")[0]}I'):
                    pr=[u(b,B+hh+0x28+16*j,'IHHII') for j in range(u(b,B+hh+0x26,'h')[0])]
                    for q in pr:
                        if q[0]==want:
                            print(os.path.relpath(f,'/home/user')[-60:],hex(i),'dpd',bi,'fx',pi,'size',q[1],'n',q[2],'progs',[z[0] for z in pr],'emit',[hex(v) for v in u(b,B+hh,'10I')])
                            for k in range(q[2]): print('      ',b[B+q[3]+k*q[1]:B+q[3]+(k+1)*q[1]].hex(' ',4),'|',b[B+q[3]+(k+1)*q[1]:][:4].hex(),'ctrl',[hex(v) for v in u(b,B+q[4],'6I')],'lists',[len(l) for l in L],'work',u(b,P+0xf0,'I'))
        i=d.find(b'PAX_',i+4)
if __name__=='__main__':
    for r in('zurphing','seriouspan','DrivePlando','DrivePlandoOST'):
        for a,_,F in os.walk('/home/user/'+r):
            if '.git' in a: continue
            for f in F:
                if f.lower().endswith(('.png','.dds','.scd','.wav','.anb')): continue
                go(a+'/'+f)
    go('/tmp/w/kh2/hb550.a.us')
