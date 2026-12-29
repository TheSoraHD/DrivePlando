"""KH1 pc13 kgr 1 (the Unknown's entrance), condensed -> KH2 event JSON. Frames are 1/30 s, as in KH1's script."""
import struct,json,math,sys
K='/home/user/kh1boss/'; BGM=698; BOSS=2562; Z0=4425
b=open('/tmp/w/kh1/pc13.ard','rb').read(); base=0x37800+0x600; T=struct.unpack_from('<45I',b,base+16)
def cam(k):
    a=base+T[k]; n=struct.unpack_from('<I',b,a)[0]; o=[]
    for j in range(n):
        q=a+4+0xd4*j; f=struct.unpack_from('<53f',b,q); t=struct.unpack_from('<I',b,q+8)[0]; u=UP.get(k,0); o.append((t,(f[11],f[12]-u,f[13]),(f[23],f[24]-u,f[25]),f[52]))
    return o
def samp(ks,t):
    if t<=ks[0][0]: k=ks[0]; return k[1],k[2],k[3]
    for a,c in zip(ks,ks[1:]):
        if t<=c[0]:
            u=(t-a[0])/(c[0]-a[0]); l=lambda p,q:tuple(x+(y-x)*u for x,y in zip(p,q)); return l(a[1],c[1]),l(a[2],c[2]),a[3]+(c[3]-a[3])*u
    k=ks[-1]; return k[1],k[2],k[3]
START6=40
UP={7:18,11:22,21:14,26:16}   # KH2's Sora is taller
# start, end, KH1 camera, speed, first camera frame
SHOT=[(0,150,1,.7,0),(150,225,2,1.,0),(225,267,3,1.,0),(267,317,4,.75,0),(357,477,6,1.,0),(477,692,7,.8,55),(692,852,9,1.,0),(852,1000,10,.7,0),
      (1000,1120,11,1.,0),(1120,1250,20,1.,0),(1250,1360,21,.5,0),(1360,1470,22,1.,0),(1470,1590,12,.5,0),(1590,1650,26,1.,0),(1650,1722,27,1.,0)]
END=1722
TEXT=[(489,537,'¿Quién eres?'),(552,645,'Vaya... Parece que tú también\neres especial.'),(652,690,'¿Ansem?'),(735,845,'Ese nombre me resulta familiar.'),(872,990,'Me recuerdas a él.'),
      (1012,1085,'¿Qué quieres decir?'),(1135,1243,'Que no estás completo.'),(1260,1352,'Eres un ser incompleto.'),(1374,1462,'Permíteme...'),(1482,1585,'...poner a prueba tu fuerza.')]
