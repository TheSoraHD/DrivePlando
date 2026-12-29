import os,shutil,re,sys,zipfile
R='/home/user/kh1boss/'; LG=['us','fr','gr','it','sp','uk','jp']; order=open(R+'room/order.txt').read().split()
def build(tag,room,fx,desc,readme):
    o=R+'mod11'+tag; shutil.rmtree(o,ignore_errors=True); shutil.copytree(R+'mod5',o); os.remove(o+'/files/obj/B_EX3010P.mset')
    y=open(o+'/mod.yml').read(); head,rest=y.split('assets:\n',1)
    blocks=re.split(r'(?m)^(?=- name: )',rest); blocks=[b for b in blocks if b.strip()]
    out=[]
    def cp(dst,src,multi=()): 
        assert os.path.exists(o+'/'+src),src
        out.append(f'- name: {dst}\n  method: copy\n'+('  multi:\n'+''.join(f'  - name: {m}\n' for m in multi) if multi else '')+f'  source:\n  - name: {src}\n')
    for b in blocks:
        if 'N_HB550_BTL2' in b and fx: continue
        out.append(b)
    if fx:
        hd=not fx.endswith('0'); fx=fx.rstrip('0')
        shutil.copy(R+f'fx/{fx}.a.us',o+'/files/obj/B_EX3010.a.us'); cp('obj/B_EX3010.a.us','files/obj/B_EX3010.a.us',[f'obj/B_EX3010.a.{l}' for l in LG[1:]+['fm']])
        g=R+'fx/png'+fx; os.makedirs(o+'/files/remastered/fx')
        for i in range(len(os.listdir(g)) if hd else 0):
            shutil.copy(f'{g}/-{i}.dds',f'{o}/files/remastered/fx/-{i}.dds'); cp(f'remastered/obj/B_EX3010.a.us/-{i}.dds',f'files/remastered/fx/-{i}.dds',[f'remastered/obj/B_EX3010.a.{l}/-{i}.dds' for l in LG[1:]+['fm']])
    if room:
        os.makedirs(o+'/files/map'); shutil.copy(R+'room/room.map',o+'/files/map/eh14.map'); P=['map/jp/eh14.map']+[f'map/{l}/eh14.map' for l in LG if l!='jp']+['map/eh14.map']
        cp(P[0],'files/map/eh14.map',P[1:]); os.makedirs(o+'/files/remastered/map')
        for i,t in enumerate(order):
            shutil.copy(f'{R}room/hd/{int(t):03d}.png',f'{o}/files/remastered/map/-{i}.png'); cp(f'remastered/{P[0]}/-{i}.png',f'files/remastered/map/-{i}.png',[f'remastered/{p}/-{i}.png' for p in P[1:]])
        for f in('b_80','b_40'):   # the KH1 floor is flat at height 0
            p=f'{o}/files/ard/eh14/{f}.yml'; t=open(p).read(); t,n=re.subn(r'PositionY: \S+','PositionY: 0',t); print(f,n); open(p,'w').write(t)
    head=re.sub(r'title: .*',f'title: "Drive Plando - Desconocido de KH1 (prueba 11{tag})"',head); head=re.sub(r'description: .*',f'description: "{desc}"',head)
    open(o+'/mod.yml','w').write(head+'assets:\n'+''.join(out)); open(o+'/LEEME.md','w').write(readme)
    return o
C='''Quita la prueba anterior y activa solo una version cada vez. Usa una copia de tu partida y deja activado el Debug Log. Solo cambia el combate de Luxord (portal e historia).

'''
H=lambda t:f'# Desconocido de KH1: prueba 11{t} (Steam)\n\n'+C
V={'':(1,'all','Prueba 11: sala, efectos e IA de KH1 en el combate de Luxord, con espadas, escudo a tiempo y el cierre de la 7 y la 10 corregido.',H('')+'Sala, IA y efectos de KH1. Corrige el cierre de las pruebas 7 y 10, saca el escudo a su hora y muestra las espadas en los combos.\n')}
if __name__=='__main__':
    import subprocess
    for t,(room,fx,d,r) in V.items():
        o=build(t,room,fx,d,r)
        q=subprocess.run(['dotnet',R+'tst/bin/Debug/net8.0/tst.dll',o,R+f'ai/all.bdx'],capture_output=True,text=True,cwd=R+'tst'); print('=== 11'+t); print(q.stdout[-1500:],q.stderr[-1500:]); assert q.returncode==0
        z='/mnt/project-files/desconocido-kh1/desconocido-kh1-prueba-11'+t+'.zip'
        with zipfile.ZipFile('/tmp/w/t.zip','w',zipfile.ZIP_DEFLATED) as Z:
            for b,_,fs in os.walk(o):
                for f in sorted(fs): Z.write(b+'/'+f,os.path.relpath(b+'/'+f,o))
        shutil.copy('/tmp/w/t.zip',z); print(z,os.path.getsize(z))
