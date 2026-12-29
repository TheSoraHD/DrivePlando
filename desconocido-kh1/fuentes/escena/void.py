"""Black space above the room with the lines the Unknown 'says' (KH1 shows them blurred on black). Each still is a black card with the text baked in;
the camera jumps from card to card every 4 frames, as KH1's Move_blur does. Adds the cards to room.bin/tex.bin -> room14/."""
import struct,numpy as np
from PIL import Image,ImageDraw,ImageFont
K='/home/user/kh1boss/'
LINES=['Vaya... Parece que tú también\neres especial.','Ese nombre me resulta familiar.','Me recuerdas a él.','Que no estás completo.','Eres un ser incompleto.','Permíteme...','...poner a prueba tu fuerza.',
 'Impresionante.','Esto va a ser entretenido.','Por ahora, escapa\na tu comprensión.','Hasta que volvamos a vernos.','Yo solo soy...','...un cascarón vacío.']
WH=['¿Quién eres?','especial','otro nombre','incompleto','corazón','¿Ansem?','la llave','vacío','me recuerdas a él','oscuridad','¿dónde?','un cascarón','luz','no estás completo','cuerpo','alma','nada','¿eres tú?','familiar','recuerdos',
 'tu fuerza','puertas','silencio','otra mitad','¿por qué?','sin corazón','nadie','despierta','lejos','ese nombre','él','todavía no','existir','la nada']