MSG0=20001
CUT=150   # the first KH1 shot (the boss far away, half transparent) came out black in the game, so the scene starts on Sora
S_=lambda t:(t-40 if t>=357 else t)-CUT
SHOT=SHOT[1:]; SHOT=[(S_(a),S_(b-1)+1,*c) for a,b,*c in SHOT]; TEXT=[(S_(a),S_(b),c) for a,b,c in TEXT]; END=S_(END)
# boss: (frame, anb, length, motion start, loop start, loop end, blend)
BM=[(58,2,36,0,0,36,0),(225,2,36,0,0,36,0),(267,2,36,0,0,36,0),(357,3,50,0,-1,-1,0),(407,1,120,0,0,120,5),(692,4,111,0,57,111,0),(852,1,120,0,0,120,0),(880,5,47,0,25,47,8),(1120,1,120,0,0,120,0),(1470,6,126,START6,88,126,0)]
W=5.2 # walk speed, from the feet of the walk motion
BMOVE=[(58,92,1413,0),(225,40,808,0),(267,47,638,0)]          # frame, frames, x0 ; facing -x
BPOS=[(357,-535,-90),(692,-535,-90),(1120,-535,90),(1470,-535,90)]
ALPHA=[(58,0,48,15),(78,48,16,15),(96,16,72,20),(225,128,64,15),(267,16,128,20)]
SORA=[(0,709),(225,709),(267,709),(357,536),(1000,536),(1250,536)]    # idle, facing -x
DRAW=1590
BM=[(S_(a),*c) for a,*c in BM if a>=CUT]; BMOVE=[(S_(a),*c) for a,*c in BMOVE if a>=CUT]; ALPHA=[(S_(a),*c) for a,*c in ALPHA if a>=CUT]; BPOS=[(S_(a),*c) for a,*c in BPOS]; SORA=[(max(0,S_(a)),c) for a,c in SORA]; DRAW=S_(DRAW)
def events(name,story):
    E=[]; a=lambda t,**k:E.append([t,k])
    mem=2141184
    a('SetProject',MemSize=mem,Version=2,ObjCameraType=0,Name=name); a('SetupEvent'); a('EventStart',FadeIn=20,Unused=0); a('SetEndFrame',EndFrame=END+20,Unused=18)
    S=[]
    m=lambda o,i,n:S.append(['ReadMotion',dict(ObjectId=o,ActorId=i,DeleteFlag=0,Name=n)])   # flag set below: 1 = keep it after its first use
    act=[(BOSS,0,'b_ex3010'),(571,1,'p_ex100'),(573,2,'w_ex010')]
    for o,i,n in act: S.append(['ReadActor',dict(ObjectId=o,ActorId=i,Name=n)])
    for k in sorted({x[1] for x in BM}): m(BOSS,0,'anm_ex/EEX9%04dE'%k)
    m(571,1,'anm_ex/EEX00001C'); m(571,1,'anm_ex/EEX00016A'); m(573,2,'anm_ex_r/EEX00016A')
    E.append(['ReadAssets',dict(FrameStart=-32768,FrameEnd=0,Set=S)])
    a('SetMap',Place=14,World='eh'); a('EntryUnk14',Unk00=0)
    if not story: a('ReadBgm',PutId=0,BgmId=BGM)
    for o,i,n in act: a('SetActor',ObjectEntry=o,ActorId=i,Name=n)
    Q=[]; CQ=[]; q=lambda f,o,t,**k:Q.append((f,o,[t,k]))
    for c,(s,e,k,sp,o) in enumerate(SHOT):
        ks=[(x[0]-o,*x[1:]) for x in cam(k)]; d=e-s; fr=sorted({0,d}|{round(x[0]/sp) for x in ks if 0<x[0]/sp<d}); P=[samp(ks,f*sp) for f in fr]
        def ch(fn): return [dict(Interpolation=1,KeyFrame=round(f*512/30),Value=fn(p),TangentEaseIn=0,TangentEaseOut=0) for f,p in zip(fr,P)]
        a('SetCameraData',CameraId=c,PositionX=ch(lambda p:p[0][0]),PositionY=ch(lambda p:-p[0][1]),PositionZ=ch(lambda p:Z0-p[0][2]),LookAtX=ch(lambda p:p[1][0]),LookAtY=ch(lambda p:-p[1][1]),LookAtZ=ch(lambda p:Z0-p[1][2]),
          Roll=ch(lambda p:0.),FieldOfView=ch(lambda p:2*math.degrees(math.atan(.75*math.tan(math.radians(p[2]/2))))))
        CQ.append(['SeqCamera',dict(PutId=c,FrameStart=s,FrameEnd=e if c<len(SHOT)-1 else END+20,CameraId=0)])
    pos=lambda f,i,x,r:q(f,3,'SeqActorPosition',SubId=0,Unk02=0,PositionX=x,PositionY=0,PositionZ=-2,RotationX=0,RotationY=r,RotationZ=0,Scale=0,ActorId=i,Frame=f)
    an=lambda f,i,n,l,ms,ls,le,bl:q(f,1,'SeqPlayAnimation',FrameStart=f,FrameEnd=f+l,MotionStartFrame=ms,LoopStart=ls,LoopEnd=le,ActorId=i,BlendFrame=bl,Path=n)
    for f,x in SORA: an(f,1,'anm_ex/EEX00001C',90,0,-1,-1,0); pos(f,1,x,-90)
    an(DRAW,1,'anm_ex/EEX00016A',80,0,12,52,5); an(DRAW,2,'anm_ex_r/EEX00016A',80,0,12,52,5)
    for f,k,l,ms,ls,le,bl in BM: an(f,0,'anm_ex/EEX9%04dE'%k,l,ms,ls,le,bl)
    for f,l,x,_ in BMOVE: q(f,3,'SeqPosMove',PutId=0,Frame=f,StartPositionX=x,StartPositionY=0,StartPositionZ=-2,EndPositionX=x-W*l,EndPositionY=0,EndPositionZ=-2,RotationX=0,RotationY=-90,RotationZ=0,Length=l,Unk=0)
    for f,x,r in BPOS: pos(f,0,x,r)
    for f,x,y,t in ALPHA: q(f,4,'SeqAlpha',StartFrame=f,EndFrame=f,StartAlpha=x,EndAlpha=y,Time=t,PutId=0)
    for i,(s,e,_) in enumerate(TEXT): q(s,5,'SeqSubtitle',FrameStart=s,Index=i,MessageId=MSG0+i,HideFlag=0); q(e,5,'SeqSubtitle',FrameStart=e,Index=i,MessageId=MSG0+i,HideFlag=1)
    q(1,4,'WideMask',StartFrame=1,Flag=1)
    q(0,4,'SeqPlayBgm',Frame=0,VolumeContinue=0,VolumeStart=0 if story else 2,VolumeEnd=2,FadeFrame=1 if story else 3,Bank=0)
    if not story: q(10,4,'SetBgm',Frame=10,BankIndex=0,BgmId=BGM); q(1145-CUT,4,'SeqPlayBgm',Frame=1145-CUT,VolumeContinue=0,VolumeStart=0,VolumeEnd=0,FadeFrame=0,Bank=0)
    F=(258-CUT,268-CUT,1662-CUT); q(F[0],4,'SeqFade',FrameIndex=F[0],Duration=8,Type=2); q(F[1],4,'SeqFade',FrameIndex=F[1],Duration=6,Type=5); q(F[2],4,'SeqFade',FrameIndex=F[2],Duration=20,Type=1)
    # with flag 0 the game throws a motion away after its first use, and playing it again closes the game (exe offset 0x2d22c6, test 12)
    plays=[(x[2][1]['ActorId'],x[2][1]['Path']) for x in Q if x[2][0]=='SeqPlayAnimation']; have={(d['ActorId'],d['Name']) for t,d in S if t=='ReadMotion'}; assert set(plays)<=have,set(plays)-have
    for t,d in S:
        if t=='ReadMotion': d['DeleteFlag']=int(plays.count((d['ActorId'],d['Name']))>1)
    return E+CQ+[x[2] for x in sorted(Q,key=lambda x:(x[0],x[1]))]
if __name__=='__main__':
    import subprocess
    for n,s in(('609',False),('119',True)):
        json.dump(events('eh_event_'+n,s),open(K+f'scene/{n}.json','w')); print(subprocess.run(['dotnet',K+'evd/bin/Debug/net8.0/evd.dll','ev',K+f'scene/{n}.json',K+f'scene/{n}.ev'],capture_output=True,text=True))
    with open(K+'scene/eh.yml','w') as f:
        for i,x in enumerate(TEXT): f.write('- id: %d\n  en: "%s"\n'%(MSG0+i,x[2].replace('\n','\\n')))
