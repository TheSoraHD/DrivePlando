set -e
cd /home/user/kh1boss/fx
L=0,1,2,3,4,7,8,9,10,11,12,13,14,15,17,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,36,37,38,39,40,41,42,43,45,46,48,49,51,68,69,70,71,133
python3 mkpax.py ../xa_ex_3010.mdls x all.a.us $L pngall 0 | grep -v "^[0-9]"
python3 mkpax.py ../xa_ex_3010.mdls x known.a.us $L pngknown 1 | grep -v "^[0-9]"
cd ../ai; python3 build.py 1 $L; python3 chk.py B_EX3010_b_ex.bdscript | tail -2; python3 depth.py B_EX3010_b_ex.bdscript | tail -1
dotnet ../bdxio/OpenKh.Command.Bdxio.dll encode B_EX3010_b_ex.bdscript all.bdx | tail -1; cp B_EX3010_b_ex.bdscript all.bdscript; ls -la all.bdx ../fx/*.a.us
