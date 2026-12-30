"""KH1 effect block (DPX inside xa_ex_3010.mdls) -> KH2 PAX, plus one PNG per texture canvas in the order the PC version expects."""
import struct,sys,math,os,json
from PIL import Image
sys.path.insert(0,'/tmp/w')
from prog import load,u
from dpx import Dpx
from lsbar import bar
SRC,BASE,OUT=sys.argv[1:4]; PNG,SAFE=sys.argv[5],int(sys.argv[6]); USE=[int(v) for v in sys.argv[4].split(',')]   # KH1 effect numbers to keep; the new number is the position in this list
SCN=json.loads(os.environ.get('SCN','null'))   # scene mode: {effect: [x,y,z,rot degrees]} for the ones placed in the room; writes a raw .pax
d=load(SRC); x=Dpx(d)
al=lambda b,n=16: b+b'\0'*(-len(b)%n)
heads={}; dp=[]; where={}
ends=x.dpd[1:]+(len(d),)
KNOWN={65,67,75,77,84,91,96,105,106,117,155,160,177,183,184,200,208,241,9,28,29,30,31,36,37,38,39,40,41,42,43,48,49,51,63,64,66,87,90,92,93,94,112,113,115,116,124,125,126,129,133,137,139,142,157,172,174,201,202,211,213,214,215,216,217,219,238}; off_=[]
def pdata(b,o,n,key):
    """one particle data block, header made neutral, parameters grown where KH2 has more fields"""
    heads[key]=(u(b,o+0x80,'3f'),u(b,o+0x90,'3i'),u(b,o+0xa0,'3f'),b[o+0xf8:o+0xfc],u(b,o+0x104,'I')[0],u(b,o+0x108,'f')[0],u(b,o+0x110,'2I'))
    c=bytearray(b[o:n]); struct.pack_into('<4f4i4f',c,0x80,0,0,0,u(c,0x8c,'f')[0],0,0,0,0,1,1,1,u(c,0xac,'f')[0])
    c[0xfa]=0; struct.pack_into('<HHfIf',c,0xfc,0,0,0,0,0)
    B=0x110; el=u(c,B+12)[0]; grow=False
    for h in u(c,B+el+4,f'{u(c,B+el)[0]}I'):
        for j in range(u(c,B+h+0x26,'h')[0]):
            a=B+h+0x28+16*j; pid,ps,ec,pp,uv=u(c,a,'IHHII'); assert pid!=200,('program 200',key); assert ec==0 or B+pp+ps*ec<=n-o,(key,pid)
            if pid==201:         # KH2 added two fields at the end of these parameters
                new=b''.join(bytes(c[B+pp+i*ps:B+pp+(i+1)*ps])+b'\0'*8 for i in range(ec))+u(c,B+pp+ps*ec,'4s')[0]   # the word after the last record must stay: the game compares it with the clock (0xfffff000 = never)
                assert new[-4:]==b'\0\xf0\xff\xff',(key,new[-4:])
                c+=b'\0'*(-len(c)%16); struct.pack_into('<IHHI',c,a,pid,ps+8,ec,len(c)-B); c+=new; grow=True
    for h in u(c,B+el+4,f'{u(c,B+el)[0]}I'):      # an emitter whose model number is 'none' draws nothing: keep it asleep
        for j in range(u(c,B+h+0x26,'h')[0]):
            pid,ps,ec,pp,uv=u(c,B+h+0x28+16*j,'IHHII')
            if pid in(218,219) and u(c,B+pp+4)[0]==0xffff: struct.pack_into('<I',c,B+h+16,0x7fffffff); off_.append((key,'none'))
    if SAFE:          # emitters with programs or models unlike anything seen in KH2 never start (KH2 marks its own spawned emitters the same way)
        for h in u(c,B+el+4,f'{u(c,B+el)[0]}I'):
            P=[u(c,B+h+0x28+16*j,'IHHII') for j in range(u(c,B+h+0x26,'h')[0])]
            big=[1 for pid,ps,ec,pp,uv in P if pid in(133,137,138,139,218,219) and (mverts+[0]*0x10000)[u(c,B+pp+4)[0]]>1408]
            odd={q[0] for q in P}-KNOWN
            if odd or big: struct.pack_into('<I',c,B+h+16,0x7fffffff); off_.append((key,sorted(odd),len(big)))
    if key[0]==dbeam[0] and key[1]==dbeam[1]:   # the laser rain. KH1 draws it along -Y; KH2's set_dir points +Z. The models themselves are turned (turnmodels), so only the scales and the far glow change axis
        k_=0
        for h in u(c,B+el+4,f'{u(c,B+el)[0]}I'):
            Q=[u(c,B+h+0x28+16*j,'IHHII') for j in range(u(c,B+h+0x26,'h')[0])]
            if not any(q[0]==219 for q in Q):
                struct.pack_into('<I',c,B+h+16,0x7fffffff)   # the spot at the far end, behind the walls: its texture is now the solid one of the cores
                continue
            glow=k_==0; k_+=1; w=1. if glow else 1.7      # KH1's glow is a flat ribbon lying on its side, almost invisible from Sora's height: the same size both ways here. The two thin cores are wider
            col=[(110,140,254),(210,200,254),(180,205,254)][k_-1]   # test 20: only two faint stripes were seen in the game. KH1's own colours are dim, and so are its textures (see beamtex)
            for pid,ps,ec,pp,uv in Q:
                if pid in(212,215):
                    for i in range(ec):
                        X,Y,Z=u(c,B+pp+i*ps+4,'3f'); struct.pack_into('<3f',c,B+pp+i*ps+4,X*w,(X if glow else Z)*w,Y)
                if pid==43: struct.pack_into('<3H',c,B+pp+4,*[v*128 for v in col])
                if pid==219 and glow:                 # plain addition, as KH1 writes in the two cores
                    v=u(c,B+pp+4+28,'I')[0]; assert v==0x200ff,hex(v); struct.pack_into('<I',c,B+pp+4+28,0x20048)
        assert k_==3
    # 115 blends with what is already in the alpha of the screen: in KH2 the laser rain only showed over the sphere (test 18). 113 is the plain additive one
    for h in u(c,B+el+4,f'{u(c,B+el)[0]}I'):
        for j in range(u(c,B+h+0x26,'h')[0]):
            pid,ps,ec,pp,uv=u(c,B+h+0x28+16*j,'IHHII')
            if pid==115: assert (ps,ec)==(4,1); struct.pack_into('<I',c,B+h+0x28+16*j,113); blend.append(key)
        if key[:2]==dbeam[:2] and u(c,B+h+24,'2I')==(0xfffff000,0xfffff000): struct.pack_into('<2I',c,B+h+24,0x1000,0x2000)
    if grow: struct.pack_into('<I',c,0xf0,(u(c,0xf0)[0]*5//4+1024)&~15)
    return al(bytes(c))
# KH1 effects also draw from textures shared by the whole game; KH2 keeps its own copies elsewhere. The pairs come from effect
# data that is byte for byte equal in the released mod KH1Keyblades-With-Effects, except the last one, which is a guess.
COMMON={(0x3600,0x3d00):0x4005c68661312a00,(0x3760,0x3d08):0x4005c3059d30ac60,(0x3760,0x3d04):0x4005c185dd30ac80,
        (0x37c0,0x3d10):0x4005c0859d30ac60,(0x3700,0x3d14):0x4005c3859d30ad00}
from collections import Counter
swapped=Counter()
def vram(b,texs):
    """KH1 keeps effect textures at 0x3800 and palettes at 0x3d40; KH2 uses 0x3000 and 0x3e00. Moves every GS TEX0 that names one of them."""
    keys=set()
    for t in texs: v=u(b,t+16,'Q')[0]; keys.add((v&0x3fff,(v>>37)&0x3fff)); assert u(b,t,'HH')==(v&0x3fff,(v>>37)&0x3fff)
    n=0
    for a in range(0,len(b)-7,8):
        v=u(b,a,'Q')[0]; k=(v&0x3fff,(v>>37)&0x3fff)
        if k in COMMON and (v>>20)&0x3f==0x13 and v>>61==2: struct.pack_into('<Q',b,a,COMMON[k]); swapped[hex(k[0])+'/'+hex(k[1])]+=1; continue
        if k in keys and (v>>20)&0x3f in(0,0x13,0x14) and 0<((v>>14)&0x3f)<=8 and 4<=((v>>26)&15)<=9 and 4<=((v>>30)&15)<=9:
            v=(v&~0x3fff&~(0x3fff<<37))|(k[0]-0x800)|((k[1]+0xc0)<<37); struct.pack_into('<Q',b,a,v); n+=1
    for t in texs: struct.pack_into('<HH',b,t,u(b,t,'H')[0]-0x800,u(b,t+2,'H')[0]+0xc0)
    return n
def along(r):   # the rotation followed by a quarter turn about Y (vectors are rows: X, then Y, then Z)
    import numpy as np
    rx=lambda a:np.array([[1,0,0],[0,math.cos(a),math.sin(a)],[0,-math.sin(a),math.cos(a)]]); ry=lambda a:np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]]); rz=lambda a:np.array([[math.cos(a),math.sin(a),0],[-math.sin(a),math.cos(a),0],[0,0,1]])
    full=lambda q:rx(q[0])@ry(q[1])@rz(q[2]); M=full(r)@ry(math.pi/2)
    if abs(r[2])<1e-6: o=[r[0],r[1]+math.pi/2,0.]
    else: y=math.asin(max(-1,min(1,-M[0,2]))); o=[math.atan2(M[1,2],M[2,2]),y,math.atan2(M[0,1],M[0,0])]
    assert abs(full(o)-M).max()<1e-3,(r,o); return o
