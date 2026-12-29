import re
src=open('/home/user/DrivePlando/files/ai/N_EX940_BTL_n_ex.bdscript',encoding='utf-8-sig').read().replace('\r','')
L=src.split('\n')
def at(lbl): return next(i for i,l in enumerate(L) if l.startswith(lbl+':'))
def cut(a,b,new):
    global L
    i,j=at(a),at(b); L[i:j]=new.strip('\n').split('\n')
S={'new':'2, 10','rad':'2, 11','apos':'2, 12','chg':'1, 12','start':'1, 11','end':'1, 14','mid':'1, 15','len':'1, 67','ft':'0, 3','pos':'1, 147','dir':'1, 201','addf':'0, 45','fin':'1, 20','fout':'1, 19','flag':'1, 70','unflag':'1, 71','setpos':'1, 148','rnd':'1, 247','gnd':'1, 141','tgt':'2, 23','tpos':'1, 120','sheet':'1, 84','hp':'1, 228','rate':'1, 230','act':'1, 8','push':'1, 9','leave':'1, 28','karma':'2, 76','rng':'0, 18'}
def asm(t): return re.sub(r'@(\w+)',lambda m:'syscall '+S[m[1]],t)
txt={}
def name(n): txt[n]='TX_'+n; return ' pushFromPAi TX_'+n
def run(n,op='act'): return f' pushFromFSp 0\n{name(n)}\n @{op}\n'
from bdc import Compiler
import sys
FX=int(sys.argv[1]) if len(sys.argv)>1 else 1
def play(m): return f' pushFromFSp 0\n pushImm {m}\n pushImmf 4\n pushImm 0\n gosub 4, HOLD\n'
def tx(n): txt[n]='TX_'+n; return 'TX_'+n
EXT={'SPAWN':(['i','i','i'],'i'),'INITB':(['i'],None),'FREEB':(['i'],None),'RETARGET':(['i','i'],None)}
USE=[int(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else []; SUB={}  # effects in the file; stand-ins for the ones left out
def new(n):
    n=int(n)
    if n<0: return -1
    if n not in USE: n=SUB.get(n,n)
    return USE.index(n) if n in USE else None
def remap(t):
    def bind(m):
        k=new(m[2]); return (m[1] or '')+(f'fx_bind(o, {k}, {0 if m[1] else 1}, 0)' if k is not None else '0' if m[1] else 'pass')
    t=re.sub(r'(EF\w+ = )?fx_bind\(o, (\d+), 1, 0\)',bind,t)
    def at(m):
        k=new(m[1]); assert k is not None,m[0]; return f'fx_pos(b[0,v], {k}, '
    t=re.sub(r'fx_pos\(b\[0,v\], (\d+), ',at,t)
    for q in(132,136,140): t=re.sub(rf'b\[{q}\] = (\d\d+)(?=[;\n])',lambda m:f'b[{q}] = {new(m[1])}',t)
    def shot(m): v=[new(q) for q in m[2].split(',')]; assert None not in v,m[0]; return m[1]+', '.join(map(str,v))+')'
    t=re.sub(r'(?m)^(.*b\[\d+\] = fx_pos\(.*), 1, 0\)$',r'\1, 0, 0)',t)   # 0 = the AI keeps the effect and gives it back; 1 = the game frees it when it ends
    return re.sub(r'(?m)^( +SHOT\(.*?, )(-?\d+, -?\d+, -?\d+)\)$',shot,t)
SRC=open('/home/user/kh1boss/ai/moves.py').read(); SRC=remap(SRC) if FX else SRC
C=Compiler(SRC,EXT,tx,{'PHASE':'WPHASE','COUNT':'WCOUNT','STEPN':'WSTEP','GRABBED':'WGRAB','WRONG':'WWRONG','SEALED':'WSEAL','HITF':'WHITF','HITN':'WHITN','HIDDEN':'WHIDE','RESTM':'WRESTM','RESTT':'WRESTT','MAGN':'WMAGN','EFORB':'WEFA','EFSWA':'WEFB','EFSWB':'WEFC','EFCHA':'WEFD','EFCHB':'WEFE','EFBLA':'WEFF','EFBLB':'WEFG','EFTRA':'WEFH','EFTRB':'WEFI','EFSHI':'WEFJ','EFHAN':'WEFK','DARK':'WDARK'},{'FX':FX})
HELP=C.compile().replace(', SPAWN\n',', L1289\n').replace(', INITB\n',', L524\n').replace(', FREEB\n',', L1153\n').replace(', RETARGET\n',', L3289\n')
acts={}
MB='L4304: ;___label for action pushFromPAi L4624 ; ___ai mode_battle\n popToSp 0\n pushFromFSp 0\n gosub 4, BATTLE\n ret'
DEAD='''L2777: ; final motion, fade and leave
 popToSp 0
 pushFromFSp 0
 gosub 4, DEATH
 pushFromFSp 0
 @leave
 gosub 4, L2766
 ret'''
LEAVE='''L2710: ;___label for action pushFromPAi L4763 ; ___ai leave
 popToSp 0
 pushFromFSp 0
 pushImm 3
 @flag
'''+play(202)+''' pushFromFSp 0
 fetchValue 4
 pushImmf 30
 @fout
 pushImmf 30
 gosub 4, L1528
 pushFromFSp 0
 @leave
 gosub 4, L2766
 ret'''
REV='L3487: ;___label for action pushFromPAi L4729 ; ___ai revenge\n popToSp 0\n pushFromFSp 0\n gosub 4, REVENGE\n ret'
# replace bodies (later ones first, so the labels stay findable)
cut('L4304','L4416',asm(MB))
cut('L4258','L4304' ,asm(HELP+'\n'.join(acts.values())))
i,j=at('L3756'),at('L3863'); L[i:j]=[]          # atk_combo, atk_dush
i,j=at('L3925'),at('L3965'); L[i:j]=[]          # atk_dush_escape
i,j=at('L3977'),at('L4083'); L[i:j]=[]          # atk_jump
i,j=at('L4135'),at('FLATDIST'); L[i:j]=[]           # jump shockwave
cut('L3487','L3546',asm(REV)); cut('L2777','L2864',asm(DEAD)); cut('L2710','L2766',asm(LEAVE))
s='\n'.join(L)
# action table: drop the old attacks, add the new ones
def row(lbl,flag,ent): return f' pushFromPWp W108\n pushFromPAi {lbl}\n pushImm {flag}\n pushImm {ent}\n'+' pushImm 0\n'*8+' syscall 1, 6 ; trap_act_table_add (12 in, 0 out)\n'
ent={'warp':'WARP','warp_thru':'WARPT','atk_blades':'THROW','kh1_walk':'WALK','kh1_idle':'IDLE','atk_lunge':'LUNGE','atk_dance':'DANCE','atk_ring':'RING','atk_laser':'LASER','atk_grab':'GRAB','stance':'STANCE','gravity':'GRAVITY'}
SOFT={'kh1_walk','kh1_idle','gravity'}   # a hit interrupts these, like the rests inside mode_battle
for old in('atk_combo','atk_dush','atk_dush_escape','atk_jump','atk_dark'):
    s,n=re.subn(r' pushFromPWp W108\n pushFromPAi L\d+ ; ___ai '+old+r' \(L\d+\)\n(?:.*\n){10} syscall 1, 6 .*\n','',s); assert n==1,(old,n)
k=s.index(' pushFromFSp 0\n pushImmf 8\n gosub 4, L4416'); s=s[:k]+''.join(row('TX_'+n,100 if n in SOFT else 200,e) for n,e in ent.items())+s[k:]
for n in('idle_short','mode_battle','revenge'): s=s.replace('TX_'+n+'\n',re.search(r'(L\d+):\nTXT\d+:\n db \''+n+"'",s)[1]+'\n')
db=''.join(f"TX_{n}:\n db '{n}'"+(',0' if (len(n)+1)%2==0 else ',0,0')+'\n' for n in ent)
s=s.replace('\n section .bss','\n'+db+'\n section .bss')
s=s.replace('- Key: 13\n  Addr: TR13\n','')
# visible and logged signs of life
def say(t): txt2.append(t); return f' pushFromPAi SAY_{t}\n syscall 0, 2\n'
txt2=[]
def ins(lbl,after,new):
    global s
    k=s.index('\n'+lbl+':')+1; k=s.index(after,k)+len(after); s=s[:k]+new+s[k:]
ins('TR0',' popToSp 0\n',say('kh1unk_TR0_init'))
ins('L1476',' gosub 4, L1501\n',say('kh1unk_TR1_start')+play(210)+play(212)+say('kh1unk_TR1_loop'))
ins('L2770',' popToSp 0\n',say('kh1unk_dead'))
for n,e in {**ent,'mode_battle':'L4304'}.items(): ins(e,' popToSp 0\n',say('kh1unk_act_'+n))
s=s.replace('\n section .bss','\n'+''.join(f"SAY_{t}:\n db '{t}'"+(',0' if len(t)%2 else ',0,0')+'\n' for t in txt2)+'\n section .bss')
s=s.replace('WorkSize: 4208','WorkSize: 4304'); s=s.rstrip()+'\nWPHASE:\n resb 4\nWCOUNT:\n resb 4\nWSTEP:\n resb 4\nWGRAB:\n resb 4\nWWRONG:\n resb 4\nWHIDE:\n resb 4\nWRESTM:\n resb 4\nWRESTT:\n resb 4\nWMAGN:\n resb 4\nWSEAL:\n resb 4\nWHITF:\n resb 4\nWHITN:\n resb 4\nWDARK:\n resb 4\n'+''.join(f'WEF{k}:\n resb 4\n' for k in 'ABCDEFGHIJK')
ins('TR0',' popToSp 0\n',''.join(f' pushImm 0\n popToWp {w}\n' for w in('WPHASE','WCOUNT','WSTEP','WGRAB','WWRONG','WHIDE','WRESTM','WRESTT','WMAGN','WSEAL','WHITF','WHITN','WDARK','WEFA','WEFB','WEFC','WEFD','WEFE','WEFF','WEFG','WEFH','WEFI','WEFJ','WEFK')))
s=s.replace('- Key: 16\n  Addr: TR16\n','').replace('Name: n_ex940_btl','Name: b_ex3010')
assert s.count(' pushImm 130\n')==1; s=s.replace(' pushImm 130\n',' pushImm 252\n')
# commands of the grab, as in Lingering Will (B_EX420): (player, command, target); 723 Escape, 722 Fall
s=s.replace('- Key: 1\n  Addr: TR1\n','- Key: 11\n  Addr: TR11\n- Key: 6\n  Addr: TR6\n- Key: 1\n  Addr: TR1\n'); assert 'TR11' in s
s=s.replace('\nTR1:','\nTR11:\n popToSp 0\n popToSp 4\n popToSp 8\n pushFromFSp 4\n pushImm 723\n sub\n eqz\n jz TR11F\n pushImm 0\n popToWp WGRAB\n pushImm 0\n popToWp WSEAL\n ret\nTR11F:\n pushFromFSp 4\n pushImm 722\n sub\n eqz\n jz TR11E\n pushImm 1\n popToWp WWRONG\nTR11E:\n ret\nTR6:\n popToSp 0\n pushImm 1\n popToWp WHITF\n pushFromFSp 0\n syscall 2, 92\n jz TR6E\n pushImm 2\n popToWp WHITF\nTR6E:\n ret\nTR1:',1)   # trigger 6 = the boss was hit (damage); 2,92 = by a finisher
s=re.sub(r'; codeRevealer:.*','; codeRevealer: ',s)
open('/home/user/kh1boss/ai/B_EX3010_b_ex.bdscript','w').write(s)
