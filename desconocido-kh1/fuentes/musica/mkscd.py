"""f32 render + loop length -> OGG in KH2 PC SCD, header taken from a released file."""
import struct,sys,subprocess
from scd import pages
def crc_t():
    T=[]
    for i in range(256):
        r=i<<24
        for _ in range(8): r=((r<<1)^0x04c11db7 if r&0x80000000 else r<<1)&0xffffffff
        T.append(r)
    return T
CT=crc_t()
def crc(b):
    c=0
    for x in b: c=((c<<8)&0xffffffff)^CT[(c>>24)^x]
    return c
def page(pk,gran,seq,flag):
    lac=b''
    for p in pk: lac+=b'\xff'*(len(p)//255)+bytes([len(p)%255])
    assert len(lac)<256
    h=bytearray(struct.pack('<4sBBqIII B',b'OggS',0,flag,gran,0,seq,0,len(lac))+lac+b''.join(pk)); struct.pack_into('<I',h,22,crc(h)); return bytes(h)
def go(raw,E,tot,A,tpl,out,gain):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i',raw,'-af',f'volume={gain}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled','-c:a','libvorbis','-q:a','6','-page_duration','1','e.ogg'],check=True)
    b=open('e.ogg','rb').read(); P,_=pages(b); pk=[]; g=[]
    cur=b''
    for p,gr,L,fl,n in P:
        ns=b[p+26]; q=p+27+ns; c=0
        for s in b[p+27:p+27+ns]:
            cur+=b[q:q+s]; q+=s
            if s<255: pk.append(cur); cur=b''; c+=1
        assert c<=1 or not g or gr==0,(c,len(pk)); 
        g+=[None]*(c-1)+[gr] if c else []
    hd,au,ag=pk[:3],pk[3:],g[3:]; assert hd[0][1:7]==b'vorbis' and hd[2][:1]==b'\5'; print('packets',len(au),'none',ag.count(None),'serial',b[14:18])
    Lp=tot-E; pos={x:i for i,x in enumerate(ag) if x is not None}; best=[x for x in pos if x>A+48000*3 and x+Lp in pos and x+Lp<=tot]; assert best,'no loop pair'
    a=best[0]; ia=pos[a]+1; ib=pos[a+Lp]+1; print('loop',a/48000,(a+Lp)/48000,len(best)); au=au[:ib]
    H=page([hd[0]],0,0,2)+page(hd[1:],0,1,0); D=b'';tab=[];k=0;sq=2;ls=0
    while k<ib:
        if k==ia: ls=len(D)
        j=k;n=0
        while j<ib and not(j==ia and j>k) and n+len(au[j])<=4400 or j==k: n+=len(au[j]); j+=1
        tab.append(len(D)); D+=page(au[k:j],ag[j-1],sq,4 if j==ib else 0); sq+=1; k=j
    assert ls
    t=bytearray(open(tpl,'rb').read()); o=struct.unpack_from('<I',t,0x3c)[0]; e=struct.unpack_from('<I',t,o)[0]
    ex=struct.pack('<4B2If5I'.replace('5I','4I'),2,32,0,0,0,128,0.1,4*len(tab),len(H),len(hd[1]),0)+struct.pack(f'<{len(tab)}I',*tab)+H; ex+=b'\0'*(0)
    s=bytes(t[:e])+struct.pack('<8I',len(D),2,48000,6,ls,len(D),len(ex),0)+ex+D; s+=b'\0'*(-len(s)%16); s=bytearray(s); struct.pack_into('<I',s,16,len(s)); open(out,'wb').write(s); open('chk.ogg','wb').write(H+D); print(out,len(s),'pages',len(tab))
if __name__=='__main__':
    n,out,gain=sys.argv[1:4]; E,tot=map(int,open(f'm{n}.loop').read().split()); go(f'm{n}.f32',E,tot,2*E-tot,'/home/user/DrivePlandoOST/bgm/music086.win32.scd',out,gain)