mverts=[]; blend=[]
eff={e[2]:(x.dpd.index(e[0]),e[1],e[4],e[5]) for e in x.eff}
dbeam=eff[33][:2] if SCN is None else (-1,-1)
# 133 = the laser rain built from parts already seen working in KH2: the emitters of the thrown orb (26) and the textures of its block, with KH1's own beam shape (test 24)
NB=133; orb=eff[26][:2] if SCN is None else (-1,-1); KB=1000
if SCN is None: eff[NB]=(orb[0],KB,eff[33][2],eff[33][3])
def beamdata(c,model):
    c=bytearray(c); B=0x110; el=u(c,B+12)[0]; H=u(c,B+el+4,f'{u(c,B+el)[0]}I')
    # emitter: colour (0-255), width, twist
    LOOK={0:((70,130,255),5.2),6:((120,190,255),2.6),7:((255,255,255),1.7)}
    for j,h in enumerate(H):
        if j not in LOOK: struct.pack_into('<I',c,B+h+16,0x7fffffff); continue
        col,w=LOOK[j]; seen=set()
        for q in range(u(c,B+h+0x26,'h')[0]):
            pid,ps,ec,pp,uv=u(c,B+h+0x28+16*q,'IHHII'); a=B+pp+4; seen.add(pid)
            if pid in(211,213,214): assert ec==1; struct.pack_into('<3I',c,a,0,0,0)
            if pid==215: assert ec==1; struct.pack_into('<3f',c,a,w,w,12.)
            if pid==43: assert ec==1; struct.pack_into('<4H',c,a,*[v*128 for v in col],0x4000)
            if pid==219: v=u(c,a,'9I'); assert v[7]==0x20048 and v[8]==0,(j,v); struct.pack_into('<9I',c,a,model,0,0,0,0,0,0,0x20048,0)
        assert {43,113,213,214,215,216,217,219}<=seen,(j,seen)
    return bytes(c)
