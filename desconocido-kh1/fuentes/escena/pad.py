"""A few more frames after the end of every motion of the scenes -> scene/anb, scene/hanb. Run after build.py, before packaging.
SeqPlayAnimation goes back to LoopStart only once the motion is a frame PAST LoopEnd (exe 0x2d1c80). KH1's loops end with their motion, so for a tick the motion had
already wrapped round to its own first frame: a flash of the first pose every time round (tests 14 to 27). Now a loop goes on into its own beginning, and the rest hold still."""
import json,subprocess,sys
import numpy as np
sys.path.insert(0,'/home/user/kh1boss/scene'); import build as B
N=12   # frames, 1/60 s
LP={}
for S in(B.S1,B.S2):
    for n,lo in [(x[4],x[5]) for x in S.sora if x[5]]+[('EEX9%04dE'%b[1],(b[4],b[5])) for b in S.B if b[4]>=0]: assert LP.setdefault(n,lo)==lo,n
for src,out in(('mot','anb'),('hmot','hanb')):
    J=json.load(open(B.K+f'scene/{src}.json'))
    for m in J['motions']:
        E=max([m['frames']]+[c[2][-1][0] for c in m['curves']]); lo=LP.get(m['name']); gap=0.
        if lo: a=2*lo[0]; assert abs(2*lo[1]-E)<2,(m['name'],lo,E)
        for c in m['curves']:
            K=c[2]; T=[k[0] for k in K]; V=[k[1] for k in K]; f=lambda t:float(np.interp(t,T,V)); e=V[-1]
            if lo:
                g=abs(e-f(a)); gap=max(gap,min(g,abs(g-2*np.pi)) if 3<=c[1]<6 else 0)
                new=[[E+d,e+f(a+d)-f(a)] for d in sorted({t-a for t in T if a<t<a+N}|{N})]
            else: new=[[E+N,e]]
            if T[-1]<E: new.insert(0,[E,e])
            c[2]=K+new; assert len(c[2])<256
        m['frames']=int(round(E))+N
        print(m['name'],lo,'end',E,'->',m['frames'],'seam of the loop, degrees',round(float(np.degrees(gap)),2))
    json.dump(J,open(f'/tmp/w/{src}_pad.json','w')); r=subprocess.run(['dotnet',B.K+'evd/bin/Debug/net8.0/evd.dll','anb',f'/tmp/w/{src}_pad.json',B.K+'scene/'+out],capture_output=True,text=True); assert r.returncode==0,r.stderr; assert r.stdout.count('.')>=0
