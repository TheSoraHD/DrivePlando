import sys,os,glob,re,numpy as np,collections
sys.path.insert(0,'/home/user/gaithern/kh1-evdl-tools/map')
import map_format as mf, map_textures as mt
from PIL import Image
m='10'; M=mf.load_map('kh1/pc00_%s.bin'%m); s=M.sections[0]; pages=mt.decode_section_pages(s)
hd=collections.defaultdict(dict)
import struct
base=struct.unpack_from('<I',open('kh1/pc00_%s.img'%m,'rb').read(),0x18)[0]
for f in glob.glob('rem/pc00_%s.img/-*.dds'%m):
    n=os.path.basename(f)[1:-4]
    if not re.fullmatch('[0-9a-f]+',n): print('skip',n);continue
    v=int(n,16); hd[(v-base)&~0xff][v&0xff]=f
mats=collections.OrderedDict()
for g in s.groups:
    for sm in g.submeshes:
        w=sm.wrap
        if w is None:
            print("nowrap",g.table_index,len(sm.triangles),g.group_value,sm.positions[:1]); continue
        k=(sm.page_index,sm.palette_index,*w.u_span(),*w.v_span(),w.texture_width,w.texture_height,w.mode_u,w.mode_v)
        mats.setdefault(k,[0,set()]); mats[k][0]+=len(sm.triangles); mats[k][1].add(int(g.group_value))
for k,v in sorted(mats.items()):
    pg=s.pages[k[0]]; adr=pg.address
    im=pages[k[0]][k[1]]; c=im.crop((k[2],k[4],k[2]+k[3],k[4]+k[5]))
    res=[]
    for i,f in sorted(hd.get(adr,{}).items()):
        H=Image.open(f).convert('RGBA')
        for nm,box,tgt in (('page',(k[2],k[4],k[2]+k[3],k[4]+k[5]),im.size),('crop',(0,0,k[3],k[5]),(k[3],k[5]))):
            sx=H.width/tgt[0]; sy=H.height/tgt[1]
            if sx!=sy or sx not in(1,2,4,8): continue
            h=H.crop([int(q*sx) for q in box]).resize(c.size,Image.BOX)
            e=np.abs(np.asarray(h,float)[...,:3]-np.asarray(c,float)[...,:3]).mean()
            res.append((round(e,1),i,nm,sx))
    res.sort(); print(k,hex(adr),v[0],sorted(v[1]),'ncand',len(hd.get(adr,{})),[Image.open(f).size for f in hd.get(adr,{}).values()][:1],res[:3])