def beammodel(tex):   # KH1's crossed ribbons of the halo, turned to +Z, drawn with the soft round glow of the orb: its middle row, from the centre to the edge
    p,q=x.dpd[dbeam[0]],ends[dbeam[0]]; b=d[p:q]; r=4; L=[]
    for k in range(5): n=u(b,r)[0]; L.append(u(b,r+4,f'{n}I')); r+=4+4*n
    m=bytearray(b[L[3][1]:L[3][2]]); va,na=u(m,24,'2I'); cnt=u(m,34,'H')[0]; fa=u(m,20)[0]; assert na-va==6*cnt and cnt==294
    for a in range(16+va,16+va+12*cnt,6): X,Y,Z=u(m,a,'3h'); struct.pack_into('<3h',m,a,X,Z,-Y)
    k=0
    for a in range(16+fa,16+va-7,4):
        v=u(m,a,'Q')[0]
        if v>>61==2 and (v>>20)&0x3f==0x13 and v&0x3fff==0x3880: struct.pack_into('<Q',m,a,tex); k+=1
    n=0
    for a in range(16+fa+36,16+va-3,4):
        U,V=u(m,a,'2H')
        if U in(0x17a0,0x1040) and 0x1000<=V<=0x2000: struct.pack_into('<2H',m,a,0x1400 if U==0x1040 else 0x17e0,0x1800); n+=1
    assert k==1 and n==4*u(m,32,'H')[0],(k,n,u(m,32,'H')); return bytes(m)
