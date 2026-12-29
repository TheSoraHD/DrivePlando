"""Own attacks of the Unknown for 00battle.bin (atkp), built from the values that KH2's bosses use. Run with the original file to write atkp.yml."""
import struct,sys
b=open(sys.argv[1],'rb').read(); n=struct.unpack_from('<I',b,4)[0]; o=next(struct.unpack_from('<HH4sII',b,16+16*i)[3] for i in range(n) if b[16+16*i+4:20+16*i+4]==b'atkp')
N='SubId Id Type CriticalAdjust Power Team Element EnemyReaction EffectOnHit KnockbackStrength1 KnockbackStrength2 Unknown Flags RefactSelf RefactOther ReflectedMotion ReflectHitBack ReflectAction ReflectHitSound ReflectRC ReflectRange ReflectAngle DamageEffect Switch Interval FloorCheck DriveDrain RevengeDamage AttackTrReaction ComboGroup RandomEffect Kind HpDrain'.split()
F='<HHBBHBBBBhhhBBBBhiiHBbBBHBBBBBBBB'; cnt=struct.unpack_from('<I',b,o+4)[0]; R=[dict(zip(N,struct.unpack_from(F,b,o+8+48*i))) for i in range(cnt)]
row=lambda i:dict(next(r for r in R if r['Id']==i and r['SubId']==0))
FL=['BGHit','LimitPAX','Land','CapturePAX','ThankYou','KillBoss']
# id: base, changes. RefactOther 1 = Sora's guard stops it; 2 with type 1 = it goes through the guard; RefactSelf 0 = the attack itself bounces, 2 = the boss does not stagger
A={2100:(1204,dict(Power=50,RefactSelf=2)),            # blades
   2101:(1836,dict(Power=65)),                         # last blow
   2102:(1204,dict(Power=40,Type=1,RefactSelf=2,RefactOther=2)),                         # bullets and thrown orbs
   2103:(1204,dict(Power=25,Type=1,RefactSelf=2,RefactOther=2,Interval=16)),# laser rain
   2104:(1204,dict(Power=5)),                          # grab
   2105:(1836,dict(Power=25)),                         # shield
   2106:(2029,dict(Power=25,EnemyReaction=0,KnockbackStrength1=0,ComboGroup=0))}   # wrong command in the grab; 2029 is Lingering Will's (Power 400)
if __name__=='__main__':
    for i in(1204,1836,1601): print({k:v for k,v in row(i).items() if v})
    assert not {r['Id'] for r in R}&set(A) and max(r['Id'] for r in R)<2100
    out=''
    for i,(base,ch) in A.items():
        r=row(base); r.update(ch,Id=i)
        f=', '.join(x for k,x in enumerate(FL) if r['Flags']>>k&1) or '0'
        out+='- '+'  '.join(f'{k}: {f if k=="Flags" else r[k]}\n' for k in N)
    open('/home/user/kh1boss/atkp.yml','w').write(out); print(out[:900])
