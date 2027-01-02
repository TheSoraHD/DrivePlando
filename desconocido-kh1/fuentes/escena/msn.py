"""EH14_MS103.bar: the boss' introduction when the scene is skipped = Xemnas 1's (event re_13-1a), centred on the player, instead of Twilight Thorn's."""
import struct
S='/tmp/w/ms/WI01_MS101_2.ev'; B='/home/user/kh1boss/mod21/files/msn/EH14_MS103.bar'; O='/home/user/kh1boss/scene/EH14_MS103.bar'
b=open(B,'rb').read(); ev=bytearray(open(S,'rb').read()); n=struct.unpack_from('<I',b,4)[0]
E=[(b[16+16*i:24+16*i],*struct.unpack_from('<II',b,24+16*i)) for i in range(n)]; D=[b[o:o+s] for _,o,s in E]
k=[i for i,x in enumerate(E) if struct.unpack_from('<H',x[0])[0]==22 and x[0][4:6]==b'0a']; assert len(k)==1; D[k[0]]=bytes(ev)
t=bytearray(D[0]); assert struct.unpack_from('<H',E[0][0])[0]==2 and t[0x1c:0x24]==bytes.fromhex('0100010002000000'),t[:48].hex(); struct.pack_into('<H',t,0x22,566); D[0]=bytes(t)   # the camera goes with the player (object 566), as in the Organization's missions
o=bytearray(b[:16+16*n])
for i,(h,_,_) in enumerate(E):
    o+=b'\0'*(-len(o)%16); struct.pack_into('<II',o,24+16*i,len(o),len(D[i])); o+=D[i]
o+=b'\0'*(-len(o)%16); open(O,'wb').write(o); print(len(b),len(o))
