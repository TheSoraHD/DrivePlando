"""KH1 boss sounds (sequences + WD bank inside xa_ex_3010.mdls) -> 48 kHz stereo float. One tick = 1/60 s."""
import sys,struct,math,numpy as np
sys.path.insert(0,'/home/user/kh1boss/se')
from se import S,b as MD
from sep import tracks,parse
SR=48000; TK=SR//60
W=MD[2196992+16:2196992+16+0x191f0]; ni,nr=struct.unpack_from('<2I',W,8); IN=struct.unpack_from(f'<{ni}I',W,32); BASE=max(IN)+32
BANKS={}   # shared bank 2 is optional: its layers are skipped when the file is missing
def bank(w):
    n,r=struct.unpack_from('<2I',w,8); I=struct.unpack_from(f'<{n}I',w,32); return dict(w=w,I=I,base=((32+4*n+15)&~15)+32*r,c={})
OWN=bank(W)
if len(sys.argv)>1 and __name__=='__main__' and sys.argv[1]!='-': BANKS[2]=bank(open(sys.argv[1],'rb').read())
F0=(0,60,115,98,122); F1=(0,0,-52,-55,-60)
def smp(B,o):
    if o in B['c']: return B['c'][o]
    p=B['base']+o; w=B['w']; d=[]; a=b=0; ls=-1; loop=None
    while p+16<=len(w):
        sh=w[p]&15; f=min(w[p]>>4,4); fl=w[p+1]
        if fl&4: ls=len(d)
        for i in range(28):
            v=(w[p+2+i//2]>>(4*(i&1)))&15; v=((v<<12)^0x8000)-0x8000>>sh; v+=(a*F0[f]+b*F1[f]+32)>>6; v=max(-32768,min(32767,v)); b=a; a=v; d.append(v/32768)
        p+=16
        if fl&1:
            if fl&2: loop=max(ls,0)
            break
    r=B['c'][o]=(np.array(d+[0]*4),len(d),loop); return r
def env_table(a1,a2,n,off):
    """SPU2 ADSR, one value per sample"""
    e=0;c=0;st=0;o=np.zeros(n)
    def step(e,c,sh,s,dec,ex):
        cy=1<<max(sh-11,0); v=(-8+s if dec else 7-s)*(1<<max(11-sh,0))
        if ex and not dec and e>0x6000: cy*=4
        c+=1
        if c>=cy:
            c=0
            if ex and dec: v=math.floor(v*e/32768)
            e=min(32767,max(0,e+v))
        return e,c
    k=0
    while k<n:
        if k>=off and st<3: st=3;c=0
        if st==0:
            e,c=step(e,c,(a1>>10)&31,(a1>>8)&3,0,a1>>15)
            if e>=32767: st=1
        elif st==1:
            e,c=step(e,c,(a1>>4)&15,0,1,1)
            if e<=((a1&15)+1)*0x800: st=2
        elif st==2:
            if (a2>>8)&31==31:
                m=min(n,off); o[k:m]=e/32768; k=m; continue
            e,c=step(e,c,(a2>>8)&31,(a2>>6)&3,(a2>>14)&1,a2>>15)
        else:
            e,c=step(e,c,a2&31,0,1,(a2>>5)&1)
            if e<=0: break
        o[k]=e/32768; k+=1
    return o
s8=lambda v:v-256 if v>127 else v
def unroll(ev,limit):
    """list of (tick, op, args) with the counted and the endless loops written out"""
    out=[];t=0;i=0;st=[]
    while i<len(ev) and t<limit:
        d,c,*a=ev[i]; t+=d
        if c==4: st.append([i,0])
        elif c==5 and st:
            st[-1][1]+=1
            if st[-1][1]<a[0]: i=st[-1][0]
            else: st.pop()
        elif c==6 and st:
            if t==out[-1][0] and ev[st[-1][0]+1:i]==[] : break
            if sum(e[0] for e in ev[st[-1][0]+1:i+1])==0: t=limit; break
            i=st[-1][0]
        elif c==0: break
        else: out.append((t,c,a))
        i+=1
    return out,min(t,limit)
def render(i,limit=600,fade=0):
    x=dict(S)[i]; h,T,_=tracks(x); res=[]; miss=0; end=0
    for tb in T:
        ev,te=unroll(parse(tb),limit); end=max(end,te); B=OWN;pr=0;vol=100.;tgt=None;bend=0.;bs=None;pan=64;pns=None;notes=[];V=np.zeros(te+1)
        cur=None; vola=[];bena=[];q=0; pending=[]
        VT=np.full(te+2,0.);PT=np.full(te+2,0.);AT=np.full(te+2,64.)
        for t in range(te+1):
            while q<len(ev) and ev[q][0]<=t:
                _,c,a=ev[q]; q+=1
                if c==0x20: B=OWN;pr=a[0]
                elif c==0x21: B=BANKS.get(a[0]); pr=a[1]; miss+=B is None
                elif c==0x22: vol=float(a[0]); tgt=None
                elif c==0x23: tgt=(a[1],a[0])
                elif c==0x2c:
                    if a[0]==0: bend=float(s8(a[1])); bs=None
                    else: bs=(s8(a[1]),a[0])
                elif c==0x26: pan=a[0]
                elif c==0x12:
                    if notes and notes[-1][1] is None: notes[-1][1]=t
                    notes.append([t,None,a[0],B,pr])
                elif c==0x18:
                    if notes and notes[-1][1] is None: notes[-1][1]=t
                elif c==0x27: pns=(a[1],a[0])
                if c==0x26: pns=None
            if pns:
                n=max(1,pns[1]); pan+=(pns[0]-pan)/n; pns=(pns[0],n-1) if n>1 else None
            if tgt:
                n=max(1,tgt[1]); vol+=(tgt[0]-vol)/n; tgt=(tgt[0],n-1) if n>1 else None
            if bs:
                n=max(1,bs[1]); bend+=(bs[0]-bend)/n; bs=(bs[0],n-1) if n>1 else None
            VT[t]=vol;PT[t]=bend;AT[t]=pan
        VT[te+1]=VT[te];PT[te+1]=PT[te];AT[te+1]=AT[te]
        res.append((notes,VT,PT,AT,te))
    tail=60 if not fade else 0; N=(end+tail)*TK; L=np.zeros(N);R=np.zeros(N)
    for notes,VT,PT,AT,te in res:
        for a,z,key,B,pr in notes:
            if B is None or pr>=len(B['I']): continue
            z=te if z is None else z
            if z<=a: z=a+1
            w=B['w'];r=B['I'][pr]
            nx=min([q for q in B['I'] if q>r]+[r+32])
            while w[r+20]<key and r+32<nx: r+=32
            so,lo=struct.unpack_from('<2I',w,r+4); d,n,lp=smp(B,so); lp=lo//16*28 if lp is not None and lo!=so else lp; a1,a2=struct.unpack_from('<2H',w,r+12); base=struct.unpack_from('<i',w,r+16)[0]/16777216
            m=min(N-a*TK,(z-a)*TK+TK*60); tt=a+np.arange(m)/TK; g=np.arange(len(PT))
            inc=2.**((key-60+base+np.interp(tt,g,PT))/12); pos=np.concatenate([[0],np.cumsum(inc)[:-1]])
            if lp is None or lp>=n: ok=pos<n-1; pos=np.minimum(pos,n)
            else: ok=np.ones(m,bool); pos=np.where(pos>=n,lp+(pos-lp)%(n-lp),pos)
            k=pos.astype(int); f=pos-k; o=d[k]*(1-f)+d[np.minimum(k+1,len(d)-1)]*f
            o=o*ok*env_table(a1,a2,m,(z-a)*TK)*np.interp(tt,g,VT)/127*w[r+22]/127
            th=np.clip(np.interp(tt,g,AT)+w[r+23]-64,0,127)/127*math.pi/2
            L[a*TK:a*TK+m]+=o*np.cos(th); R[a*TK:a*TK+m]+=o*np.sin(th)
    y=np.stack([L,R],1)
    if fade:
        q=min(fade*TK,N); y[N-q:]*=np.linspace(1,0,q)[:,None]
    nz=np.nonzero(np.abs(y).max(1)>1e-3)[0]
    y=y[:min(N,(nz[-1] if len(nz) else 0)+480)]; q=min(480,len(y)); y[len(y)-q:]*=np.linspace(1,0,q)[:,None]
    return y,miss,len(T),end
