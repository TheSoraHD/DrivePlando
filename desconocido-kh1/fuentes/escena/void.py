"""Black space above the room with the lines the Unknown 'says' (KH1 shows them blurred on black). Each still is a black card with the text baked in;
the camera shows a new one every tick (1/30 s), and the last one leads back to the first. Adds the cards to room.bin/tex.bin -> room14/."""
import struct,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
K='/home/user/kh1boss/'
# KH1's own Spanish texts: SP_pc13_ard3ea.binl, 0x181-0x191 and 0x15e-0x17f
LINES=['Uhm... Parece que tú también\neres especial.',
 'Me suena ese nombre.',
 'Me recuerdas a él.',
 'Que no estás completo.',
 'Te falta algo.',
 'Dame el gusto...',
 'de medir tus fuerzas.',
 'Impresionante.',
 'Va a ser muy divertido.',
 'Serías incapaz de entenderlo.\nDe momento.',
 'Hasta la próxima.',
 'Solo soy...',
 'un simple recipiente.']
WH=['¡Claro que sí! ¡Hagámoslo!',
 '¡Espera! ¿Qué es eso de ahí?',
 'Dicen que en la noche de\nla lluvia de meteoritos...',
 '¡No, una cosa negra enorme me\nha tragado!',
 'Un fruto del paopu...',
 '¿Entonces eres de otro mundo?',
 '¿Qué? ¡Ni se te ocurra!',
 'Me alegro de que estés bien,\nKairi.',
 'La llave espada...',
 '¿Los sincorazón?',
 'Quizá pueda encontrar a Riku\ny a Kairi...',
 'En todo caso, ella no es\nquien estáis buscando.',
 '¡Este es el poder de la llave\nespada!',
 'Ahora entiendo eso de la\n"fuerza del corazón".',
 '¡Eso, mis amigos!',
 'Siento lo que dije.',
 'Parece que no sales mucho,\n¿eh?',
 'Lo prometo.',
 'Estás loco. ¡Tarde o temprano\nse tragarán tu corazón!',
 'Por fin la he encontrado.',
 'Todavía no me lo creo.',
 'Conozco este sitio...',
 'No. No sin Kairi.',
 'Ahora sé que no necesito la\nllave espada.',
 'No necesito un arma.\n¡Mis amigos son mi poder!',
 '¡Devuélvele su corazón!',
 '¡No te llevarás el corazón\nde Kairi!',
 'Una llave espada que abre el\ncorazón de la gente... Quizá...',
 '¿Qué... qué me pasa?',
 'Caigo... caigo... en la\noscuridad.',
 'Kairi... Gracias.',
 'Y ahora, a por Riku.',
 'Aunque nos separemos, nunca\nmás estaremos solos.',
 'No te preocupes. Lo haré. Te lo prometo.']
