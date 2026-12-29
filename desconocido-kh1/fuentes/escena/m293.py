"""KH1 Sora motions, 408-bone face model -> the 293-bone model (same body rig)"""
import sys,struct; sys.path.insert(0,'/home/user/gaithern/kh1-evdl-tools/anim')
import kh1_mset as K, kh1_pose as P, numpy as np
U='/mnt/user-data/uploads/'
MODEL=P.read_model_from_data(open(U+'d09611b6-xa_ex_0010.mdls','rb').read())
def slot(n,s):
    e=open(f'/tmp/w/kh1/pc13_{n}.evm','rb').read(); k=struct.unpack_from('<I',e,4)[0]; o=struct.unpack_from(f'<{k}I',e,8); B=e[o[s]:]
    h=struct.unpack_from('<5I',B,0); d=struct.unpack_from(f'<{(h[3]-h[2])//4}I',B,h[2]); T=K.motion_table_offsets(B)
    return lambda i:K.read_motion(B,T[d[i]&0xfff])
back={**{i:i for i in range(102)},**{i-1:i for i in range(103,154)},**{i+115:i for i in range(195,293)},309:194}
def to293(m,ref):
    m=dict(m); m['channels']=[dict(c,bone=back[c['bone']]) for c in m['channels'] if c['bone'] in back]
    m['overrides']=[dict(c,bone=back[c['bone']]) for c in m['overrides'] if c['bone'] in back]
    f=list(ref['bone_flags'])
    for a,b in back.items(): f[b]=m['bone_flags'][a]
    m['bone_flags']=f; m['bones']=293; return m
def pose(m,t): 
    r=P.pose_from_data(MODEL,m,float(t),floor_height=None); return np.array(r['world_matrices']).reshape(-1,4,4),np.array(r['root_position'])
