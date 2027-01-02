"""Voices and sounds of the two scenes. The game plays them all as voice lines (voice/us/event/NAME.win32.scd): KH1's voice files one by one, and its sound
sequences mixed into a track that is cut into pieces of a few seconds. Header taken from Luxord's own line eh11902sr."""
import sys,struct,json,os,subprocess,shutil,numpy as np
sys.path.insert(0,'/home/user/kh1boss/se'); sys.path.insert(0,'/home/user/kh1boss/scene')
import render as R,sep
K='/home/user/kh1boss/'; SRC='/mnt/project-files/desconocido-kh1/originales-escena/'; TPL=open('/tmp/w/voice.scd','rb').read(); OUT=K+'scene/voice/'
AM=sorted(__import__('glob').glob('/tmp/w/kh1am/*'))   # sepc.dat, se000.dat: shared banks
SRV=44100; SRS=24000; TICK=30
def wds(b):
    o=0
    while (o:=b.find(b'WD',o))>=0:
        if o%16==0 and o+16<=len(b):
            i,sz,ni,nr=struct.unpack_from('<HIII',b,o+2)
            if 0<ni<400 and ni<=nr<4000 and 0<sz<1<<24: yield i,R.bank(b[o:])
        o+=2
BK={}
for f in [SRC+'pc_037.dat',SRC+'pc_038.dat']+AM:
    for i,w in wds(open(f,'rb').read()): BK.setdefault(i or 2,w)   # se000.dat's own bank (id 0, 49 instruments) is what the sequences call bank 2