POS=[(80,50),(230,-80),(-150,20),(-60,-110),(120,110),(-220,-40),(10,80),(200,20),(80,-40),(-200,100),(-100,-60),(180,-120),(30,-10),(-240,60),(160,-130),(-40,130),(100,0),(-180,-100),(220,70),(-90,40),(0,-70),(170,90),(-210,0),(60,-140),(-130,120),(210,-110),(-20,30),(140,60),(-230,-70),(90,-90),(-70,100),(-160,-20),(40,140),(0,0)]
POS=[(x,y) for (x,_),y in zip(POS,(50,-80,-20,110,-50,60,-90,20,-40,-10,-120,70,-70,-20,-130,30,80,-90,-110,10,-120,90,-80,0,-130,70,-70,100,-110,40,-80,70,-120,-10))]   # heights as in KH1's script
MOVE=[(0,3),(1,-4),(2,4),(-1,-8),(4,-2),(-1,4),(6,-2),(-1,2),(1,-4),(2,4),(10,-8),(2,-2),(-1,4),(6,-2),(-1,2),(3,-4),(7,2),(-1,0),(8,-4),(1,4)]
NV=20; D=1000.; H0=2*D*np.tan(np.radians(41/2)); W0=H0*16/9
SX,SY=2600.,1500.; BASE=(0.,-20000.,0.)   # raw coordinates (y down): 20000 above the room
def at(i,j): return (BASE[0]+(i-14)*SX,BASE[1]-j*SY,BASE[2])   # centre of a card
def card(l,v): return at(v,l)
# The flood of whispers: a new one every 5 ticks, each stays 20 ticks. One card per tick, as KH1's blur never stops (they were 38 stills of 5 ticks, 6 pictures a second: seen by Svenchu on 2027-01-02)
WT=12+36*5+9; WSTEP=[0]*12+[i for i in range(1,37) for _ in range(5)]+[37]*9; WC=16
def wcard(t): t=max(0,t-11); return at(NV+1+t%WC,t//WC)     # t = tick; the first 12 are one empty card
def camera(c): return (c[0],c[1],c[2]-D),c      # looks along raw +z
FI=Image.open(K+'scene/font/evt.png'); FA=np.asarray(FI,float); FG=Image.fromarray(np.clip(FA[...,0]*2*FA[...,3]/max(1,FA[...,3].max()),0,255).astype(np.uint8)); FW=open(K+'scene/font/evt.bin','rb').read(); FC=json.load(open(K+'scene/font/evt.json'))
GAP=3       # KH1's letters are thin, small, grey and far apart (video of 2027-01-01)
SCALE=.61; LIT=.72; TRAIL=.38
def text(txt,w,h,scale,lead=32):
    """white text in KH2's own scene letters (fontimage 'evt', 24x32 cells, twice the size in the remaster)"""
    L=txt.split('\n'); X=[[]for _ in L]; W=[]
    for a,l in enumerate(L):
        x=0
        for c in l:
            if c==' ': x+=9+GAP; continue
            g=FC[c]; X[a].append((x,g)); x+=FW[g]+GAP
        W.append(x)
    mw=max(W); big=Image.new('L',(mw*2+48,lead*2*len(L)+8))
    for a,l in enumerate(X):
        for x,g in l:
            q=FG.crop((g%21*48,g//21*64,g%21*48+FW[g]*2+4,g//21*64+64)); o=(int((mw-W[a])+x*2+8),a*lead*2+2); r=Image.new('L',big.size); r.paste(q,o); big=Image.fromarray(np.maximum(np.asarray(big),np.asarray(r)))
    sc=min(scale,(w-70)/big.width); big=big.resize((round(big.width*sc),round(big.height*sc)),Image.LANCZOS); im=Image.new('L',(w,h)); im.paste(big,((w-big.width)//2,(h-big.height)//2)); WIDTH[txt]=big.width/w
    return 255*(np.asarray(im,float)/255)**1.7
def blurred(txt,scale,w,h,q=1.6):
    """KH1's blur mixes every picture with the one before, moved a few pixels of a 512 wide screen. NV pictures, 1/30 s apart, that close a loop"""
    T=text(txt,w,h,scale); A=T; out=[]; E=np.zeros_like(T); E[8:-8,16:-16]=1; n=NV//2
    for k in range(2*NV):
        u=(k/2)%n; a=int(u); f=u-a; dx,dy=[MOVE[a][c]*(1-f)+MOVE[(a+1)%n][c]*f for c in(0,1)]
        for _ in range(2): A=np.maximum(T*.8,.88*np.roll(A,(round(dy*q*.6),round(dx*q*.6)),(0,1))*E)
        if k>=NV: out.append(np.clip(np.maximum(T*LIT,A*TRAIL),0,255))
    return out
WIDTH={}
CW,CH=816,144; AW=4096; PA=5*28     # pictures in one sheet
def atlases():
    S=[np.zeros((4096,AW)) for _ in range(-(-len(LINES)*NV//PA))]; uv={}
    for l,t in enumerate(LINES):
        for v,o in enumerate(blurred(t,SCALE,CW,CH)): n=l*NV+v; a,n=divmod(n,PA); x,y=n%5*CW,n//5*CH; S[a][y:y+CH,x:x+CW]=o; uv[l,v]=(a,x,y)
    B=[]; uw={}; x=y=hi=AW      # only the part of each picture that has something, in rows
    for i,t in enumerate(WH):
        o=blurred(t,SCALE,CW,CH); M=np.max(o,0)>2; r=np.where(M.any(1))[0]; c=np.where(M.any(0))[0]; y0,y1,x0,x1=max(0,r[0]-3),min(CH,r[-1]+4),max(0,c[0]-3),min(CW,c[-1]+4); w,h=x1-x0,y1-y0
        for v in range(NV):
            if x+w>AW: x=0; y+=hi; hi=0
            if y+h>4096: B.append(np.zeros((4096,AW))); x=y=hi=0
            B[-1][y:y+h,x:x+w]=o[v][y0:y1,x0:x1]; uw[i,v]=(len(B)-1,x,y,w,h,(x0+x1)/2-CW/2,(y0+y1)/2-CH/2); x+=w; hi=max(hi,h)
    return S,uv,B,uw
def quad(c,w,h,u0,v0,u1,v1,z=0):
    x,y,q=c; q+=z; P=[(x-w/2,y-h/2,u0,v0),(x+w/2,y-h/2,u1,v0),(x+w/2,y+h/2,u1,v1),(x-w/2,y+h/2,u0,v1)]; o=[]
    P=[(a,b,q,u,v) for a,b,u,v in P]
    for t in((0,1,2),(0,2,3)): o.append([P[i] for i in t]); o.append([P[i] for i in t[::-1]])
    return o
def dusk(d,m=18,f=(.22,.16,.26)):
    """KH1's sky (material 18) shows through the gaps of the roof at full light: flat salmon patches. Dimmed to the light of the hall"""
    r=np.frombuffer(d,np.uint8).reshape(-1,76).copy(); k=r[:,:4].copy().view('<i4')[:,0]==m; assert k.sum()==48
    for j in range(3):
        for c in range(3): r[k,4+24*j+20+c]=(r[k,4+24*j+20+c]*f[c]).astype(np.uint8)
    return r.tobytes()
def build():
    S,uv,B,uw=atlases(); ns=len(S); nb=len(B); R=K+'room/'; b=open(R+'room.bin','rb').read(); n=struct.unpack_from('<I',b)[0]; k=struct.unpack_from('<I',b,4+16*n)[0]; o=8+16*n
    tris=[]; cw=.76*W0; ch=cw*CH/CW; e=4
    blk=(4,4096-60)    # an unused, black corner
    def black(m,c): tris.extend((m,t) for t in quad(c,2400,1300,(blk[0]+8)/AW,(blk[1])/4096,(blk[0]+40)/AW,(blk[1]+32)/4096,8))
    for (l,v),(a,x,y) in uv.items(): c=card(l,v); black(n,c); tris.extend((n+a,t) for t in quad(c,cw,ch,(x+e)/AW,(y+e)/4096,(x+CW-e)/AW,(y+CH-e)/4096))
    for t in [0]+list(range(12,WT)):
        c=wcard(t); s=WSTEP[t]; black(n,c); px=W0/682; m=cw/CW
        for i in range(max(0,s-4),min(s,34)):
            a,x,y,w,h,ox,oy=uw[i,t%NV]; X,Y=POS[i]; lim=320-WIDTH[WH[i]]*.76*341; X=max(-lim,min(lim,X)); tris.extend((n+ns+a,q) for q in quad((c[0]+X*px+ox*m,c[1]+Y*px+oy*m,c[2]),(w-2)*m,(h-2)*m,(x+1)/AW,(y+1)/4096,(x+w-1)/AW,(y+h-1)/4096,-(i-s+5)*.5-.5))
    O=K+'room14/'; f=open(O+'room.bin','wb'); f.write(struct.pack('<I',n+ns+nb)+b[4:4+16*n]+struct.pack('<4i',512,512,0,1)*ns+struct.pack('<4i',512,512,1,1)*nb+struct.pack('<I',k+len(tris))+dusk(b[o:]))
    for m,t in tris:
        f.write(struct.pack('<i',m)); 
        for v in t: f.write(struct.pack('<5f4B',*v,128,128,128,128))
    f.close(); t=open(R+'tex.bin','rb').read(); f=open(O+'tex.bin','wb'); f.write(struct.pack('<I',n+ns+nb)+t[4:])
    import shutil,glob
    for q in glob.glob(R+'hd/*.png'): shutil.copy(q,O+'hd/')
    shutil.copy(R+'col.bin',O+'col.bin'); pal=b''.join(bytes([i,i,i,255]) for i in range(256))
    for j,X in enumerate(S+B):
        im=Image.fromarray(X.astype(np.uint8)); (im.convert('RGB') if j<ns else Image.merge('RGBA',(im.point(lambda v:255),)*3+(im,))).save(O+f'hd/{n+j:03d}.png',optimize=True); s=im.resize((512,512),Image.BOX); f.write(struct.pack('<2I',512,512)+s.tobytes()+(pal if j<ns else b''.join(bytes([255,255,255,i]) for i in range(256))))
    f.close(); print('whisper sheets',nb,'cards',len(uv)+WT-11,'triangles',len(tris))
if __name__=='__main__': build()
