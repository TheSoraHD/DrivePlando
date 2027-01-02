"""The dark portal in front of the chair of the Chamber of Repose (hb12 of Drive Plando): object F_EX3010, its spawn, the question and the way in and out of the fight.
Built on F_CZ240, the interactive portal of Svenchu's KH2SephirothAS. usage: build.py KH2SEPHIROTHAS_FOLDER DRIVEPLANDO_FOLDER"""
import struct,sys,os,subprocess,shutil
sys.path.insert(0,'/tmp/w')
from bl import bar
S,P=sys.argv[1]+'/',sys.argv[2]+'/'; A='/mnt/project-files/desconocido-kh1/originales-escena/always.dpx'; o='out/'; shutil.rmtree(o,ignore_errors=True); os.makedirs(o+'png'); K='/home/user/kh1boss/'
OBJ,KEY,TALK,TEXT=2563,0x1310,0x1310,0x5510; GO,FIGHT,END=0x1310,0x1311,0x1312; EVERY=12
def wbar(E):
    b=b'';h=struct.pack('<4s3I',b'BAR\1',len(E),0,0);p=16+16*len(E)
    for t,n,c in E: h+=struct.pack('<HH4sII',t,0,n,p+len(b),len(c)); b+=c+b'\0'*(-len(c)%16)
    return h+b
# --- object: F_CZ240 with the portal started again every EVERY ticks. KH1's effect lasts 30, so two or three are always overlapping and it never goes out
m=bar(open(S+'obj/F_CZ240.mdlx','rb').read()); open(o+'f.bdx','wb').write(m[0][3])
bd=lambda *a:subprocess.run(['dotnet',K+'bdxio/OpenKh.Command.Bdxio.dll',*a],check=True,capture_output=True)
bd('decode',o+'f.bdx',o+'f.bdscript'); s=open(o+'f.bdscript').read()
a=' halt \n b L40\n'; assert s.count(a)==1 and '.d 100' not in s
t=f""" push.d.sp.d 100
 syscall 0, 3 ; trap_frametime (0 in, 1 out)
 add.s 
 pop.sp.d 100
 push.d.sp.d 100
 push.s {EVERY}
 sub.s 
 sgtz.s 
 beqz WAIT
 push.s 0
 pop.sp.d 100
 push 0
 pop.sp.d 108
 push.d.sp 0
 jal 4, L60
WAIT:
"""
i=' push.sp.d 108\n jal 12, L2134\n'; assert s.count(i)==1      # where the original clears the effect handle; the clock starts at 0 there too
open(o+'portal.bdscript','w').write(s.replace(a,t+a).replace(i,' push.s 0\n pop.sp.d 100\n'+i)); bd('encode',o+'portal.bdscript',o+'portal.bdx')
open(o+'F_EX3010.mdlx','wb').write(wbar([(3,b'f_ex',open(o+'portal.bdx','rb').read()),(23,b'f_ex',m[1][3])]))
# --- effect 6 of KH1's always.dpx, hung from the object the way F_CZ240 hangs its own
subprocess.run(['python3',K+'fx/mkpax.py',A,'x',os.path.abspath(o+'p.pax'),'6',os.path.abspath(o+'png'),'0'],check=True,env=dict(os.environ,SCN='{}'),cwd=K+'fx',stdout=subprocess.DEVNULL)
x=bytearray(open(o+'p.pax','rb').read()); c=[c for t,d,n,c in bar(open(S+'obj/F_CZ240.a.us','rb').read()) if t==18][0]; assert struct.unpack_from('<I',x,8)[0]==1
e=bytearray(c[16:96]); struct.pack_into('<i',e,struct.calcsize('<HHBBhQIf'),-1); struct.pack_into('<9f',e,80-13*4,0,0,0,0,0,0,1,1,1); x[16:96]=e
q=x.index(b'p\0\0',96) if 0 else struct.unpack_from('<I',x,4)[0]; x[q:q+128]=b'f_ex3010'.ljust(128,b'\0')
r=bar(open(K+'fx/all.a.us','rb').read()); assert [v[0] for v in r]==[18,32,31]
open(o+'F_EX3010.a.us','wb').write(wbar([(18,b'f_ex',bytes(x)),(32,b'wave',r[1][3]),(31,b'se87',r[2][3])]))
# --- room hb12
def ent(oid,x,y,z,ry,ty,arg,ser,a2=0,rc=0,cmd=0): return f'  - ObjectId: {oid}\n    PositionX: {x}\n    PositionY: {y}\n    PositionZ: {z}\n    RotationX: 0\n    RotationY: {ry}\n    RotationZ: 0\n    SpawnType: {ty}\n    SpawnArgument: {arg}\n    Serial: {ser}\n    Argument1: 0\n    Argument2: {a2}\n    ReactionCommand: {rc}\n    SpawnDelay: 0\n    Command: {cmd}\n    SpawnRange: 0\n    Level: 0\n    Medal: 0\n'
def spawn(ty,i,E,R=()): return f'- Type: {ty}\n  Flag: 0\n  Id: {i}\n  Teleport:\n    Place: 0\n    Door: 0\n    World: 0\n    Unknown: 0\n  Unk20: 0\n  Unk24: 0\n  Entities:\n'+''.join(E)+'  EventActivators: []\n  WalkPath: []\n'+('  ReturnParameters:\n'+''.join(f'  - Id: 0\n    Type: 0\n    Rate: 0\n    EntryType: {v}\n    Argument04: 0\n    Argument08: 0\n    Argument0c: 0\n' for v in R) if R else '  ReturnParameters: []\n')+'  Signals: []\n'
Y=15940; PI=3.1415927     # floor of the chamber; the chair is at z -14294, looking to -z, and its arms end at -14400
open(o+'m_80.yml','w').write(spawn(6,73,[ent(OBJ,0,Y,-14580,PI,0,0,20,1,TALK,30)],(4,0,0)))
open(o+'m_50.yml','w').write(spawn(1,150,[ent(566,0,Y,-14950,0,1,50,21),ent(567,-100,Y,-15050,0,1,50,22),ent(568,100,Y,-15050,0,1,50,23)]))
ms=open(P+'files/ard/hb12/map.script').read().replace('\r',''); pr=ms.rstrip().split('\n\n'); assert len(pr)==5
add=f'Spawn "m_50"\nSpawn "m_80"\nAreaSettings {KEY} -1\n\tSetUnk05 0x1\n\tSetJump Type 2 World EH Area 0 Entrance 0 LocalSet {GO} FadeType 1\n\tSetPartyMenu 0\n'
open(o+'hb12_map.script','w').write('\n'.join(v.rstrip()+'\n'+add for v in pr))
# --- own copies of the three steps of the Luxord portal, so that this one comes back to the chamber and leaves the Luxord one alone
W=lambda n,t: open(o+n,'w').write(t)
W('eh14_map.script',f'Program {FIGHT}\nMapVisibility 0x00000047 0x40000000\nBarrierFlag 0x0 0x40000000\n')
W('eh14_btl.script',f'Program {FIGHT}\nParty NO_FRIEND\nMission 0xC8 "EH14_MS103"\nBattleLevel 99\nUnk1d 1\nSpawn "b_80"\n')
W('eh14_evt.script',f'''Program {GO}
Party NO_FRIEND
Bgm Default Default
AreaSettings 0 -1
	SetEvent "609" Type 2
	SetJump Type 2 World EH Area 0 Entrance 0 LocalSet {FIGHT} FadeType 1
	SetPartyMenu 0

Program {FIGHT}
Bgm 698 698
AreaSettings 16 -1
	SetJump Type 2 World EH Area 0 Entrance 0 LocalSet {END} FadeType 16386
	SetPartyMenu 0

Program {END}
Party W_FRIEND_IN
Bgm 151 151
AreaSettings 0 -1
	SetUnk05 0x2
	SetEvent "610" Type 3
	SetJump Type 1 World HB Area 12 Entrance 50 LocalSet 0 FadeType 1
	SetPartyMenu 0
''')
L=bar(open(S+'07localset.bin','rb').read()); E=[]
for i,(t,d,n,c) in enumerate(L):
    k=struct.unpack_from('<2I',c); assert k[0]==1 and len(c)>=8+4*k[1]; c=c[:8+4*k[1]]
    if i==18: c=struct.pack('<2I',1,k[1]+3)+c[8:]+struct.pack('<6H',GO,14,FIGHT,14,END,14)
    E.append((t,n if isinstance(n,bytes) else n.encode(),c))