for di,(p,q) in enumerate(zip(x.dpd,ends)):
    ks=[eff[n][1] for n in USE if eff[n][0]==di and n!=NB]
    if not ks: continue
    b=bytearray(d[p:q]); r=4; L=[]
    for k in range(5): n=u(b,r)[0]; L.append(u(b,r+4,f'{n}I')); r+=4+4*n
    etc=u(b,r,'4I'); first=min(o for l in L[1:] for o in l) if any(L[1:]) else len(b)
    assert max(L[0])<first; bounds=list(L[0])+[first]
    n=vram(b,L[1])
    if di==dbeam[0] and SCN is None:   # beamtex: the clouds of the cores become solid, and the halo reaches a full tone at its centre (it only uses the dark half of its gradient)
        for j_,t_ in enumerate(L[1][:2]):
            w_,h_=u(b,t_+12,'2h'); P_=t_+32+w_*h_
            for i_ in range(256):
                R_,G_,B_,A_=b[P_+4*i_:P_+4*i_+4]; f_=(lambda v:int(130+v*.49)) if j_==0 else (lambda v:min(255,int(v*3)))
                b[P_+4*i_:P_+4*i_+4]=bytes([f_(R_),f_(G_),f_(B_),128])
    if di==dbeam[0] and SCN is None:   # turnmodels: (x,y,z) -> (x,z,-y), vertices and normals
        assert len(L[0])==1
        for m_ in L[3]:
            cnt=u(b,m_+34,'H')[0]; va,na=u(b,m_+24,'2I'); assert na-va==6*cnt
            ys=[]
            for t0 in(va,na):
                for i in range(cnt): X,Y,Z=u(b,m_+16+t0+6*i,'3h'); struct.pack_into('<3h',b,m_+16+t0+6*i,X,Z,-Y); ys.append(-Y)
            assert min(ys[:cnt])==0 and max(ys[:cnt])==166,(min(ys[:cnt]),max(ys[:cnt]))
    if di==orb[0] and SCN is None and NB in USE:
        t_=[u(b,o+16,'Q')[0] for o in L[1] if u(b,o,'2H')==(0x3020,0x3e04)]; assert len(t_)==1
        # the new shape goes right after the others, before the last block, as every KH2 file has them
        at_=L[4][0]; assert at_==min(L[4]) and at_>max(max(l) for l in L[1:4]) and at_%16==0
        m_=al(beammodel(t_[0])); b[at_:at_]=m_; L[3]=L[3]+(at_,); L[4]=tuple(o+len(m_) for o in L[4]); NM=len(L[3])-1
    body=bytes(b[first:])
    mverts[:]=[u(b,o+32,'H')[0] for o in L[3]]
    P=[pdata(b,bounds[k],bounds[k+1],(di,k)) for k in ks]
    if di==orb[0] and SCN is None and NB in USE: P.append(beamdata(pdata(b,bounds[orb[1]],bounds[orb[1]+1],(di,KB)),NM)); ks=ks+[KB]
    hl=4+20+4*(len(P)+sum(map(len,L[1:])))+16; hl+=-hl%16; hl+=16; off=[];t=hl
    for c in P: off.append(t); t+=len(c)
    sh=t-first; h=struct.pack('<I',0x96)+struct.pack(f'<{len(P)+1}I',len(P),*off)
    for l in L[1:]: h+=struct.pack(f'<{len(l)+1}I',len(l),*[o+sh for o in l])
    if L[1]: etc=(etc[0]-0x800,etc[1]-0x800,etc[2]+0xc0,etc[3]+0xc0)
    h+=struct.pack('<4I',*etc); out=al(h.ljust(hl,b'\0')+b''.join(P)+body); assert (sh%16)==0
    for i,k in enumerate(ks): where[di,k]=(len(dp),i)
    dp.append(out); print('dpd',di,'kept',ks,'size',len(b),'->',len(out),'TEX0 moved',n,'etc',[hex(v) for v in etc])
