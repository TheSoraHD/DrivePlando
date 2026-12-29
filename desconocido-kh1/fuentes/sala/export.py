# KH1 pc13 -> neutral binary for the map builder
import sys,os,struct,glob,numpy as np
sys.path.insert(0,'/home/user/gaithern/kh1-evdl-tools/map'); sys.path.insert(0,'/tmp/w')
import map_format as mf, map_textures as mt, kcol
from PIL import Image
OUT='/home/user/kh1boss/room/'; Z0=4425.0
M=mf.load_map('/tmp/w/kh1/pc00_10.bin'); S={s.name:s for s in M.sections}
REM='/tmp/w/rem/pc00_10.img/'; BASE=0x5d00
EX={0x100000:'24e65',0x110000:'25e65',0x120000:'26e65'}
def hdimg(sec,pg,pi):
    if sec=='sky0': return None
    a=pg.address
    if a in EX and not pg.high_flag: p='/tmp/w/rem/pc00_10.bin/-%s%x.dds'%(EX[a],pi)
    else: p=REM+'-%x.dds'%(pg.pixel_offset()+BASE+pi)
    return Image.open(p).convert('RGBA') if os.path.exists(p) else None
mats=[];key={};tris=[]
def sec_faces(name,groups):
    s=S[name]; P=mt.decode_section_pages(s)
    for g in s.groups:
        if name=='map' and int(g.group_value) not in groups: continue
        for sm in g.submeshes:
            if not sm.triangles: continue
            w=sm.wrap; u0,us=w.u_span(); v0,vs=w.v_span()
            k=(name,sm.page_index,sm.palette_index,u0,us,v0,vs,g.translucent)
            if k not in key:
                key[k]=len(mats); im=P[sm.page_index][sm.palette_index]; c=im.crop((u0,v0,u0+us,v0+vs))
                hd=hdimg(name,s.pages[sm.page_index],sm.palette_index); err=None
                if hd is not None:
                    q=hd.width/us
                    if hd.height/vs!=q: q=hd.width/im.width; hd=hd.crop([int(t*q) for t in (u0,v0,u0+us,v0+vs)])
                    a=np.asarray(hd.resize(c.size,Image.BOX),float)[...,:3]; b=np.asarray(c,float)[...,:3]; err=round(float(np.abs(a-b).mean()),1)
                n=len(mats); assert max(us,vs)<=512
                c.save(OUT+'tex/%03d.png'%n)
                (hd if hd is not None else c.resize((us*4,vs*4),Image.LANCZOS)).save(OUT+'hd/%03d.png'%n)
                print(n,k,'hd',hd.size if hd is not None else None,'err',err)
                mats.append((k,us,vs,int(g.translucent)))
            m=key[k]
            for t in sm.triangles:
                vv=[]
                for i in t:
                    x,y,z=sm.positions[i]; u,v=sm.uvs[i]
                    u=(u*w.texture_width-u0)/us; v=(v*w.texture_height-v0)/vs
                    c=sm.colors[i] if sm.colors else (.5,.5,.5,1)
                    vv.append((x,y,z-Z0,u,v,*[int(round(q*r)) for q,r in zip(c,(256,256,256,128))]))
                tris.append((m,vv))
sec_faces('map',{21}); nmap=len(tris); sec_faces('sky0',None)
print('tris',nmap,len(tris)-nmap,'mats',len(mats))
with open(OUT+'room.bin','wb') as f:
    f.write(struct.pack('<I',len(mats)))
    for k,us,vs,t in mats: f.write(struct.pack('<4i',us,vs,t,1 if k[0]=='sky0' else 0))
    f.write(struct.pack('<I',len(tris)))
    for m,vv in tris:
        f.write(struct.pack('<i',m))
        for v in vv: f.write(struct.pack('<5f4B',*v[:5],*[min(255,c) for c in v[5:]]))
def col(which):
    h,V,N,F=kcol.load('/tmp/w/kh1/pc00_10.bin',which); out=[]
    for f in F:
        attr=f[6]
        if which=='A' and attr not in (0,130): continue
        if which=='B' and attr not in (13,): continue
        p=[V[i] for i in f[:4] if i>=0]
        if min(q[2] for q in p)<1900: continue
        out.append((f,[(a,b,c-Z0) for a,b,c in p],N[f[4]]))
    return out
with open(OUT+'col.bin','wb') as f:
    for w in 'AB':
        L=col(w); f.write(struct.pack('<I',len(L))); import collections
        print(w,len(L),collections.Counter((q[0][6],q[0][8],q[0][9]) for q in L))
        for q,p,n in L:
            # winding check vs. stored normal
            a=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0])); 
            f.write(struct.pack('<IIIi',q[6],q[8],q[9],len(p))); 
            for v in p: f.write(struct.pack('<3f',*v))
        d=[np.sign(np.dot(np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0])),n[:3])) for q,p,n in L]; print('winding',collections.Counter(d))
        fl=[(n[1],p[0]) for q,p,n in L if abs(n[1])>8000 and abs(p[0][1])<60]; print('floor normals',collections.Counter(np.sign(a) for a,_ in fl))
