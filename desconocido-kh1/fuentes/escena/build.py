"""KH1 pc13 kgr 1 -> KH2 events: 609/119 = the Unknown's entrance (script thread 1, entry 11, cameras 0-27), 610 = after the defeat (entry 13, cameras 28-44).
The lists below follow KH1's script line by line; W() is its Set_wait_timer (1/30 s)."""
import os,struct,json,math,sys,subprocess
sys.path.insert(0,'/home/user/kh1boss/scene'); import void as V
K='/home/user/kh1boss/'; BGM=698; BOSS=2562; Z0=4425
b=open('/tmp/w/kh1/pc13.ard','rb').read(); base=0x37800+0x600; T=struct.unpack_from('<45I',b,base+16)
UP={5:36,7:18,8:34,11:22,13:16,14:12,17:10,21:14,23:16,25:18,26:16,31:22,35:12,43:20}   # KH2's Sora is taller
AZ={}
def cam(k):
    a=base+T[k]; n=struct.unpack_from('<I',b,a)[0]; o=[]
    for j in range(n):
        q=a+4+0xd4*j; f=struct.unpack_from('<53f',b,q); t=struct.unpack_from('<I',b,q+8)[0]; u=UP.get(k,0); o.append((t,(f[11],f[12]-u,f[13]),(f[23],f[24]-u,f[25]+AZ.get(k,0)),f[52]))
    return o
def samp(ks,t):
    if t<=ks[0][0]: k=ks[0]; return k[1],k[2],k[3]
    for a,c in zip(ks,ks[1:]):
        if t<=c[0]:
            u=(t-a[0])/(c[0]-a[0]); l=lambda p,q:tuple(x+(y-x)*u for x,y in zip(p,q)); return l(a[1],c[1]),l(a[2],c[2]),a[3]+(c[3]-a[3])*u
    k=ks[-1]; return k[1],k[2],k[3]
FOV=lambda h:2*math.degrees(math.atan(.75*math.tan(math.radians(h/2))))
WALK=5.2     # boss, from the feet of the walk motion
# boss motions: number -> (anb, ticks)
IDLE,STEP,TURN,GRIP,HAND,CAST,THROW=1,2,3,4,5,6,7
class Scene:
    def __init__(s): s.t=0; s.shots=[]; s.bm=[]; s.bmove=[]; s.bpos=[]; s.alpha=[]; s.walpha=[]; s.sora=[]; s.salpha=[]; s.text=[]; s.fade=[]; s.fx=[]; s.bgm=None; s.snd=[]; s.vox=[]; s.spd=[]
    def W(s,n): s.t+=n
    def speed(s,v): s.spd.append((s.t,v))      # KH1's Change_game_speed: the whole scene goes slower, its clock too
    def real(s,t):     # tick of the scene -> ticks that have really gone by
        o=0.; a=0; v=1.
        for f,w in s.spd:
            if f>=t: break
            o+=(f-a)/v; a,v=f,w
        return o+(t-a)/v
    def tick(s,q):     # and back
        o=0.; a=0; v=1.
        for f,w in s.spd:
            if o+(f-a)/v>=q: break
            o+=(f-a)/v; a,v=f,w
        return a+(q-o)*v
    def se(s,*n):      # sounds of the scene's own KH1 file (Play_SE2), by their place in it
        for i in n: s.snd.append((s.t,i))
    def vo(s,n,d=0): s.vox.append((s.t+d,n))   # Play_voice
    def cam(s,k,speed=1.,first=0): s.shots.append([s.t,None,k,speed,first,None])
    def cards(s,L): s.shots.append([s.t,None,-1,1.,0,L])          # L = [(ticks, card centre)]
    def boss(s,k,start=0,ls=-1,le=-1,blend=0,after=None,speed=1.):   # after=idle: idle loop once the motion has ended
        s.bm.append([s.t,k,start,ls,le,blend,after])
    def bat(s,x,r): s.bpos.append((s.t,x,0,r))
    def bwalk(s,x,n,r=-90): s.bmove.append((s.t,n,x,0,x-WALK*n,0,r))
    def al(s,a,c,n): s.alpha.append((s.t,a,c,n))
    def so(s,m,start=0,loop=None,blend=0,x=None,z=0,r=-90):   # Sora: KH1 motion EEX90<m>C from tick start; x = new place, None = stays
        s.sora.append((s.t,x,z,r,'EEX90%dC'%m,loop,start,blend))
    def say(s,n,txt): s.text.append((s.t,s.t+n,txt))
    def f(s,ty,n): s.fade.append((s.t,n,ty))        # 0 from black, 1 to black, 2 to white, 5 from white
    def on(s,e,who=None): s.fx.append(['on',s.t,e,who])
    def off(s,e,loop=False): s.fx.append(['loop' if loop else 'off',s.t,e,None])
    def line(s,l,hold=96,fade=5,pre=20):     # a line of the Unknown, times measured on KH1 (video of 2027-01-01): the picture goes black at once, the text shakes on black, the next shot fades in
        s.W(pre); s.f(1,fade); s.W(fade); L=[]; t=0
        if s.spd and s.spd[-1][1]!=1: s.speed(1.)
        s.W(1)
        while t<hold: L.append((1,V.card(l,t%V.NV))); t+=1
        s.cards(L); s.f(0,3); s.W(hold-4); s.f(1,3); s.W(4)
    def back(s,n=15): s.f(0,n)
