"""Renders the used KH1 sounds and writes the KH2 PC sound bank (SCD). Layout taken from Luxord's se313."""
import sys,struct,subprocess,os,json
from render import *
BANKID=870; ID0=9152; NMAP=58
BANKS[2]=bank(open('/tmp/w/kh1am/se000.dat','rb').read()[0x5b40:]); K='/home/user/kh1boss/'; TPL=open('/mnt/user-data/uploads/17f7ed95-se313','rb').read()
from collections import OrderedDict
FMT=bytearray(TPL[0x2240+32:0x2240+82]); struct.pack_into('<II',FMT,4,48000,66000); FMT=bytes(FMT)
LIM={9152:(150,40),9174:(330,60),9175:(150,40),9190:(210,40),9180:(240,60),9193:(150,40)}
FX={0:9152,3:9153,4:9154,9:9156,10:9157,12:9158,13:9159,14:9160,15:9161,17:9163,20:9166,22:9167,23:9168,24:9169,25:9170,27:9171,29:9172,30:9173,32:9174,34:9175,36:9177,37:9188,38:9189,39:9190,40:9191,45:9195,46:9196,49:9180}
MOT=list(range(9198,9209)); MOT.remove(9203); GAIN=1.6
loud=lambda y:max(np.sqrt((y[k:k+2400]**2).mean()) for k in range(0,len(y),2400))
used=sorted(set(FX.values())|set(MOT)); wav={}; os.makedirs('wav',exist_ok=True)
for i in used:
    y,m,n,end=render(i,*LIM.get(i,(600,0))); y=y*min(GAIN,.17/loud(y),.5/abs(y).max())   # no louder than Luxord's own sounds (loudest: rms .20, peak .67); test 21's went up to rms .63 and distorted
    y=np.concatenate([y,np.zeros((-len(y)%32,2))]); raw=(y*32767).astype('<i2').tobytes()
    D=subprocess.run(['./msadpcm'],input=raw,capture_output=True,check=True).stdout; assert len(D)//44*32==len(y)
    f=FMT; wav[i]=(f,D); open(f'wav/{i}.wav','wb').write(b'RIFF'+struct.pack('<I',4+58+8+len(D))+b'WAVEfmt '+struct.pack('<I',50)+f+b'data'+struct.pack('<I',len(D))+D)
    z=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'wav/{i}.wav','-f','s16le','-'],capture_output=True,check=True).stdout,'<i2').reshape(-1,2)[:len(y)]/32767
    snr=10*math.log10((y**2).sum()/((y[:len(z)]-z)**2).sum()); assert snr>12,(i,snr); print(i,'layers',n,'without bank 2',m,'sec',round(len(y)/SR,2),'bytes',len(D),'snr',round(snr),'peak',round(abs(y).max(),2))
al=lambda b,n=16:b+b'\0'*(-len(b)%n)
n0,n1,n2,_=struct.unpack_from('<4H',TPL,0x30); o1,o2,o3=struct.unpack_from('<3I',TPL,0x38)
m_real=TPL[0x18e0:0x18f4]; m_none=TPL[0x1780:0x1790]; s_t=TPL[0x1ae4:0x1b3c]; t2=TPL[0x280:0x300]; st0=struct.unpack_from('<I',TPL,o2)[0]
assert s_t[0x4c:0x50]==bytes.fromhex('07000300') and struct.unpack_from('<I',s_t,0x50)[0]==0x528,s_t.hex(' ',4)
N=len(used); mp=0x50; p=mp+4*NMAP; T0=p+(-p%16); p=T0+4*N; SO=p+(-p%16); p=SO+4*N; T2=p+(-p%16); p=T2+4*NMAP;   # one entry per sound, not per wave: the game reads it with the sound's number (exe offset 0x92287, test 17)
p+=-p%16
body=b''; base=p; t2o=[base+128*k for k in range(NMAP)]; body+=t2*NMAP
mo=[]
for k in range(NMAP):
    mo.append(base+len(body)); i=ID0+k
    if i in wav: e=bytearray(m_real); struct.pack_into('<IHH',e,12,k,used.index(i),used.index(i))
    else: e=bytearray(m_none); struct.pack_into('<I',e,12,k)
    body+=e
body=al(body); so=[]
for i in used:
    so.append(base+len(body)); e=bytearray(s_t); struct.pack_into('<I',e,0x50,len(wav[i][1])//44*32*1000//48000); body+=e
body=al(body); dt=[]
for i in used:
    f,D=wav[i]; dt.append(base+len(body)); body+=al(struct.pack('<8I',len(D),2,48000,12,0,0,50,0x01000000)+f+D)
h=bytearray(TPL[:0x50]); struct.pack_into('<4H6I',h,0x30,NMAP,N,N,BANKID,T0,SO,T2,0,base,0)
q=lambda l:struct.pack(f'<{len(l)}I',*l)
o=bytearray(base); o[:0x50]=h; o[mp:mp+4*NMAP]=q(mo); o[T0:T0+4*N]=q(so); o[SO:SO+4*N]=q(dt); o[T2:T2+4*NMAP]=q(t2o); o=bytes(o)+body
o=bytearray(o); struct.pack_into('<I',o,16,len(o)); open('se870','wb').write(o)
json.dump({str(e):BANKID*1000+i-ID0 for e,i in FX.items()},open('fxse.json','w')); print('se870',len(o),'sounds',N)
