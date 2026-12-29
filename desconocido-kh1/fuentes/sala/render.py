import struct,sys,numpy as np
from PIL import Image
def loadmap(path,texdir):
    d=open(path,'rb').read(); n=struct.unpack_from('<I',d,4)[0]; E={}
    for i in range(n):
        t,dup,nm,o,s=struct.unpack_from('<HH4sII',d,16+i*16); E[t]=(o,s)
    b=E[4][0]+0x90; ty,bg,at,nx,cnt,sh,tc,oc,o1,o2=struct.unpack_from('<IIIIHHHHII',d,b); out=[]
    for i in range(cnt):
        dma,tex,f1,pr,tr,f2,f3,pc=struct.unpack_from('<IhHhhBBh',d,b+0x20+i*16)
        tag=b+dma; q,_,adr=struct.unpack_from('<HHI',d,tag)
        p=b+adr if (d[tag+3]>>4)==3 else tag+16
        end=p+q*16
        mem={}; mask=0; o=p
        if (d[tag+3]>>4)!=3: o=tag+8
        top=[0]*0; M=bytearray(1024*16)
        while o<end:
            imm,num,cmd=struct.unpack_from('<HBB',d,o); o+=4; cmd&=0x7f
            if cmd==0x20: mask=struct.unpack_from('<I',d,o)[0]; o+=4
            elif cmd in(0x30,0x31): o+=16
            elif cmd in (0,1,2,3,4,5,6,7,0x10,0x11,0x13,0x17): 
                if cmd==0x17: break
            elif cmd>=0x60:
                vn=((cmd>>2)&3)+1; vl=[4,2,1][cmd&3]; m=cmd&0x10; a=imm&0x3ff
                for k in range(num):
                    for c in range(4):
                        if c<vn or vn==1:
                            z=o+(k*vn+(c if vn>1 else 0))*vl
                            if m and (mask>>(2*c))&3: continue
                            raw=d[z:z+vl]; v=raw if vl==4 else (struct.pack('<i',struct.unpack('<h',raw)[0]) if vl==2 else struct.pack('<I',raw[0]))
                            M[(a+k)*16+c*4:(a+k)*16+c*4+4]=v
                o+=(num*vn*vl+3)//4*4
            else: raise Exception(hex(cmd))
        h=struct.unpack_from('<16I',M,0); nv,ov,nc,oc_,np_,op=h[4],h[5],h[8],h[9],h[12],h[13]
        st=[]
        for k in range(nv):
            u,v,ix,fl=struct.unpack_from('<4i',M,(ov+k)*16); c=struct.unpack_from('<4I',M,(oc_+k)*16); P=struct.unpack_from('<3f',M,(op+ix)*16)
            st.append((P,(u/4096,v/4096),c)); 
            if fl==0x20: out.append((tex,f3&1,[st[-3],st[-2],st[-1]]))
            elif fl==0x30: out.append((tex,f3&1,[st[-2],st[-3],st[-1]]))
    return out,tc
def render(tris,texs,eye,at,W=960,H=540,fov=60,cull=True):
    eye=np.array(eye,float); f=np.array(at,float)-eye; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f)
    k=H/2/np.tan(np.radians(fov/2)); img=np.zeros((H,W,3)); img[:]=(255,0,255); Z=np.full((H,W),1e18); near=10
    for tex,al,t in sorted(tris,key=lambda q:q[1]):
        A=[]
        for P,uv,c in t:
            e=np.array(P)-eye; A.append(np.array([e@r,e@u,e@f,*uv,*c],float))
        poly=[]; 
        for a,b in zip(A,A[1:]+A[:1]):
            if a[2]>near: poly.append(a)
            if (a[2]>near)!=(b[2]>near): poly.append(a+(b-a)*(near-a[2])/(b[2]-a[2]))
        for j in range(1,len(poly)-1):
            T=[poly[0],poly[j],poly[j+1]]; S=[(W/2+q[0]/q[2]*k,H/2-q[1]/q[2]*k) for q in T]
            ar=(S[1][0]-S[0][0])*(S[2][1]-S[0][1])-(S[1][1]-S[0][1])*(S[2][0]-S[0][0])
            if abs(ar)<1e-6 or (cull and ar>0): continue
            x0,x1=int(max(0,min(s[0] for s in S))),int(min(W-1,max(s[0] for s in S)))+1; y0,y1=int(max(0,min(s[1] for s in S))),int(min(H-1,max(s[1] for s in S)))+1
            if x0>=x1 or y0>=y1: continue
            X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
            def e(a,b): return ((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/ar
            w=np.stack([e(S[1],S[2]),e(S[2],S[0]),e(S[0],S[1])]); ins=(w>=0).all(0)
            iz=sum(w[i]/T[i][2] for i in range(3)); z=1/np.where(iz>0,iz,1); ok=ins&(z<Z[y0:y1,x0:x1])
            if not ok.any(): continue
            at_=[sum(w[i]*T[i][n]/T[i][2] for i in range(3))*z for n in range(3,9)]
            tx=texs[tex]; hh,ww=tx.shape[:2]; c=tx[(np.floor(at_[1][ok]*hh).astype(int))%hh,(np.floor(at_[0][ok]*ww).astype(int))%ww]
            col=np.clip(c[:,:3]*np.stack([q[ok] for q in at_[2:5]],1)/128,0,255); a=c[:,3]/255*np.clip(at_[5][ok]/128,0,1) if al else np.ones(len(c))
            sub=img[y0:y1,x0:x1]; sub[ok]=sub[ok]*(1-a[:,None])+col*a[:,None]
            if not al: Z[y0:y1,x0:x1][ok]=z[ok]
    return Image.fromarray(img.astype('uint8'))
if __name__=='__main__':
    import glob
    R='/home/user/kh1boss/room/'; tris,tc=loadmap(R+'room.map',None); print(len(tris),tc)
    texs=[np.asarray(Image.open(R+'hd/%03d.png'%int(i)).convert('RGBA')) for i in open(R+'order.txt').read().split()]
    ims=[render(tris,texs,e,a,640,360) for e,a in (((0,150,1500),(0,500,-1500)),((0,150,-1500),(0,500,1500)),((-1500,150,0),(1500,500,0)),((0,1900,1900),(0,0,-200)))]
    o=Image.new('RGB',(1280,720)); [o.paste(q,(i%2*640,i//2*360)) for i,q in enumerate(ims)]; o.save('/tmp/w/room.png')