POS=[(80,50),(230,-80),(-150,20),(-60,-110),(120,110),(-220,-40),(10,80),(200,20),(80,-40),(-200,100),(-100,-60),(180,-120),(30,-10),(-240,60),(160,-130),(-40,130),(100,0),(-180,-100),(220,70),(-90,40),(0,-70),(170,90),(-210,0),(60,-140),(-130,120),(210,-110),(-20,30),(140,60),(-230,-70),(90,-90),(-70,100),(-160,-20),(40,140),(0,0)]
MOVE=[(0,3),(1,-4),(2,4),(-1,-8),(4,-2),(-1,4),(6,-2),(-1,2),(1,-4),(2,4),(10,-8),(2,-2),(-1,4),(6,-2),(-1,2),(3,-4),(7,2),(-1,0),(8,-4),(1,4)]
NV=6; D=1000.; H0=2*D*np.tan(np.radians(41/2)); W0=H0*16/9; F=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf',s)
SX,SY=2600.,1500.; BASE=(0.,-20000.,0.)   # raw coordinates (y down): 20000 above the room
def at(i,j): return (BASE[0]+(i-3)*SX,BASE[1]-j*SY,BASE[2])   # centre of a card
def card(l,v): return at(v,l)
def wcard(n): return at(6+1+n%6,n//6)       # whisper stills
def camera(c): return (c[0],c[1],c[2]-D),c      # looks along raw +z
def blurred(txt,size,w,h,steps,q=2):
    """KH1's blur mixes every picture with the previous one, moved by a few pixels of a 512 wide screen"""
    im=Image.new('L',(w,h)); d=ImageDraw.Draw(im); d.multiline_text((w/2,h/2),txt,255,F(size),anchor='mm',align='center',spacing=size*.15); T=np.asarray(im,float); A=T*0; out=[]; E=np.zeros_like(T); E[14:-14,24:-24]=1
    for k in range(steps):
        dx,dy=MOVE[k%20]; 
        for _ in range(4): A=np.maximum(T*.8,.86*np.roll(A,(round(dy*q*.8),round(dx*q*.8)),(0,1))*E) if k or _ else T
        out.append(np.clip(A*.9+T*.25,0,255))
    return out
CW,CH=1024,192; AW=4096
def atlases():
    A=np.zeros((4096,AW)); uv={}
    for l,t in enumerate(LINES):
        o=blurred(t,58,CW,CH,NV*3+1)
        for v in range(NV):
            n=l*NV+v; x,y=n%4*CW,n//4*CH; A[y:y+CH,x:x+CW]=o[v*3+1]; uv[l,v]=(x,y)
    B=np.zeros((4096,AW)); uw={}
    for i,t in enumerate(WH):
        o=blurred(t,58,CW,CH,12)
        for v in range(2): n=i*2+v; x,y=n%4*CW,n//4*CH; B[y:y+CH,x:x+CW]=o[4+6*v]; uw[i,v]=(x,y)
    return A,uv,B,uw
def quad(c,w,h,u0,v0,u1,v1,z=0):
    x,y,q=c; q+=z; P=[(x-w/2,y-h/2,u0,v0),(x+w/2,y-h/2,u1,v0),(x+w/2,y+h/2,u1,v1),(x-w/2,y+h/2,u0,v1)]; o=[]
    P=[(a,b,q,u,v) for a,b,u,v in P]
    for t in((0,1,2),(0,2,3)): o.append([P[i] for i in t]); o.append([P[i] for i in t[::-1]])
    return o
def build():
    A,uv,B,uw=atlases(); R=K+'room/'; b=open(R+'room.bin','rb').read(); n=struct.unpack_from('<I',b)[0]; k=struct.unpack_from('<I',b,4+16*n)[0]; o=8+16*n
    tris=[]; cw=.76*W0; ch=cw*CH/CW; e=4
    blk=(A.shape[1]-2*CW,4096-60)    # an unused, black corner
    def black(m,c): tris.extend((m,t) for t in quad(c,2400,1300,(blk[0]+8)/AW,(blk[1])/4096,(blk[0]+40)/AW,(blk[1]+32)/4096,8))
    for (l,v),(x,y) in uv.items(): c=card(l,v); black(n,c); tris.extend((n,t) for t in quad(c,cw,ch,(x+e)/AW,(y+e)/4096,(x+CW-e)/AW,(y+CH-e)/4096))
    for s in range(NW):
        c=wcard(s); black(n,c); px=W0/682
        for i in range(max(0,s-4),min(s,34)):
            x,y=uw[i,(s-i)%2]; X,Y=POS[i]; tris.extend((n+1,t) for t in quad((c[0]+X*px,c[1]+Y*px,c[2]),cw*.8,ch*.8,(x+e)/AW,(y+e)/4096,(x+CW-e)/AW,(y+CH-e)/4096,-(i-s+5)*.5-.5))
    O=K+'room14/'; f=open(O+'room.bin','wb'); f.write(struct.pack('<I',n+2)+b[4:4+16*n]+struct.pack('<8i',512,512,0,1,512,512,1,1)+struct.pack('<I',k+len(tris))+b[o:])
    for m,t in tris:
        f.write(struct.pack('<i',m)); 
        for v in t: f.write(struct.pack('<5f4B',*v,128,128,128,128))
    f.close(); t=open(R+'tex.bin','rb').read(); f=open(O+'tex.bin','wb'); f.write(struct.pack('<I',n+2)+t[4:])
    import shutil,glob
    for q in glob.glob(R+'hd/*.png'): shutil.copy(q,O+'hd/')
    shutil.copy(R+'col.bin',O+'col.bin'); pal=b''.join(bytes([i,i,i,255]) for i in range(256))
    for j,X in enumerate((A,B)):
        im=Image.fromarray(X.astype(np.uint8)); (im.convert('RGB') if j==0 else Image.merge('RGBA',(im.point(lambda v:255),)*3+(im,))).save(O+f'hd/{n+j:03d}.png',optimize=True); s=im.resize((512,512),Image.BOX); f.write(struct.pack('<2I',512,512)+s.tobytes()+(pal if j==0 else b''.join(bytes([255,255,255,i]) for i in range(256))))
    f.close(); print('cards',len(uv)+NW,'triangles',len(tris))
NW=38
if __name__=='__main__': build()
