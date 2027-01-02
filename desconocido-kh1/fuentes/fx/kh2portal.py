"""KH2's corridor of darkness (effect 0 of eh_event_301.pax, sent by Svenchu) in place of effect N of a scene PAX.
usage: kh2portal.py EH_EVENT_301.pax FOLDER_OF_ITS_HD_TEXTURES SCENE.pax N X Z YAW PNG_FOLDER"""
import struct,sys,os,shutil,math
u=lambda d,o,f='I':struct.unpack_from('<'+f,d,o)
SCALE=.698      # the one that the game itself uses in event 301
BAGS=(30,31,32); DEPTH=-.08      # the inside of the portal is three bags 309 units deep that show from the back and the side (captures of tests 33 and 34): almost flat, and turned so that the mouth looks along +z in the game
def block(f):
    d=open(f,'rb').read(); d=d[u(d,12)[0]:]; n=u(d,12)[0]; r=u(d,16,'8I'); assert n==1 and u(d,48)[0]==1 and r[2]==0 and u(d,52)[0]==r[0]
    b=bytearray(d[r[0]:]); B=u(b,8+4*r[1])[0]+0x110; el=u(b,B+12)[0]; done=[]
    for i,h in enumerate(u(b,B+el+4,f'{u(b,B+el)[0]}I')):
        for j in range(u(b,B+h+0x26,'h')[0]):
            pid,ps,ec,pp,_=u(b,B+h+0x28+16*j,'IHHII')
            if pid in(28,36,40,213) or i in BAGS and pid in(30,38,42,212,215):     # z of every position; z of the scale of the bags
                for k in range(ec):
                    q=B+pp+k*ps+12; v=u(b,q,'f')[0]
                    if v: struct.pack_into('<f',b,q,v*DEPTH); done.append((i,pid))
    assert sorted(set(x for x,_ in done if x in(1,34,*BAGS)))==[1,*BAGS,34]; return bytes(b),r
def textures(d,p): q=p+4; q+=4*u(d,q)[0]+4; return u(d,q)[0]
def dpx(rows,blk):     # rows: [block number, offset inside, effect number, ...]
    h=16+32*len(rows)+4+4*len(blk); h+=-h%16; off=[]; t=h
    for c in blk: t+=-t%16; off.append(t); t+=len(c)
    o=struct.pack('<4I',0x82,0,0,len(rows))+b''.join(struct.pack('<8I',off[r[0]],*r[1:]) for r in rows)+struct.pack(f'<{len(blk)+1}I',len(blk),*off)
    for c,a in zip(blk,off): o=o.ljust(a,b'\0')+c
    return o+b'\0'*(-len(o)%16)
def scene(src,hd,pax,N,x,z,yaw,png):
    c=open(pax,'rb').read(); D=u(c,12)[0]; head=bytearray(c[:D]); d=c[D:]; n=u(d,12)[0]; R=[list(u(d,16+32*i,'8I')) for i in range(n)]; o=16+32*n; P=u(d,o+4,f'{u(d,o)[0]}I'); Z=P[1:]+(len(d),)
    g=[r for r in R if r[2]==N]; assert len(g)==1 and P[-1]==g[0][0] and sum(r[0]==P[-1] for r in R)==1     # its block is the last one and nobody else uses it
    old=sum(textures(d,p) for p in P[:-1]); new,nr=block(src); blk=[d[p:q] for p,q in zip(P,Z)][:-1]+[new]
    rows=[[len(P)-1,nr[1],N,*nr[3:]] if r is g[0] else [P.index(r[0]),*r[1:]] for r in R]
    e=[i for i in range(u(c,8)[0]) if u(head,16+80*i,'H')[0]==N]; assert len(e)==1; struct.pack_into('<9f',head,16+80*e[0]+28,x,-3,z,0,math.remainder(math.radians(yaw),2*math.pi),0,SCALE,SCALE,SCALE)
    open(pax,'wb').write(bytes(head)+dpx(rows,blk)); have=sorted(int(f[1:-4]) for f in os.listdir(png)); base=len(have); print('textures before',base,'in the kept blocks',old,have)
    for i in range(4): shutil.copyfile(f'{hd}/-{i}.dds',f'{png}/-{base+i}.dds')
if __name__=='__main__': a=sys.argv[1:]; scene(a[0],a[1],a[2],int(a[3]),float(a[4]),float(a[5]),float(a[6]),a[7])