hd=16+32*len(USE)+4+4*len(dp); hd+=-hd%16; pre=b'\0'*64+b'\xff'*32
off=[];t=hd+len(pre)
for b in dp: off.append(t); t+=len(b)
o=struct.pack('<4I',0x82,0,0,len(USE))
rows=sorted((where[eff[n][:2]],i,n) for i,n in enumerate(USE))
for (a,k),i,n in rows: o+=struct.pack('<8I',off[a],k,i,0,eff[n][2],eff[n][3],0,0)
o=al(o+struct.pack(f'<{1+len(dp)}I',len(dp),*off)); assert len(o)==hd; dpx=o+pre+b''.join(dp)
# elements
WORLD={133,42,43,45,40,41,39,15,16,20,21,26,27,28,33,34,35,42,46,47,52,53,70,71}
KILL={18,44,50} # loops / long ones that must end with the motion
import json
SE=json.load(open('/home/user/kh1boss/se/fxse.json'))   # sound of each effect: bank * 1000 + index
els=[]
for new,n in enumerate(USE):   # number == position, as in every KH2 file seen
    (T,R,S,fl,bone,wait,ln)=heads[eff[n][:2]]; hit=eff[n][2]|eff[n][3]<<32
    start=bone&0x10000; pos=fl[2]; bb=bone&0xffff
    if SCN is not None and str(n) in SCN: q=SCN[str(n)]; T=tuple(q[:3]); R=(q[4]*65536/360 if len(q)>4 else 0,q[3]*65536/360,0); f=0; B=0
    elif SCN is None and (n in WORLD or hit): f=0; B=0
    else:
        f=1|0x200|0x40|(2 if start else 0)|(4 if pos else 0)|(0x20 if SCN is None and n in KILL else 0)
        if bb==0xffff or bb==0: B=16384
        elif bb==0x8001: B=16384; f|=0 if start else 4
        elif bb==0x8003: B=83; f|=4
        elif SCN is not None and bb==0x30: B=234; T=(0,0,0)   # Sora's keyblade hand
        else: assert bb&0xf000==0x1000 and (bb&0xfff)<203,hex(bone); B=bb&0xfff
    r=[a/65536*2*math.pi for a in R]
    if f and bb==0x8001 and (T[0] or T[2]):   # offset from the object's own frame: KH1 bosses face the other way, so the shields came out behind it
        T=(-T[0],T[1],-T[2]); r[1]+=math.pi; print('turned to the front',n,T)
    if B not in(0,16384,83,234) and bb&0xf000==0x1000:   # KH1 hangs effects from a hand with their Z axis along the arm; the bone of KH2 has its X axis there
        T=(T[2],T[1],-T[0]); r=along(r)
    els.append(struct.pack('<HHBBhQIfi13f',new,new,0,8 if f&0x40 else 0,B,hit,f,wait,SE.get(str(n),-1) if SCN is None else -1,*T,*r,*S,0,0,0,0)); assert len(els[-1])==80
    print(new,'KH1',n,'bone',B,'flags',hex(f),'hit',hex(hit),'wait',wait,'len',ln)
