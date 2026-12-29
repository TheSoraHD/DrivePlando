import os,shutil,re,sys,zipfile,subprocess
R='/home/user/kh1boss/'; o=R+'mod22'; BGM=698; LG=['fr','gr','it','sp','uk','jp']
shutil.rmtree(o,ignore_errors=True); shutil.copytree(R+'mod11',o); y=open(o+'/mod.yml').read()
F=o+'/files/'
for a,b in(('scene/609.ev','ard/eh14/609.ev'),('scene/119.ev','ard/eh14/119.ev'),('scene/610.ev','ard/eh14/610.ev'),('scene/evt_3a.areadataprogram','ard/eh14/evt_3a.areadataprogram'),('scene/evt_65.areadataprogram','ard/eh14/evt_65.areadataprogram'),('scene/eh.yml','msg/eh.yml')):
    os.makedirs(os.path.dirname(F+b),exist_ok=True); shutil.copy(R+a,F+b)
os.makedirs(F+'anm'); out=''
E='  source:\n'
for n in sorted(os.listdir(R+'scene/anb')):
    shutil.copy(R+'scene/anb/'+n,F+'anm/'+n)
    out+=f'- name: anm/us/ex/b_ex3010/{n}\n  method: copy\n  multi:\n'+''.join(f'  - name: anm/{l}/ex/b_ex3010/{n}\n' for l in ['fm']+LG)+E+f'  - name: files/anm/{n}\n'
os.makedirs(F+'anm_sora')
for n in sorted(x for x in os.listdir(R+'scene/hanb') if x.startswith('EEX90')):    # Sora's KH1 motions for the scenes
    shutil.copy(R+'scene/hanb/'+n,F+'anm_sora/'+n)
    out+=f'- name: anm/us/ex/h_ex500/{n}\n  method: copy\n  multi:\n'+''.join(f'  - name: anm/{l}/ex/h_ex500/{n}\n' for l in ['fm']+LG)+E+f'  - name: files/anm_sora/{n}\n'
out+=f'- name: bgm/music{BGM}.win32.scd\n  method: copy\n{E}  - name: bgm/music087.win32.scd\n    type: internal\n'
out+='- name: msg/us/eh.bar\n  method: binarc\n  multi:\n'+''.join(f'  - name: msg/{l}/eh.bar\n' for l in LG)+E+'  - name: eh\n    type: list\n    method: kh2msg\n    source:\n    - name: files/msg/eh.yml\n      language: en\n'
add=''.join(f'  - name: "{n}"\n    type: Event\n    method: copy\n    source:\n    - name: files/ard/eh14/{n}.ev\n' for n in('609','119','610'))+''.join(f'  - name: evt\n    type: AreaDataScript\n    method: areadatascript\n    source:\n    - name: files/ard/eh14/evt_{p}.areadataprogram\n' for p in('3a','65'))
LL=['us','fr','gr','it','sp','uk','jp','fm']
shutil.copy(R+'fx/all.a.us',F+'obj/B_EX3010.a.us'); os.makedirs(F+'se',exist_ok=True); shutil.copy(R+'se/se870',F+'se/se870')
out+='- name: remastered/obj/B_EX3010.a.us/se/obj/se870\n  method: copy\n  multi:\n'+''.join(f'  - name: remastered/obj/B_EX3010.a.{l}/se/obj/se870\n' for l in LL[1:])+E+'  - name: files/se/se870\n'
for i in range(35): assert os.path.exists(F+f'remastered/fx/-{i}.dds'); shutil.copy(R+f'fx/pngall/-{i}.dds',F+f'remastered/fx/-{i}.dds')   # HD textures of the combat effects
# own attacks
shutil.copy(R+'atkp.yml',F+'atkp.yml'); out+='- name: 00battle.bin\n  method: binarc\n'+E+'  - name: atkp\n    type: List\n    method: listpatch\n    source:\n    - name: files/atkp.yml\n      type: atkp\n'
# effects of the two scenes
os.makedirs(F+'event',exist_ok=True)
for e in('609','610'):
    P=f'eh_event_{e}.pax'; shutil.copy(R+'fx/'+P,F+'event/'+P); out+=f'- name: event/effect/{P}\n  method: copy\n{E}  - name: files/event/{P}\n'
    for i in range(len(os.listdir(R+f'fx/png{e}'))):
        shutil.copy(R+f'fx/png{e}/-{i}.dds',F+f'event/{e}-{i}.dds'); out+=f'- name: remastered/event/effect/{P}/-{i}.dds\n  method: copy\n{E}  - name: files/event/{e}-{i}.dds\n'
# room with the text cards
y=re.sub(r'- name: remastered/map/jp/eh14\.map/-\d+\.png\n(?:  .*\n)+','',y); assert 'remastered/map' not in y
shutil.copy(R+'room14/room.map',F+'map/eh14.map'); shutil.rmtree(F+'remastered/map'); os.makedirs(F+'remastered/map')
order=open(R+'room14/order.txt').read().split(); assert sorted(map(int,order))==list(range(len(order)))
for i,k in enumerate(order):
    shutil.copy(R+f'room14/hd/{int(k):03d}.png',F+f'remastered/map/-{i}.png')
    out+=f'- name: remastered/map/jp/eh14.map/-{i}.png\n  method: copy\n  multi:\n'+''.join(f'  - name: remastered/map/{l}/eh14.map/-{i}.png\n' for l in ['us','fr','gr','it','sp','uk'])+f'  - name: remastered/map/eh14.map/-{i}.png\n'+E+f'  - name: files/remastered/map/-{i}.png\n'
# introduction of the boss (Xemnas 1's), voices and sounds of the scenes
shutil.copy(R+'scene/EH14_MS103.bar',F+'msn/EH14_MS103.bar'); os.makedirs(F+'voice')
for n in sorted(os.listdir(R+'scene/voice')):
    shutil.copy(R+'scene/voice/'+n,F+'voice/'+n); out+=f'- name: voice/us/event/{n}\n  method: copy\n  multi:\n'+''.join(f'  - name: voice/{l}/event/{n}\n' for l in LL[1:])+E+f'  - name: files/voice/{n}\n'
k='    - name: files/ard/eh14/b_40.yml\n'; assert y.count(k)==1; y=y.replace(k,k+add)+out
y=re.sub(r'title: .*','title: "Drive Plando - Desconocido de KH1 (prueba 22)"',y,count=1); y=re.sub(r'(?m)^description: .*','description: "Prueba 22: voces y sonidos en las escenas, boca de Sora, presentacion de Xemnas 1 y volumen de los ataques."',y,count=1)
open(o+'/mod.yml','w').write(y)
open(o+'/LEEME.md','w').write(open(R+'leeme22.md').read())
q=subprocess.run(['dotnet',R+'tst/bin/Debug/net8.0/tst.dll',o,R+'ai/all.bdx'],capture_output=True,text=True,cwd=R+'tst'); print(q.stdout[-2500:],q.stderr[-1500:]); assert q.returncode==0
z='/mnt/project-files/desconocido-kh1/desconocido-kh1-prueba-22.zip'
with zipfile.ZipFile('/tmp/w/t.zip','w',zipfile.ZIP_DEFLATED) as Z:
    for b,_,fs in os.walk(o):
        for f in sorted(fs): Z.write(b+'/'+f,os.path.relpath(b+'/'+f,o))
shutil.copy('/tmp/w/t.zip',z); print(z,os.path.getsize(z))