open(o+'07localset.bin','wb').write(wbar(E))
# --- question. 15 xx xx starts an answer and carries the signal that AreaSettings waits for; 0x33 is the "no" of KH2SephirothAS, which nobody listens to
W('libretto-hb.yml',f'- TalkMessageId: {TALK}\n  Type: 2\n  Contents:\n  - CodeType: 1\n    Unknown: 1\n    TextId: {TEXT}\n')
W('hb.yml',f'- id: {TEXT}\n  en: "{{:unk08 02 00 06}}Te vienen recuerdos que creías olvidados...\\n¿Quieres adentrarte en ellos?\\n{{:chardelay 33 00}}Me parece muy mala idea.\\n{{:chardelay {KEY&255:02X} {KEY>>8:02X}}}¡Allá vamos!"\n')
W('obj.yml',f"{OBJ}:\n  ObjectId: {OBJ}\n  ObjectType: G_OBJ\n  SubType: 0\n  DrawPriority: 0\n  WeaponJoint: 0\n  ModelName: F_EX3010\n  AnimationName: ''\n  Flags: 0\n  ObjectTargetType: 0\n  Padding: 0\n  NeoStatus: 0\n  NeoMoveset: 0\n  Weight: 0\n  SpawnLimiter: 0\n  Page: 8\n  ObjectShadowSize: 0\n  ObjectForm: 11\n  SpawnObject1: 0\n  SpawnObject2: 0\n  SpawnObject3: 0\n  SpawnObject4: 0\n")
print(os.listdir(o),len(os.listdir(o+'png')))