E_=b''.join(els); dbg=16+len(E_); pax=struct.pack('<4sIII',b'PAX_',dbg,len(els),dbg+128)+E_+(b'b_ex3010' if SCN is None else os.path.basename(OUT)[:-4].encode()).ljust(128,b'\0')+dpx
# PAX, a small sound bank that the PC version does not play (one silent sample) and the pointer to the real one (remastered file se/obj/se870)
smp=b'\0\x04'+b'\0'*14+b'\0\x01'+b'\0'*14; wd=struct.pack('<2sH7I',b'WD',870,48+len(smp),1,1,2,0,0,0)+struct.pack('<4I',48,0,0,0)
wd+=struct.pack('<4B2I2Hi4B8x',0,0,0,0,0,0,0xff,0x5fe6,0,0x7f,0x7f,0x7f,64)+smp; assert len(wd)==80+len(smp)
seb=struct.pack('<8s4H',b'ORIGIN',870,297,870,0)+b'se/obj/se870'.ljust(32,b'\0')
E3=[(18,b'b_ex',al(pax)),(32,b'wave',al(wd)),(31,b'se87',seb)]; o=16+16*len(E3); hd=struct.pack('<4s3I',b'BAR\1',len(E3),0,0); body=b''
for t,nm,c in E3: hd+=struct.pack('<HH4sII',t,0,nm,o+len(body),len(c)); body+=c
open(OUT,'wb').write(hd+body if SCN is None else al(pax))
# HD textures. The PC version draws effects only from remastered files, one per texture address, in Panacea's order. Canvas = area named by TEX0.
os.makedirs(PNG,exist_ok=True)
for f in os.listdir(PNG): os.remove(PNG+'/'+f)
n=0
def img(b,t):
    dbp,cbp,dbw,fmt,sx,sy,w,h=u(b,t,'8h'); assert fmt==0x13
    idx=b[t+32:t+32+w*h]; pal=b[t+32+w*h:][:1024]; P=[pal[4*i:4*i+4] for i in range(256)]; P=[P[(i&~0x18)|((i&8)<<1)|((i&16)>>1)] for i in range(256)]
    v=u(b,t+16,'Q')[0]
    return Image.frombytes('RGBA',(w,h),b''.join(P[i][:3]+bytes([min(255,P[i][3]*2)]) for i in idx)),(dbp,sx,sy),(1<<((v>>26)&15),1<<((v>>30)&15))
def save(im):   # uncompressed 32-bit DDS, the kind that the released effect mods use
    global n
    im=im.resize((im.width*2,im.height*2),Image.BICUBIC); w,h=im.size; r_,g_,b_,a_=im.split()
    hd=struct.pack('<4s7I44x',b'DDS ',124,0x100f,h,w,w*4,0,1)+struct.pack('<2I4s5I',32,0x41,b'\0'*4,32,0xff0000,0xff00,0xff,0xff000000)+struct.pack('<5I',0x1000,0,0,0,0)
    assert len(hd)==128; open(f'{PNG}/-{n}.dds','wb').write(hd+Image.merge('RGBA',(b_,g_,r_,a_)).tobytes()); n+=1
for b in dp:
    q=8+4*u(b,4)[0]; T=[img(b,t) for t in u(b,q+4,f'{u(b,q)[0]}I')]; g={}
    for z in T: g.setdefault(z[1][0],[]).append(z)
    for k in sorted(g):
        G=g[k]; shared=len({z[1][1:] for z in G})==len(G)
        for S in([G] if shared else [[z] for z in G]):
            c=Image.new('RGBA',S[0][2])
            for z in S: assert z[1][1]+z[0].width<=c.width and z[1][2]+z[0].height<=c.height; c.paste(z[0],z[1][1:])
            save(c)
print('blend 115 -> 113',blend); print('shared textures',dict(swapped)); print('disabled emitters',off_); print('pax',len(pax),'elements',len(els),'textures',n)