def entrance():
    s=Scene(); W=s.W
    s.so(102,0,(0,60),0,2152,-387,-105); s.salpha.append((0,0,0,1)); s.boss(IDLE,0,0,120); s.bat(1413,-90); s.al(0,0,1); s.walpha.append((0,0,0,1)); s.cam(0); s.se(0); W(2); s.on(10); W(38)   # the dark portal: KH2's takes about 50 ticks to open, and Sora starts to show at 45
    s.so(101,0,None,0,2152,-387,-105); s.salpha.append((s.t+5,0,128,40)); W(40+75)
    s.off(10); s.cam(1,.7); s.se(1,2); s.salpha.append((s.t,128,128,1)); s.so(101,50,None,0,1268,-13); s.on(0,0); W(69); s.so(102,0,(0,60),6,768,-13); W(6)
    s.bwalk(1413,80); s.boss(STEP,0,0,36); s.al(0,56,15); W(20); s.al(56,10,15); W(20); s.al(10,72,15); W(20); s.al(72,0,15); W(21); s.off(0)
    s.cam(2); s.so(103,0,None,0,709); s.bat(1000,-90); s.vo(3,90); W(100)
    s.cam(3); s.se(3); s.so(103,100); s.bwalk(808,45); s.boss(STEP,0,0,36); s.al(0,128,1); W(5); s.al(128,64,15); s.on(0,0); W(28); s.f(2,10); W(22)
    L=[(12,V.wcard(0))]+[(1,V.wcard(t)) for t in range(12,V.WT)]; C=s.t
    for a,b in((0,61),(61,126),(126,len(L))): s.shots.append([C,None,-1,1.,0,L[a:b]]); C+=sum(x[0] for x in L[a:b])     # three cameras: no more keys in each than a line has
    s.se(4); s.f(5,8); W(V.WT-11); s.f(2,10); W(11)
    s.cam(4,.75); s.se(5,6); s.so(104,60,(127,157)); s.bwalk(638,52); s.boss(STEP,0,0,36); s.al(64,128,15); s.f(5,5); s.off(0,True); W(62)
    s.cam(5); s.bat(-535,-90); s.boss(IDLE,0,0,120); W(40)
    s.cam(6); s.boss(TURN,0,after=IDLE); W(120)
    s.cam(7,.8); s.se(7,8); s.so(105,0,(99,141)); W(13); s.vo(0); s.say(48,'¿Quién eres?'); W(27+92)
    s.line(0); s.cam(8); s.back(); W(16); s.vo(1); s.say(46,'¿Ansem?'); W(42+38)
    s.cam(9); s.se(9,10); s.boss(GRIP,0,57,111); W(45)
    s.line(1); s.cam(10,.7); s.se(11,12); s.back(); W(31); s.boss(HAND,0,25,47,8); W(20); s.on(1,0); W(71)          # the lightning in the hand
    s.line(2); s.cam(11); s.se(13); s.so(106,0,(70,95),0,536); s.back(); W(10); s.vo(2); s.say(62,'¿Qué quieres decir?'); W(52+36); s.so(107,0,None,10); s.vo(4,7); W(26)
    s.cam(12,.5); s.se(14); s.so(107); s.bat(-535,90); s.boss(CAST,10,88,126); W(35)
    s.cam(13); s.speed(.25); s.off(1); s.walpha.append((s.t+6,0,128,3)); s.so(107,10); W(13); s.cam(14); s.speed(.5); s.so(107,16); W(8); s.cam(15); s.speed(1.); s.so(107,16,(51,75)); W(16)   # slow motion, as in KH1
    s.cam(16); s.se(15); s.on(2); s.on(8,0); W(110)
    s.cam(17); s.vo(5); s.se(16,17); s.off(2); s.off(8); s.on(3,1); W(115); s.so(108,0,(33,57),10); W(10); s.off(3); s.on(4); W(5)
    s.cam(18); s.se(18,19); s.boss(THROW,0,after=IDLE); s.on(5); W(74)
    s.cam(19); s.se(20); s.off(4); s.off(5); s.on(6); s.so(109); W(120)
    s.cam(20); s.se(21); s.off(6); s.on(9); W(70); s.bgm=s.t; W(17)
    s.line(3); s.cam(21,.5); s.se(22); s.so(110,0,(0,140)); s.on(7); s.back(); W(88)
    s.line(4); s.cam(22); s.se(23); s.back(); W(78)
    s.line(5); s.cam(23,.75); s.back(); W(99); s.cam(24); s.se(24); W(59)
    s.line(6); s.cam(25); s.back(); W(98)
    s.cam(26); s.se(25); s.off(7); s.off(9); s.so(111,0,(53,93)); W(100)
    s.cam(27); W(40); s.f(1,20); W(22); return s
