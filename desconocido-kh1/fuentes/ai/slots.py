import json
J=json.load(open('/home/user/kh1boss/conv/in.orig.json'))
extra={0:[3,4,5,6,17,19,47],2:[10,11,14,20,21,22,30,31,32,33,34,35,36,37,38,39,54,55],3:[131,132],4:[12,13,15],5:[23,24,40],6:[16],7:[18],8:[44],9:[45,46]}
for m in J['motions']: m['ids']=sorted(set(m['ids']+extra.get(m['anim'],[])))
json.dump(J,open('/home/user/kh1boss/conv/in.json','w'))
