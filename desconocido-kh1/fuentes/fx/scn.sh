S=/mnt/project-files/desconocido-kh1/originales-escena; cd /home/user/kh1boss/fx
# 2 = the lightning that Sora stops. KH1 hangs it from the hand and draws it 800 units along the arm; here it is laid from the hand to the point of effect 4, which is where Sora is hit
SCN='{"2":[-480,-171,0,270,3.7],"4":[476,-110,0,270],"5":[-1990,-2664,556,0],"6":[0,0,0,0],"7":[536,0,0,0],"9":[-535,0,-2,0]}' python3 mkpax.py $S/pc_008.dpx x eh_event_609.pax 0,1,2,3,4,5,6,7,8,9 png609 0
SCN='{}' python3 mkpax.py $S/pc_009.dpx x eh_event_610.pax 0,1,2 png610 0