def defeat():
    s=Scene(); W=s.W; M1,M2,M3=11,12,13
    s.so(121,0,(0,36),0,536); s.bat(-535,90); s.boss(M1,0,after=IDLE); s.al(128,128,1); s.on(0,0); s.cam(28,.5); s.se(0); W(69)
    s.cam(29); s.boss(M1,5,after=IDLE); W(120)
    s.cam(30); s.se(1); s.boss(M2,0,after=IDLE); s.on(1,0); W(25); s.off(0,True); W(8); s.speed(.25); W(33)
    s.line(7,fade=4,pre=5); s.cam(31); s.se(2); s.vo(2,13); s.so(122); s.back(); W(68)
    s.cam(32); s.se(3,4); s.so(121,0,(0,36)); s.boss(IDLE,0,0,120); W(82)
    s.line(8); s.cam(33); s.se(5); s.back(); s.so(102,0,(0,60)); W(10); s.vo(0); s.say(56,'¿De qué estás hablando?'); W(7); s.so(123); W(3); s.cam(34); W(8+58)
    s.cam(35); s.se(6,7); s.so(124,0,None,0,-490); W(5); s.cam(36,.5); s.so(124,14); W(3); s.al(128,32,8); s.on(2,0); W(43)     # Sora goes through him
    s.cam(37); s.so(125,30,None,0,-650); s.off(2,True); s.al(32,128,12); W(24); s.so(126); W(21)
    s.cam(38); s.so(126,20,(91,151),0,-700); W(30); s.cam(39); s.se(8,9); s.bat(-535,127); W(80)
    s.line(9); s.cam(40); s.se(10,11); s.bat(-535,90); s.boss(M3,0,after=IDLE); s.back(); W(88)
    s.line(10); s.cam(41,.8); s.se(12,13); s.so(127,0,(82,134)); s.back(); W(20); s.vo(1); s.say(70,'¡Espera! ¿Quién eres?...'); W(68)
    s.al(128,64,20); s.on(2,0); W(5); s.so(128,0,(48,106),10); s.vo(3,10); W(15); s.cam(42); s.off(2); W(50)
    s.line(11); s.cam(43,.8); s.se(14); s.al(64,96,1); s.so(129,0,(124,175),0,-710,0,90); s.back(); W(50)
    s.cam(44,.6); s.se(15); s.bat(-485,90); s.al(96,0,75); s.on(2,0); W(165)
    s.line(12,122); s.f(1,3); s.cam(42); W(14); return s
