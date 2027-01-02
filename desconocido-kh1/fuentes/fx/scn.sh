S=/mnt/project-files/desconocido-kh1/originales-escena; cd /home/user/kh1boss/fx
# 2 = the lightning that Sora stops. KH1 hangs it from the hand and draws it 800 units along the arm; here it is laid from the hand to the point of effect 4, which is where Sora is hit
# 10 = the dark portal the party comes out of. KH1 uses effect 6 of always.dpx; since test 33 it is KH2's corridor of darkness, put in its place by kh2portal.py
python3 mergedpx.py $S/pc_008.dpx $S/always.dpx 6 10 /tmp/w/609m.dpx
SCN='{"2":[-480,-171,0,270,3.7],"4":[476,-110,0,270],"5":[-1990,-2664,556,0],"6":[0,0,0,0],"7":[536,0,0,0],"9":[-535,0,-2,0],"10":[2100,-170,375,255]}' python3 mkpax.py /tmp/w/609m.dpx x eh_event_609.pax 0,1,2,3,4,5,6,7,8,9,10 png609 0
python3 kh2portal.py $S/eh_event_301/eh_event_301.pax $S/eh_event_301 eh_event_609.pax 10 2100 375 240 png609
SCN='{}' python3 mkpax.py $S/pc_009.dpx x eh_event_610.pax 0,1,2 png610 0
