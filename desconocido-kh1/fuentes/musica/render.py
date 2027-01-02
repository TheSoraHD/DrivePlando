import subprocess,sys
from bgm import parse
D='/mnt/project-files/desconocido-kh1/originales-escena/'
def go(name,wet):
    T,pp,vol=parse(D+f'music{name}.bgm'); lp=[e for e in T[1][0] if e[1] in(2,3)]; A,B=lp[0][0],lp[1][0]
    tem=[(e[0],e[2]) for e in T[0][0] if e[1]==8]
    def sec(t):
        s=0
        for i,(a,b) in enumerate(tem):
            n=tem[i+1][0] if i+1<len(tem) else 1e12
            if t<=a: break
            s+=(min(t,n)-a)*60/b/pp
        return s
    dt=sec(B)-sec(A); out=[]; O={0:0}
    for tr,(ev,_) in enumerate(T):
        for ps in(0,1):
            k=v=64
            for e in ev:
                t,c=e[0],e[1]
                if c==0x11: k,v=e[2],e[3]
                elif c==0x12: k=e[2]
                elif c==0x13: v=e[2]
                elif c==0x1a: k=e[2]
                if ps and t<A: continue
                if ps==0 and t>=B and c in(0x10,0x11,0x12,0x13): continue
                s=round((sec(t)+ps*dt)*48000)
                if c in(0x10,0x11,0x12,0x13): out.append((s,1,tr,0,k,v))
                elif c in(0x18,0x1a): out.append((s,0,tr,1,k,0))
                elif c in(0x22,0x24,0x26,0x20): out.append((s,0,tr,{0x22:2,0x24:3,0x26:4,0x20:5}[c],e[2],0))
    # the state (volume, program) at the loop start carries over from the end of the first pass, as in the game
    out.sort(key=lambda x:(x[0],x[1])); E=round(sec(B)*48000); tot=round((sec(B)+dt)*48000)
    print(name,'loop',sec(A),sec(B),'samples',E,tot)
    subprocess.run(['./synth',D+'wave0099.wd',str(tot),str(wet),f'm{name}.f32'],input='\n'.join(f'{s} {t} {y} {a} {b}' for s,_,t,y,a,b in out),text=True,check=True)
    open(f'm{name}.loop','w').write(f'{E} {tot}')
for n in('099','097'): go(n,0.12)
