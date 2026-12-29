import os,shutil,re,sys,zipfile,subprocess
R='/home/user/kh1boss/'; o=R+'mod13'; BGM=698; LG=['fr','gr','it','sp','uk','jp']
shutil.rmtree(o,ignore_errors=True); shutil.copytree(R+'mod11',o); y=open(o+'/mod.yml').read()
F=o+'/files/'
for a,b in(('scene/609.ev','ard/eh14/609.ev'),('scene/119.ev','ard/eh14/119.ev'),('scene/evt_3a.areadataprogram','ard/eh14/evt_3a.areadataprogram'),('scene/evt_65.areadataprogram','ard/eh14/evt_65.areadataprogram'),('scene/eh.yml','msg/eh.yml')):
    os.makedirs(os.path.dirname(F+b),exist_ok=True); shutil.copy(R+a,F+b)
os.makedirs(F+'anm'); out=''
E='  source:\n'
for n in sorted(os.listdir(R+'scene/anb')):
    if n[5]!='0' or n[6]!='0' or n[7]>'6' : continue
    if n in('EEX90011E.anb','EEX90012E.anb','EEX90013E.anb'): continue
    shutil.copy(R+'scene/anb/'+n,F+'anm/'+n)
    out+=f'- name: anm/us/ex/b_ex3010/{n}\n  method: copy\n  multi:\n'+''.join(f'  - name: anm/{l}/ex/b_ex3010/{n}\n' for l in ['fm']+LG)+E+f'  - name: files/anm/{n}\n'
out+=f'- name: bgm/music{BGM}.win32.scd\n  method: copy\n{E}  - name: bgm/music087.win32.scd\n    type: internal\n'
out+='- name: msg/us/eh.bar\n  method: binarc\n  multi:\n'+''.join(f'  - name: msg/{l}/eh.bar\n' for l in LG)+E+'  - name: eh\n    type: list\n    method: kh2msg\n    source:\n    - name: files/msg/eh.yml\n      language: en\n'
add=''.join(f'  - name: "{n}"\n    type: Event\n    method: copy\n    source:\n    - name: files/ard/eh14/{n}.ev\n' for n in('609','119'))+''.join(f'  - name: evt\n    type: AreaDataScript\n    method: areadatascript\n    source:\n    - name: files/ard/eh14/evt_{p}.areadataprogram\n' for p in('3a','65'))
LL=['us','fr','gr','it','sp','uk','jp','fm']
shutil.copy(R+'fx/all.a.us',F+'obj/B_EX3010.a.us'); os.makedirs(F+'se',exist_ok=True); shutil.copy(R+'se/se870',F+'se/se870')
out+='- name: remastered/obj/B_EX3010.a.us/se/obj/se870\n  method: copy\n  multi:\n'+''.join(f'  - name: remastered/obj/B_EX3010.a.{l}/se/obj/se870\n' for l in LL[1:])+E+'  - name: files/se/se870\n'
k='    - name: files/ard/eh14/b_40.yml\n'; assert y.count(k)==1; y=y.replace(k,k+add)+out
y=re.sub(r'title: .*','title: "Drive Plando - Desconocido de KH1 (prueba 13)"',y,count=1); y=re.sub(r'(?m)^description: .*','description: "Prueba 13: sonidos de los ataques, duracion de los efectos, escudo delante y los dos cierres de la 12 corregidos."',y,count=1)
open(o+'/mod.yml','w').write(y)
open(o+'/LEEME.md','w').write('# Desconocido de KH1: prueba 13 (Steam)\n\nQuita la prueba anterior. Usa una copia de tu partida y deja activado el Debug Log. Solo cambia el combate de Luxord (portal e historia).\n\nCorrige los dos cierres de la 12, la duracion de los efectos y la posicion del escudo, y anade los sonidos de los ataques. La escena empieza directamente en Sora. La escena final sigue siendo la de Luxord.\n')
q=subprocess.run(['dotnet',R+'tst/bin/Debug/net8.0/tst.dll',o,R+'ai/all.bdx'],capture_output=True,text=True,cwd=R+'tst'); print(q.stdout[-2500:],q.stderr[-1500:]); assert q.returncode==0
z='/mnt/project-files/desconocido-kh1/desconocido-kh1-prueba-13.zip'
with zipfile.ZipFile('/tmp/w/t.zip','w',zipfile.ZIP_DEFLATED) as Z:
    for b,_,fs in os.walk(o):
        for f in sorted(fs): Z.write(b+'/'+f,os.path.relpath(b+'/'+f,o))
shutil.copy('/tmp/w/t.zip',z); print(z,os.path.getsize(z))