BK[392]=R.OWN
if 2 in BK: BK[0]=BK[2]
print('banks',{i:len(w['I']) for i,w in BK.items()})
if 2 in BK: R.BANKS[2]=BK[2]
def resample(y,a,b):   # through the spectrum
    n=len(y); m=int(n*b/a); F=np.fft.rfft(y,n); G=np.zeros(m//2+1,complex); k=min(len(F),len(G)); G[:k]=F[:k]; return np.fft.irfft(G,m)*m/n
SILENT=dict(w=b'',I=[],base=0,c={})
def seq(f,k):
    b=open(SRC+f,'rb').read(); o,l=struct.unpack_from('<2I',b,16+8*k); assert b[o:o+4]==b'SeSe'; x=b[o+16:o+l]; own=struct.unpack_from('<H',x,1)[0]
    R.OWN=BK.get(own,SILENT); R.S=[(k,x)]; y,miss,nt,end=R.render(k,2400); lost=own not in BK
    return resample(y.mean(1),48000,SRS),miss,lost
def vag(f,k):
    b=open(SRC+f,'rb').read(); n=struct.unpack_from('<I',b,4)[0]; o=struct.unpack_from('<I',b,8+4*n+4*k)[0]; assert b[o:o+4]==b'VAGp'; sz,sr=struct.unpack_from('>2I',b,o+12); assert sr==SRV
    B=dict(w=b[o+48:o+48+sz],base=0,c={}); d,n,_=R.smp(B,0); d=d[:n]; e=np.nonzero(abs(d)>2e-3)[0]; return d[:e[-1]+800] if len(e) else d,b[o+32:o+48].split(b'\0')[0].decode()
def scd(y,sr,name,idn,out):
    y=np.concatenate([y,np.zeros(-len(y)%32)]); raw=(np.clip(y,-1,1)*32767).astype('<i2').tobytes(); D=subprocess.run([K+'se/msadpcm1'],input=raw,capture_output=True,check=True).stdout; assert len(D)==len(y)//32*22
    o=bytearray(TPL[:0x2a2]); assert o[0x150:0x159]==b'eh11902sr' and len(TPL)-0x2a2-16<struct.unpack_from('<I',o,0x250)[0]<=len(TPL)-0x2a2
    o[0x150:0x160]=name.encode().ljust(16,b'\0'); struct.pack_into('<H',o,0x36,idn); struct.pack_into('<I',o,0x1c0,round(len(y)/sr*1000)); struct.pack_into('<I',o,0x250,len(D)); struct.pack_into('<I',o,0x258,sr)
    struct.pack_into('<II',o,0x274,sr,sr*22//32); o+=D; o+=b'\0'*(-len(o)%16); struct.pack_into('<I',o,0x10,len(o)); open(out,'wb').write(o); return len(o)
def cut(y):      # pieces of 2 to 6 s, cut where the track is quietest
    P=[]; a=0; w=SRS//TICK; n=len(y)//w; e=np.array([abs(y[k*w:(k+1)*w]).max() for k in range(n)]+[0])
    while a<n:
        while a<n and e[a]<2e-3: a+=1
        if a>=n: break
        q=[k for k in range(a+1,min(n,a+180)) if e[k]<2e-3 and e[min(k+3,n)]<2e-3]
        if q: z=q[0]
        elif n-a<=180: z=n
        else: z=a+60+int(np.argmin(e[a+60:a+180]))
        P.append((a,z)); a=z
    return P
if __name__=='__main__':
    import io,contextlib
    subprocess.run(['gcc','-O2','-o',K+'se/msadpcm1',K+'se/msadpcm1.c'],check=True)
    import build as B
    shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT); res={}; idn=5020; T=0
    for ev,S,df,vf in(('609',B.S1,'pc_037.dat','pc_371.vset'),('610',B.S2,'pc_038.dat','pc_381.vset')):
        L=[]; w=SRS//TICK; RT=S.real(S.t); y=np.zeros(int((RT+30)*SRS/TICK)); miss=0
        for t,k in S.snd:
            s,m,lost=seq(df,k); miss+=m; a=int(S.real(t)*SRS/TICK); n=min(len(s),len(y)-a); y[a:a+n]+=s[:n]; print(ev,'sound',k,'tick',t,'sec',round(len(s)/SRS,2),'peak',round(abs(s).max(),2),'notes lost',m,'BANK MISSING' if lost else '')
        y=y[:int(RT*SRS/TICK)]; f=SRS//4; y[-f:]*=np.linspace(1,0,f)
        b=SRS//40; q=len(y)//b+1; z=np.pad(y,(0,q*b-len(y))).reshape(q,b); pk=abs(z).max(1); g=np.minimum(.85,.8/np.maximum(pk,1e-6))   # limiter: only the loud moments are lowered
        rm=np.sqrt(np.convolve((z**2).mean(1),np.ones(9)/9,'same')); g=np.minimum(g,.26/np.maximum(rm,1e-6)); g=np.array([g[max(0,k-3):k+8].min() for k in range(q)]); g=np.convolve(np.pad(g,2,'edge'),np.ones(5)/5,'valid')
        y=np.clip(y*np.interp(np.arange(len(y)),np.arange(q)*b+b/2,g),-.95,.95); print(ev,'gain',g.min().round(2),np.median(g).round(2),'peak',abs(y).max().round(2)); np.save(f'/tmp/w/mix{ev}.npy',y)
        for t,k in S.vox:
            v,nm=vag(vf,k); v=v*(.95/abs(v).max()); nm=nm.replace('pc','eh') ; n='eh%sv%d'%(ev,k); z=scd(v,SRV,n,idn,OUT+n+'.win32.scd'); T+=z; L.append((t,n)); idn+=1; print(ev,'voice',k,n,nm,'tick',t,'sec',round(len(v)/SRV,2),z)
        for i,(a,z) in enumerate(cut(y)):
            c=y[int(a*SRS/TICK):int(z*SRS/TICK)].copy(); q=160
            if abs(c[:q]).max()>4e-3: c[:q]*=np.linspace(0,1,q)
            c[-q:]*=np.linspace(1,0,q); n='eh%ss%02d'%(ev,i); s=scd(c,SRS,n,idn,OUT+n+'.win32.scd'); T+=s; L.append((round(S.tick(a)),n)); idn+=1
        res[ev]=sorted(L); print(ev,'files',len(L),'notes lost',miss)
    json.dump(res,open(K+'scene/audio.json','w')); print('bytes',T)