LEN={1:120,2:36,3:50,4:111,5:47,6:126,7:60,11:168,12:120,13:185}
def close(s):
    for i,x in enumerate(s.shots): x[1]=s.shots[i+1][0] if i+1<len(s.shots) else s.t
    ch=sorted(set([x[0] for x in s.bm]+[s.t])); B=[]
    for f,k,st,ls,le,bl,af in s.bm:
        e=next(x for x in ch if x>f)
        if af is None: B.append((f,k,e-f,st,ls,le,bl))
        else:
            n=min(e-f,LEN[k]-st); B.append((f,k,n,st,-1,-1,bl))
            if f+n<e: B.append((f+n,af,e-f-n,0,0,120,5))
    s.B=B; return s
def events(name,s,story,first,extra=0):
    E=[]; a=lambda t,**k:E.append([t,k]); END=s.t
    a('SetProject',MemSize=3246080,Version=2,ObjCameraType=0,Name=name); a('SetupEvent'); a('EventStart',FadeIn=20,Unused=0); a('SetEndFrame',EndFrame=END,Unused=18)
    S=[]; m=lambda o,i,n:S.append(['ReadMotion',dict(ObjectId=o,ActorId=i,DeleteFlag=0,Name=n)])   # flag set below: 1 = keep it after its first use
    act=[(BOSS,0,'b_ex3010'),(572,1,'h_ex500'),(573,2,'w_ex010')]
    for o,i,n in act: S.append(['ReadActor',dict(ObjectId=o,ActorId=i,Name=n)])
    if s.audio is None: raise SystemExit('run scene/sound.py first')
    S.append(['ReadEffect',dict(Id=0,Name=s.pax)])
    Q=[]; CQ=[]; q=lambda f,o,t,**k:Q.append((f,o,[t,k]))
    pos=lambda f,i,x,z,r:q(f,3,'SeqActorPosition',SubId=0,Unk02=0,PositionX=x,PositionY=0,PositionZ=z-2,RotationX=0,RotationY=r,RotationZ=0,Scale=0,ActorId=i,Frame=f)
    an=lambda f,i,n,l,ms,ls,le,bl:q(f,1,'SeqPlayAnimation',FrameStart=f,FrameEnd=f+l,MotionStartFrame=ms,LoopStart=ls,LoopEnd=le,ActorId=i,BlendFrame=bl,Path=n)
    mv=lambda f,l,i,x0,z0,x1,z1,r:q(f,3,'SeqPosMove',PutId=i,Frame=f,StartPositionX=x0,StartPositionY=0,StartPositionZ=z0-2,EndPositionX=x1,EndPositionY=0,EndPositionZ=z1-2,RotationX=0,RotationY=r,RotationZ=0,Length=l,Unk=0)
    for f,k,l,ms,ls,le,bl in s.B: an(f,0,'anm_ex/EEX9%04dE'%k,l,ms,ls,le,bl)
    L=s.sora; TK={m['name']:m['frames']//2 for m in json.load(open(K+'scene/hmot.json'))['motions']}
    for j,(f,x,z,r,mo,loop,st,bl) in enumerate(L):
        e=L[j+1][0] if j+1<len(L) else END; assert loop or st+e-f<=TK[mo]+1,(name,f,mo,st,e-f,TK[mo]); assert not loop or loop[1]<=TK[mo]
        an(f,1,'anm_ex/'+mo,e-f,st,*(loop or(-1,-1)),bl)
        if x is not None: pos(f,1,x,z,r)
    an(0,2,'anm_ex_r/EEX00001C',END,0,0,90,0)
    for f,x,z,r in s.bpos: pos(f,0,x,z,r)
    for f,n,x0,z0,x1,z1,r in s.bmove: mv(f,n,0,x0,z0,x1,z1,r)
    for i,P in((0,s.alpha),(1,s.salpha),(2,s.walpha)):
        for f,x,y,t in P: q(f,4,'SeqAlpha',StartFrame=f,EndFrame=f,StartAlpha=x,EndAlpha=y,Time=t,PutId=i)
    q(0,4,'AttachEffect',FrameStart=0,FrameEnd=0,AttachEffectId=1,ActorId=2,BoneIndex=234,PaxEntryIndex=0,Type=1)   # keyblade in the hand
    for i,(st,e,_) in enumerate(s.text): q(st,5,'SeqSubtitle',FrameStart=st,Index=i,MessageId=first[i],HideFlag=0); q(e,5,'SeqSubtitle',FrameStart=e,Index=i,MessageId=first[i],HideFlag=1)
    for f,nm in s.audio: S.append(['ReadAudio',dict(Name=nm)])
    q(0,2,'SeqVoices',Voices=[dict(FrameStart=f,Name=nm) for f,nm in s.audio])
    for f,n,ty in s.fade: q(f,4,'SeqFade',FrameIndex=f,Duration=n,Type=ty)
    for f,v in s.spd: q(f,2,'SeqGameSpeed',Frame=f,GameSpeedFrame=1,Speed=v)
    live={}; nid=20; se=lambda f,i,e,ty,fd=0:q(f,6,'SeqEffect',FrameStart=f,FrameLoop=0,EffectId=i,PaxId=0,PaxEntryIndex=e,EndType=ty,FadeFrame=fd)
    for ty,f,e,who in s.fx:
        if ty=='on':
            f=max(1,f); live[e]=nid; se(f,nid,e,4)
            if who is not None: q(f,7,'AttachEffect',FrameStart=f,FrameEnd=f,AttachEffectId=who,ActorId=nid,BoneIndex=0,PaxEntryIndex=0,Type=0)
            se(f+1,nid,e,0); nid+=1
        else: se(f,live[e],e,1 if ty=='loop' else 2,8 if ty=='loop' else 0)
    q(END-8,8,'StopEffect',Frame=END-8,PutId=0)
    q(1,4,'WideMask',StartFrame=1,Flag=1)
    if s.bgm: 
        q(0,4,'SeqPlayBgm',Frame=0,VolumeContinue=0,VolumeStart=0 if story else 2,VolumeEnd=2,FadeFrame=1 if story else 3,Bank=0)
        if not story: q(10,4,'SetBgm',Frame=10,BankIndex=0,BgmId=BGM); q(s.bgm,4,'SeqPlayBgm',Frame=s.bgm,VolumeContinue=0,VolumeStart=0,VolumeEnd=0,FadeFrame=0,Bank=0)
    else: q(0,4,'SeqPlayBgm',Frame=0,VolumeContinue=0,VolumeStart=0,VolumeEnd=2,FadeFrame=0,Bank=0)
    # an actor is created by its first SeqPlayAnimation: naming it before closes the game (exe offset 0x3b610a, test 16)
    made=set()
    for _,_,(ty,k) in sorted(Q,key=lambda x:(x[0],x[1])):
        if ty=='SeqPlayAnimation': made.add(k['ActorId'])
        i={'SeqActorPosition':k.get('ActorId'),'SeqPosMove':k.get('PutId'),'SeqAlpha':k.get('PutId')}.get(ty)
        if ty=='AttachEffect': i=k['ActorId'] if k['ActorId']<20 else k['AttachEffectId']
        assert i is None or i in made,(name,ty,k)
    # with flag 0 the game throws a motion away after its first use, and playing it again closes the game (exe offset 0x2d22c6, test 12)
    plays=[(x[2][1]['ActorId'],x[2][1]['Path']) for x in Q if x[2][0]=='SeqPlayAnimation']
    for i,n in dict.fromkeys(plays): S.append(['ReadMotion',dict(ObjectId=act[i][0],ActorId=i,DeleteFlag=int(plays.count((i,n))>1),Name=n)])
    E.append(['ReadAssets',dict(FrameStart=-32768,FrameEnd=0,Set=S)])
    a('SetMap',Place=14,World='eh'); a('EntryUnk14',Unk00=0); E+=[['EntryUnk14',dict(Unk00=0)]]*extra   # 6 bytes each, see build()
    if s.bgm and not story: a('ReadBgm',PutId=0,BgmId=BGM)
    for o,i,n in act: a('SetActor',ObjectEntry=o,ActorId=i,Name=n)
    for c,(st,e,k,sp,o,cards) in enumerate(s.shots):
        d=e-st; key=lambda f:round(f*512/30)
        if cards:
            P=[]; t=0; key=lambda f:int(f*512/30+1e-6)     # rounded down: a key a hair after its tick showed a mix of two cards
            for n,p in cards: eye,at=V.camera(p); eye,at=[(x[0],x[1],x[2]+Z0) for x in(eye,at)]; P+=[(key(t),(eye,at,None)),(key(t+n)-1,(eye,at,None))]; t+=n
            fov=lambda p:41.
        else:
            ks=[(x[0]-o,*x[1:]) for x in cam(k)]; fr=sorted({0,d}|{round(x[0]/sp) for x in ks if 0<x[0]/sp<d}); P=[(key(f),samp(ks,f*sp)) for f in fr]; fov=lambda p:FOV(p[2])
        ch=lambda fn:[dict(Interpolation=1,KeyFrame=f,Value=fn(p),TangentEaseIn=0,TangentEaseOut=0) for f,p in (P if len({fn(p) for _,p in P})>1 else [P[0],P[-1]])]
        a('SetCameraData',CameraId=c,PositionX=ch(lambda p:p[0][0]),PositionY=ch(lambda p:-p[0][1]),PositionZ=ch(lambda p:Z0-p[0][2]),LookAtX=ch(lambda p:p[1][0]),LookAtY=ch(lambda p:-p[1][1]),LookAtZ=ch(lambda p:Z0-p[1][2]),Roll=ch(lambda p:0.),FieldOfView=ch(fov))
        CQ.append(['SeqCamera',dict(PutId=c,FrameStart=st,FrameEnd=e,CameraId=0)])
    return E+CQ+[x[2] for x in sorted(Q,key=lambda x:(x[0],x[1]))]
S1=close(entrance()); S2=close(defeat()); AU=json.load(open(K+'scene/audio.json')) if os.path.exists(K+'scene/audio.json') else {}; S1.audio=AU.get('609'); S2.audio=AU.get('610'); S1.pax='eh_event_609'; S2.pax='eh_event_610'
# texts of Luxord's scenes 118 and 119, which the Unknown's replace: numbers of our own cannot be used, the game looks in sys.bar first (test 18)
ID1=[16452,16453,16454]; ID2=[16455,16451]
def badcam(f):
    d=open(f,'rb').read(); o=0; R=[]; n=0
    while o<len(d)-4:
        l,t=struct.unpack_from('<HH',d,o)
        if not l: break
        if t==0x13:
            n+=1
            if (l-0x28)%16: R.append(struct.unpack_from('<h',d,o+4)[0])
        o+=l
    assert n; return R
if __name__=='__main__':
    assert len(S1.text)==len(ID1) and len(S2.text)==len(ID2),(len(S1.text),len(S2.text))
    for n,s,st,fi in(('609',S1,False,ID1),('119',S1,True,ID1),('610',S2,False,ID2)):
        # The game reads the keys of a camera at byte 0x28 of its entry; OpenKh pads them by the place in the FILE, so the first camera lost 2 bytes whenever it
        # began at an odd half of a multiple of 4, and that shot came out black (tests 12, 13, 20, 23-26). One more 6-byte entry before it puts it right
        for extra in(0,1):
            ev=events('eh_event_'+n,s,st,fi,extra); json.dump(ev,open(K+f'scene/{n}.json','w')); r=subprocess.run(['dotnet',K+'evd/bin/Debug/net8.0/evd.dll','ev',K+f'scene/{n}.json',K+f'scene/{n}.ev'],capture_output=True,text=True); bad=badcam(K+f'scene/{n}.ev')
            if not bad: break
        assert not bad,(n,bad); print(n,'ticks',s.t,'real s',round(s.real(s.t)/30,1),'shots',len(s.shots),'events',len(ev),'extra',extra,r.stdout[-200:],r.stderr[-500:])
    with open(K+'scene/eh.yml','w') as f:
        for fi,s in((ID1,S1),(ID2,S2)):
            for i,x in enumerate(s.text): f.write('- id: %d\n  en: "%s"\n'%(fi[i],x[2]))
