# Combat of the Unknown. Every tick value is a 1/60 s frame, as in KH1. FX = original effects are available.
def FLATDIST(o) -> f:
    d = tpos(tgt(o)); p = pos(o)
    d = vsub(d, p); d[4] = 0.0
    return vlen(d)

def TODIR(o) -> v:
    d = tpos(tgt(o)); p = pos(o)
    d = vsub(d, p); d[4] = 0.0
    vnorm(d); d[12] = 1.0
    return d

def WAIT(t:f):
    while t > 0.0:
        yield_()
        t -= ft()

def FACE(o):
    d = TODIR(o)
    wish_dir(o, d)

def HOLD(o, m, blend:f, face):   # one motion from start to end
    motion_change(o[4], m, blend)
    t = motion_len(o, m) * 2.2 + 8.0
    yield_()
    while t > 0.0 and not motion_end(o[4]):
        if face: FACE(o)
        yield_()
        t -= ft()

def ACT(e) -> i:                 # the game reads the effect without checking it: a zero here closes it (exe offset 0x2be780)
    if e == 0: return 0
    return fx_act(e)

# These three give the effect back to the game, which frees it: the variable must take the 0 they return.
# Using the old value again closed the game (exe offset 0x4b01d5, test 12).
def KILL(e) -> i:                # gone at once (KH1 KillEffect)
    if e != 0: fx_kill(e)
    return 0

def STOP(e) -> i:                # the loop ends and the rest plays out (KH1 StopEffect)
    if e != 0:
        if fx_act(e): fx_stop(e)
        else: fx_kill(e)
    return 0

def FADE(e, t:f) -> i:           # KH1 FadeOutAndKillEffect
    if e != 0:
        if fx_act(e): fx_fade(e, t, 1)
        else: fx_kill(e)
    return 0

def SWORDS(o, on):               # KH1 keeps effects 1 and 2 on the swords; the travel orb (0) takes their place while hidden
    if FX:
        if on:
            EFORB = STOP(EFORB)
            if not ACT(EFSWA):
                EFSWA = KILL(EFSWA)
                EFSWA = fx_bind(o, 2, 1, 0)
            if not ACT(EFSWB):
                EFSWB = KILL(EFSWB)
                EFSWB = fx_bind(o, 1, 1, 0)
        else:
            EFSWA = KILL(EFSWA)
            EFSWB = KILL(EFSWB)

def SHIELDOFF(o):
    if FX: EFSHI = KILL(EFSHI)

def BLADESOFF(o):                # blades last over several motions, so the AI ends them (KH1 subs 98/100/102)
    if FX:
        EFBLA = STOP(EFBLA); EFBLB = STOP(EFBLB); EFTRA = STOP(EFTRA); EFTRB = STOP(EFTRB)
        EFSHI = KILL(EFSHI)

def DARKEN(o):                   # the room goes dark in the final attack, exactly as Roxas, Xigbar and others of KH2 do it
    if DARK == 0:
        DARK = light_new(0); light_flag(DARK, 1)
    light_color(DARK, 60, 60, 60, 60.0)

def LIGHTEN(o):
    if DARK != 0: light_out(DARK, 30.0)
    DARK = 0

def ENDCHARGE(o):                # laser charge on the chest, light on the hand
    LIGHTEN(o)
    if FX:
        EFHAN = STOP(EFHAN)
        EFCHA = FADE(EFCHA, 32.0); EFCHB = FADE(EFCHB, 32.0)

def GLIDE(o, through, delay:f):  # vanish, slide unseen, reappear (KH1 sub 23/24/25)
    HIDDEN = 1
    flag(o, 3)
    FACE(o)
    motion_change(o[4], 202, 0.0)
    obj_se(o, 870048)
    fadeout(o[4], 8.0)
    if FX:
        SWORDS(o, 0)
        EFORB = KILL(EFORB)
        EFORB = fx_bind(o, 0, 1, 0)
    WAIT(12.0 + delay)
    dst = tpos(tgt(o)); d = TODIR(o)
    dst = vadd(dst, vmul(d, 800.0))
    near = 50.0; spd = 20.0
    if not through:
        near = 300.0; spd = 32.0
    t = 90.0; stuck = 0.0
    last = pos(o)
    while t > 0.0 and stuck < 12.0:
        if GRAV(o): return
        if not through: dst = tpos(tgt(o))
        p = pos(o); d = vsub(dst, p); d[4] = 0.0
        if vlen(d) < near: break
        vnorm(d); d[12] = 1.0
        move(o, d, spd)
        yield_()
        t -= ft()
        p = pos(o); d = vsub(p, last); last = p
        if vlen(d) < spd * 0.1: stuck += ft()
        else: stuck = 0.0
    WAIT(15.0)
    d = TODIR(o); set_dir(o, d)
    motion_start(o[4], 0, 0.0)
    fadein(o[4], 8.0)
    unflag(o, 3)
    HIDDEN = 0
    SWORDS(o, 1)
    WAIT(10.0)

def WARP(o): GLIDE(o, 0, 35.0)
def WARPT(o): GLIDE(o, 1, 35.0)

def WALK(o):                     # KH1 sub 22
    if FLATDIST(o) <= 385.0: return
    HITF = 0
    motion_change(o[4], 1, 8.0)
    t = 120.0
    while t > 0.0 and FLATDIST(o) > 315.0:
        d = TODIR(o); wish_dir(o, d); move(o, d, 4.0)
        yield_()
        if GRAV(o): return
        if HITF:
            HURT(o); return
        t -= ft()
    motion_change(o[4], 0, 8.0)
    WAIT(4.0)

def IDLE(o):                     # KH1 sub 21
    motion_change(o[4], 0, 8.0)
    t = randr(20.0, 40.0); HITF = 0
    while t > 0.0:
        FACE(o); yield_()
        t -= ft()
        if GRAV(o): return
        if HITF:
            HURT(o); return

def HURT(o) -> i:                # KH1's stagger: 72 small, 74 from behind; a finisher sends it back with a somersault (76, or 77 from behind). HITF is set by trigger 6: 1 a hit, 2 a finisher. Returns 1 if it has started another action, 2 after a somersault
    while HITF:
        m = 72
        if HITF == 2: m = 76
        HITF = 0
        HITN += 1
        if HITN > 10:            # enough: it breaks out of the combo
            HITN = 0
            act(o, 'revenge')
            return 1
        d = TODIR(o); q = dir_(o)
        if d[0,f] * q[0,f] + d[8,f] * q[8,f] < 0.0:
            if m == 76: m = 77
            else: m = 74
        motion_start(o[4], m, 3.0)
        t = motion_len(o, m) * 2.2 + 8.0
        yield_()
        while t > 0.0 and not motion_end(o[4]):
            if m < 76 and HITF: break
            yield_(); t -= ft()
        if m > 75:               # in the air nothing stops it, and on landing the combo is over
            HITF = 0; HITN = 0
            return 2
    return 0

def GRAV(o) -> i:                # Magnet does here what Gravity does in KH1: it pulls the boss down (68 to 70 = Sora casting it)
    m = motion_id(player())
    if m < 68 or m > 70:
        MAGN = 0
        return 0
    if MAGN: return 0
    MAGN = 1
    if FLATDIST(o) > 900.0: return 0
    act(o, 'gravity')
    return 1

def GRAVITY(o):                  # KH1: effects 48 and 51, stunned; then the grab, or the lunge in the first phase
    SHOWUP(o)
    RESTT = 0
    STEPN = 2
    if PHASE > 0: STEPN = 50
    motion_change(o[4], 200, 4.0)
    if FX:
        fx_bind(o, 48, 1, 0); EFHAN = fx_bind(o, 51, 1, 0)
    t = 170.0; HITF = 0
    yield_()
    while t > 0.0:               # open to a whole combo: every hit staggers it
        if HITF:
            k = HURT(o)
            if k == 1:
                EFHAN = STOP(EFHAN)
                return
            if k == 2: break     # the finisher also ends the stun
            motion_change(o[4], 200, 4.0)
        elif motion_end(o[4]): break
        yield_(); t -= ft()
    EFHAN = STOP(EFHAN)

def REST(o) -> i:                # the opening after an attack; here a hit interrupts the boss
    t = itof(RESTT); RESTT = 0
    if t <= 0.0: return 0
    HITF = 0
    if RESTM != 0:
        motion_change(o[4], RESTM, 0.0)
        k = motion_len(o, RESTM) * 2.2 + 8.0
        yield_()
        while k > 0.0 and not HITF and not motion_end(o[4]):
            yield_(); k -= ft()
    if not HITF: motion_change(o[4], 0, 8.0)
    while t > 0.0:
        if HITF:
            if HURT(o) == 1: return 1
            motion_change(o[4], 0, 8.0)
        yield_()
        t -= ft()
        if GRAV(o): return 1
    return 0

def MSE(o, n, delay:f):          # KH1 motion sound: number in the boss's own bank, tick of the motion
    b = SPAWN(144, MSE_T, o)
    b[72] = n; b[84] = delay; b[92] = motion_id(o[4])

def MSE_T(b):
    INITB(b)
    yield_()
    while b[84,f] > 0.0 and motion_id(b[4]) == b[92]:
        b[84] = b[84,f] - ft(); yield_()
    if motion_id(b[4]) == b[92]: obj_se(b[0,v], 870000 + b[72])
    FREEB(b)

# ---- hits. block: 0 obj, 64 effect, 68 attack, 72 param, 76 radius, 80 bone, 84 delay, 88 active, 92 motion, 96 dir, 112 pos, 128 speed, 132 effect id, 136 end effect
def NEWB(o, fn, param, rad:f) -> i:
    b = SPAWN(176, fn, o)
    b[72] = param; b[76] = rad; b[92] = motion_id(o[4])
    return b

def BLADE(o, bone_, param, rad:f, delay:f, active:f):
    b = NEWB(o, BLADE_T, param, rad)
    b[80] = bone_; b[84] = delay; b[88] = active

def BLADES(o, param, rad:f, delay:f, active:f):   # right and left hand
    BLADE(o, 97, param, rad, delay, active)
    BLADE(o, 168, param, rad, delay, active)

def BLADE_T(b):                  # a sphere on the middle of the blade while its motion lasts
    INITB(b)
    yield_()
    while b[84,f] > 0.0 and motion_id(b[4]) == b[92]:
        b[84] = b[84,f] - ft(); yield_()
    if motion_id(b[4]) == b[92]:
        b[68] = attack_new(b[0,v], b[72], -1, 0)
        attack_radius(b[68], b[76,f], 0.0)
        while b[88,f] > 0.0 and motion_id(b[4]) == b[92]:
            if b[80] >= 0:
                p = bone(b[0,v], b[80], vec(110.0, 0.0, 0.0, 1.0))
                p = GUARDABLE(b, p)
            else: p = AHEAD(b)
            attack_pos(b[68], p)
            if reflected(b[68]): break
            b[88] = b[88,f] - ft(); yield_()
    FREEB(b)

def AHEAD(b) -> v:               # the stance shield: in front of the chest
    d = dir_(b[0,v]); d[4] = 0.0
    vnorm(d); d[12] = 1.0
    p = vadd(pos(b[0,v]), vmul(d, 130.0))
    p[4] = p[4,f] - 100.0; p[12] = 1.0
    return p

def GUARDABLE(b, p:v) -> v:      # a blade that touches the target hits from the side of the boss, so that the guard can meet it
    q = tpos(tgt(b[0,v])); q[4] = q[4,f] - 80.0
    d = vsub(p, q)
    if vlen(d) < b[76,f] + 45.0:
        d = vsub(pos(b[0,v]), q); d[4] = 0.0
        if vlen(d) > 1.0:
            vnorm(d)
            p = vadd(q, vmul(d, 60.0))
    p[12] = 1.0
    return p

def SHOT(o, param, rad:f, p:v, d:v, spd:f, delay:f, life:f, charge, fly, end):
    b = NEWB(o, SHOT_T, param, rad)
    b[112,v] = p; b[96,v] = d
    b[84] = delay; b[88] = life; b[128] = spd; b[132] = fly; b[136] = end; b[140] = charge

def SHOT_T(b):                   # charge, aim at the target, fly, optional blast
    INITB(b)
    yield_()
    if b[140] >= 0: b[64] = fx_pos(b[0,v], b[140], b[112,v], 1, 0)
    while b[84,f] > 0.0:
        b[84] = b[84,f] - ft(); yield_()
    b[64] = KILL(b[64])
    FLY(b)

def FLY(b):
    if b[132] >= 0: b[64] = fx_pos(b[0,v], b[132], b[112,v], 1, 0)
    if b[140] >= 0:              # ring bullets are aimed when they leave
        d = tpos(tgt(b[0,v])); d[4] = d[4,f] - 80.0
        d = vsub(d, b[112,v]); vnorm(d); d[12] = 1.0
        b[96,v] = d
    b[68] = attack_new(b[0,v], b[72], -1, 0)
    attack_radius(b[68], b[76,f], 0.0)
    while b[88,f] > 0.0:
        vaddf(b[112,v], b[96,v], b[128,f] * ft())
        if ACT(b[64]):
            fx_setpos(b[64], b[112,v]); fx_setdir(b[64], b[96,v])
        attack_pos(b[68], b[112,v])
        if attack_hit(b[68]):
            if b[128,f] > 59.0: GRABBED = 1     # only the grab beam flies this fast
            break
        b[88] = b[88,f] - ft(); yield_()
    if b[136] >= 0:
        b[64] = KILL(b[64])
        p = pos(b[0,v]); y = p[4,f]          # KH1 puts the burst at fixed heights over the floor
        p = b[112,v]; p[4] = y - 160.0
        fx_pos(b[0,v], 28, p, 1, 0)
        p[4] = y - 120.0
        fx_pos(b[0,v], b[136], p, 1, 0)
        attack_pos(b[68], p)
        attack_radius(b[68], b[76,f] * 2.5, 0.0)
        t = 24.0
        while t > 0.0:
            yield_(); t -= ft()
    b[64] = KILL(b[64])          # the bullet loops: nothing else ends it
    FREEB(b)

# ---- attacks
def LUNGE(o):                    # KH1 sub 13
    motion_change(o[4], 213, 8.0)
    MSE(o, 50, 6.0); MSE(o, 48, 14.0)
    BLADES(o, 2100, 80.0, 6.0, 26.0)
    if FX:
        BLADESOFF(o)
        TICKFACE(o, 8.0)
        EFBLA = fx_bind(o, 11, 1, 0)
        TICKFACE(o, 4.0)
        EFTRA = fx_bind(o, 6, 1, 0)
    FINISH(o, 213, 1)
    motion_change(o[4], 214, 0.0)
    MSE(o, 49, 24.0); MSE(o, 46, 50.0)
    BLADES(o, 2100, 80.0, 24.0, 18.0)
    t = 30.0
    while t > 0.0:
        FACE(o); yield_(); t -= ft()
    FINISH(o, 214, 0)
    BLADESOFF(o)
    RESTM = 0; RESTT = 35

def TICKFACE(o, t:f):
    while t > 0.0:
        FACE(o); yield_(); t -= ft()

def FINISH(o, m, face):          # rest of the motion that is already running
    t = motion_len(o, m) * 2.2 + 8.0
    yield_()
    while t > 0.0 and motion_id(o[4]) == m and not motion_end(o[4]):
        if face: FACE(o)
        yield_(); t -= ft()

def STEP(o, m, spd:f, far:f, near:f): # one dance swing, chasing a point next to the target
    r = TODIR(o)
    r = roty(r, randr(-0.6, 0.6) + 3.1415927)
    r = vmul(r, randr(near, far))
    t = motion_len(o, m) * 2.2 + 8.0
    yield_()
    while t > 0.0 and motion_id(o[4]) == m and not motion_end(o[4]):
        d = tpos(tgt(o)); p = pos(o)
        d = vsub(vadd(d, r), p); d[4] = 0.0
        FACE(o)
        if vlen(d) > 30.0:
            vnorm(d); d[12] = 1.0
            move(o, d, spd)
        yield_(); t -= ft()

def DANCE(o):                    # KH1 sub 14
    motion_change(o[4], 215, 8.0)
    if FX:
        BLADESOFF(o)
        fx_bind(o, 4, 1, 0); fx_bind(o, 3, 1, 0)
        TICKFACE(o, 8.0)
        EFBLA = fx_bind(o, 8, 1, 0); EFBLB = fx_bind(o, 7, 1, 0)
    FINISH(o, 215, 1)
    if FX:
        EFTRA = fx_bind(o, 6, 1, 0); EFTRB = fx_bind(o, 5, 1, 0)
    spd = 10.0; m = 216
    while m <= 221:
        near = 150.0; far = 200.0
        if FLATDIST(o) > 400.0:
            spd = spd * 1.3; near = 50.0; far = 100.0
        motion_change(o[4], m, 0.0)
        if m > 216: obj_se(o, 869835 + m)
        if m == 216: BLADES(o, 2100, 80.0, 24.0, 36.0)
        if m == 217: BLADES(o, 2100, 80.0, 2.0, 40.0)
        if m == 218: BLADES(o, 2100, 80.0, 4.0, 38.0)
        if m == 219: BLADES(o, 2100, 80.0, 0.0, 22.0)
        if m == 220: BLADES(o, 2100, 80.0, 8.0, 60.0)
        if m == 221: BLADES(o, 2101, 110.0, 0.0, 18.0)
        STEP(o, m, spd, far, near)
        m += 1
    BLADESOFF(o)
    RESTM = 222; RESTT = 30

def BULLETS(o):                  # KH1 bd 01 (blue, 12) and bd 05 (red, 10): a fan that opens from the hand, charges and leaves one by one
    n = 0; k = 12; w = 0.5235988
    if PHASE == 2:
        k = 10; w = 0.6283185
        fx_bind(o, 69, 1, 0)
    else: fx_bind(o, 19, 1, 0)
    e = TODIR(o); s = roty(e, 1.5707963); s = vmul(s, 0.258819); e = vmul(e, 0.9659258)
    while n < k:                 # 15 degrees around the line to the target: they open into an upright circle
        a = itof(n) * w
        r = vadd(e, vmul(s, cos(a))); r[4] = sin(a) * -0.258819; r[12] = 1.0
        d = 78.0 + itof(n) * 2.0
        if PHASE == 2: d = 78.0 + itof(n) * 4.0
        BULLET(o, 97, r, 30.0, d)
        n += 1

def BULLET(o, hand, r:v, delay:f, charge:f):
    b = NEWB(o, RINGB_T, 2102, 40.0)
    b[80] = hand; b[96,v] = r; b[84] = delay; b[144] = charge
    b[88] = 60.0; b[128] = 54.0; b[136] = -1
    if PHASE == 2:
        b[132] = 70
        b[140] = 71
    else:
        b[132] = 20
        b[140] = 21

def RINGB_T(b):
    INITB(b)
    yield_()
    while b[84,f] > 0.0:
        b[84] = b[84,f] - ft(); yield_()
    b[112,v] = bone(b[0,v], b[80], vec(50.0, 0.0, 0.0, 1.0))
    b[64] = fx_pos(b[0,v], b[132], b[112,v], 1, 0)
    t = 15.0
    while t > 0.0:
        vaddf(b[112,v], b[96,v], 20.0 * ft())
        if ACT(b[64]):
            fx_setpos(b[64], b[112,v]); fx_setdir(b[64], b[96,v])
        yield_(); t -= ft()
    b[64] = KILL(b[64])
    b[64] = fx_pos(b[0,v], b[140], b[112,v], 1, 0)
    while b[144,f] > 0.0:
        b[144] = b[144,f] - ft(); yield_()
    b[64] = KILL(b[64])
    FLY(b)

def RING(o):                     # KH1 sub 8
    n = 0
    if PHASE == 2:
        n = ftoi(randr(3.0, 5.99))
        HOLD(o, 226, 8.0, 1)
        if FX:                   # red muzzle flash on the hand that fires
            EFHAN = KILL(EFHAN)
            EFHAN = fx_bind(o, 68, 1, 0)
    elif FX: BULLETS(o)
    STRAFE(o, n)
    RESTM = 0; RESTT = 20

def STRAFE(o, n):
    s = roty(TODIR(o), 1.5707963); c = 0.0
    while n >= 0:
        m = 227; spd = 16.0; w = -0.0244346
        if n == 0:
            m = 228; spd = 8.0; w = -0.0174533
            if FX and PHASE == 2:
                EFHAN = STOP(EFHAN)
                BULLETS(o)
        motion_start(o[4], m, 0.0)
        if not FX: BLADE(o, -1, 2100, 170.0, 4.0, 28.0)
        t = motion_len(o, m) * 2.2 + 4.0
        yield_()
        while t > 0.0 and motion_id(o[4]) == m and not motion_end(o[4]):
            s = roty(s, w * ft())
            move(o, s, spd); FACE(o)
            if m == 227:         # KH1 bd 05: a red bullet from the left hand every few ticks
                c -= ft()
                if FX and c <= 0.0:
                    c = 10.0; r = roty(TODIR(o), randr(-0.0175, 0.0175)); BULLET(o, 168, r, 0.0, 78.0)
            yield_(); t -= ft()
        n -= 1

def APPROACH(o, m):              # KH1 sub 10
    t = motion_len(o, m) * 2.2 + 8.0
    yield_()
    while t > 0.0 and motion_id(o[4]) == m and not motion_end(o[4]):
        FACE(o)
        if FLATDIST(o) > 400.0:
            d = TODIR(o); move(o, d, 10.0)
        yield_(); t -= ft()

def BEAM(o, ang:f, i):           # KH1 bd 03: a steady beam from the chest; i = its number, 0 to 4
    b = NEWB(o, BEAM_T, 2103, 60.0)
    d = roty(TODIR(o), ang); d[4] = 0.2
    vnorm(d); d[12] = 1.0
    b[96,v] = d; b[144,v] = vec(0.0, 0.0, 0.0, 1.0)
    b[80] = 0; b[84] = 0.0; b[88] = 0.0; b[132] = 0; b[140] = 0; b[160] = 150.0
    b[136] = i; b[128] = 180.0; b[164] = 0.0; b[168] = 0.0; b[172] = 0.0

def BEAMDIR(b):                  # KH1: a new aim every 50 to 70 ticks; the push towards it is fixed until the next one, so the beam swings past
    b[84] = b[84,f] - ft(); b[128] = b[128,f] - ft()
    if b[84,f] <= 0.0:
        b[84] = randr(50.0, 70.0)
        # KH1 shares the beams out: Sora, Donald, Goofy, halfway to Donald, halfway to Goofy. Sora is alone here: two points at his sides stand for them
        i = b[136]
        if b[128,f] <= 0.0: i = ftoi(randr(0.0, 4.999))
        s = 0.0
        if i == 1: s = 300.0
        if i == 2: s = -300.0
        if i == 3: s = 150.0
        if i == 4: s = -150.0
        a = tpos(tgt(b[0,v]))
        w = vsub(a, b[112,v]); w[4] = 0.0; vnorm(w)
        a[0] = a[0,f] + w[8,f] * s + randr(-50.0, 50.0)
        a[4] = a[4,f] - 80.0 + randr(-50.0, 50.0)
        a[8] = a[8,f] - w[0,f] * s + randr(-50.0, 50.0)
        a = vsub(a, b[112,v]); vnorm(a)
        a = vmul(vsub(a, b[96,v]), 0.003)
        b[164] = a[0,f]; b[168] = a[4,f]; b[172] = a[8,f]
    w = vadd(b[144,v], vmul(vec(b[164,f], b[168,f], b[172,f], 0.0), ft())); w[12] = 0.0
    k = vlen(w)
    if k > 0.03: w = vmul(w, 0.03 / k)
    b[144,v] = w
    d = vadd(b[96,v], vmul(w, ft()))
    if d[4,f] > 0.5: d[4] = 0.5
    if d[4,f] < -0.5: d[4] = -0.5
    vnorm(d); d[12] = 1.0
    b[96,v] = d

def BEAMHIT(b):                  # burst on the floor and the hit, placed on the beam next to the target
    p = pos(b[0,v]); reach = 1900.0   # the length of the beam
    if b[100,f] > 0.05:
        t = (p[4,f] - b[116,f]) / b[100,f]
        if t < reach: reach = t
    if reach < 1900.0:
        p = vadd(b[112,v], vmul(b[96,v], reach)); p[12] = 1.0
        if ACT(b[132]): fx_setpos(b[132], p)
        else:
            b[132] = KILL(b[132])
            b[132] = fx_pos(b[0,v], 34, p, 1, 0)
    else: b[132] = STOP(b[132])
    p = tpos(tgt(b[0,v])); p[4] = p[4,f] - 80.0
    p = vsub(p, b[112,v])
    t = p[0,f] * b[96,f] + p[4,f] * b[100,f] + p[8,f] * b[104,f]
    if t > reach: t = reach
    if t < 0.0: t = 0.0
    p = vadd(b[112,v], vmul(b[96,v], t)); p[12] = 1.0
    b[88] = b[88,f] - ft()
    if b[88,f] <= 0.0:
        if b[68] != 0: attack_free(b[68])
        b[68] = attack_new(b[0,v], b[72], -1, 0)
        attack_radius(b[68], b[76,f], 0.0)
        b[88] = 30.0
    attack_pos(b[68], p)

def BEAM_T(b):
    INITB(b)
    yield_()
    late = 1200.0                # it lasts as long as the light of the attack (EFCHB), which ENDCHARGE puts out; before test 24 it followed the motion number
    grow = 0.05
    while late > 0.0 and EFCHB != 0:
        late -= ft()
        b[112,v] = bone(b[0,v], 83, vec(0.0, 0.0, 0.0, 1.0))
        BEAMDIR(b)
        b[160] = b[160,f] - ft()
        if b[160,f] <= 0.0:      # renew the beam before the game tires of it
            b[160] = 150.0; b[64] = STOP(b[64])
        if not ACT(b[64]):
            b[64] = KILL(b[64])
            b[64] = fx_pos(b[0,v], 33, b[112,v], 1, 0)
        if b[64] != 0:
            grow += 0.125 * ft()     # it shoots out of the chest
            if grow > 1.0: grow = 1.0
            fx_setpos(b[64], b[112,v]); fx_setdir(b[64], b[96,v]); fx_setscale(b[64], vec(1.0, 1.0, grow, 1.0))
        BEAMHIT(b)
        yield_()
    b[132] = STOP(b[132]); b[64] = STOP(b[64])
    FREEB(b)

def LASER(o):                    # KH1 sub 9
    flag(o, 3)                   # no damage until it is over, as in KH1
    DARKEN(o)
    motion_change(o[4], 237, 8.0)
    if FX:
        fx_bind(o, 30, 1, 0); EFCHA = fx_bind(o, 31, 1, 0)
    APPROACH(o, 237)
    if FX:
        SWORDS(o, 0); EFCHB = fx_bind(o, 32, 1, 0)
        BEAM(o, 0.0, 0); BEAM(o, 0.5236, 1); BEAM(o, -0.5236, 2); BEAM(o, 1.0472, 3); BEAM(o, -1.0472, 4)
    n = 10
    while n > 0:
        motion_start(o[4], 238, 0.0)
        if not FX: BLADE(o, -1, 2102, 240.0, 14.0, 24.0)
        APPROACH(o, 238)
        n -= 1
    SWORDS(o, 1)
    ENDCHARGE(o)
    HOLD(o, 239, 0.0, 1)
    unflag(o, 3)
    RESTM = 0; RESTT = 45

def THROWN(o, hand, delay:f, spd:f, far:f, side:f):   # one orb from one hand
    b = NEWB(o, THROWN_T, 2102, 70.0)
    b[80] = hand; b[84] = delay; b[128] = spd; b[96] = far; b[100] = side

def THROWN_T(b):                 # it flies to a point ahead, a bit to the side, and bursts
    INITB(b)
    yield_()
    while b[84,f] > 0.0:
        b[84] = b[84,f] - ft(); yield_()
        if motion_id(b[4]) != b[92]:
            FREEB(b); return
    AIMTHROW(b)
    b[132] = 26; b[136] = 27; b[140] = -1
    FLY(b)

def AIMTHROW(b):
    far = b[96,f]
    ang = b[100,f] * (0.35 - (far - 300.0) * 0.0002917)
    p = bone(b[0,v], b[80], vec(0.0, 0.0, 0.0, 1.0)); b[112,v] = p
    q = vmul(roty(TODIR(b), ang), far + randr(0.0, 200.0))
    p = pos(b[0,v]); q = vadd(p, q); q[4] = p[4,f] - 120.0
    q = vsub(q, b[112,v]); b[88] = vlen(q) / b[128,f]
    vnorm(q); q[12] = 1.0; b[96,v] = q

def THROW(o):                    # KH1 sub 11: both blades fly ahead and burst
    dist = FLATDIST(o); out_ = 300.0; spd = 20.0
    if dist >= 500.0 and dist < 900.0:
        out_ = 600.0; spd = 15.0
    if dist >= 900.0 and dist < 1200.0:
        out_ = 900.0; spd = 10.0
    d = TODIR(o); set_dir(o, d)
    motion_change(o[4], 229, 4.0)
    if FX:
        fx_bind(o, 24, 1, 0); fx_bind(o, 25, 1, 0)
        THROWN(o, 97, 14.0, spd, out_, 1.0); THROWN(o, 168, 28.0, spd, out_, -1.0)
    else: BLADES(o, 2100, 80.0, 10.0, 18.0)
    FINISH(o, 229, 0)
    RESTM = 0; RESTT = 25

def STANCE(o):                   # KH1 sub 12: hit it in the stance and it answers with the lunge
    motion_change(o[4], 210, 4.0)
    MSE(o, 49, 6.0); MSE(o, 46, 18.0)
    if FX:
        BLADESOFF(o)
        TICKFACE(o, 20.0)
        EFSHI = fx_bind(o, 13, 1, 0)
    BLADE(o, -1, 2105, 95.0, 0.0, 40.0)
    FINISH(o, 210, 1)
    h = hp(sheet(o), 0)
    t = randr(45.0, 75.0)
    motion_change(o[4], 211, 4.0)
    BLADE(o, -1, 2105, 95.0, 0.0, 80.0)
    while t > 0.0:
        FACE(o); yield_(); t -= ft()
        if GRAV(o): return
        if hp(sheet(o), 0) < h:
            LUNGE(o)
            return
    motion_change(o[4], 212, 0.0)
    MSE(o, 46, 14.0)
    if FX:
        BLADESOFF(o)
        fx_bind(o, 12, 1, 0); fx_bind(o, 14, 1, 0)
    FINISH(o, 212, 0)
    RESTM = 0; RESTT = 20

def TETHER(o):                   # KH1 bd 04: the beam that holds the target while the grab motion lasts
    b = NEWB(o, TETHER_T, 0, 0.0)

def TETHER_T(b):
    INITB(b)
    yield_()
    b[64] = fx_pos(b[0,v], 39, b[112,v], 1, 0)
    q = tpos(tgt(b[0,v])); q[4] = q[4,f] - 90.0
    b[132] = fx_pos(b[0,v], 40, q, 1, 0)
    while motion_id(b[4]) == b[92] and ACT(b[64]):
        p = bone(b[0,v], 168, vec(0.0, 0.0, 0.0, 1.0))
        q = tpos(tgt(b[0,v])); q[4] = q[4,f] - 90.0
        fx_setpos(b[64], p)
        d = vsub(p, q); n = vlen(d); vnorm(d); d[12] = 1.0
        fx_setscale(b[64], vec(1.0, 1.0, n / 800.0, 1.0))
        fx_setdir(b[64], d)
        yield_()
    b[64] = STOP(b[64]); b[132] = STOP(b[132])
    q = tpos(tgt(b[0,v])); q[4] = q[4,f] - 90.0
    fx_pos(b[0,v], 46, q, 1, 0)
    FREEB(b)

def ORB(o, delay:f):             # light that travels from the target to the hand, one second each time
    b = NEWB(o, ORB_T, 0, 0.0)
    b[84] = delay

def ORB_T(b):
    INITB(b)
    yield_()
    while b[84,f] > 0.0 and motion_id(b[4]) == b[92]:
        b[84] = b[84,f] - ft(); yield_()
    while motion_id(b[4]) == b[92]:
        if not ACT(b[64]):
            b[88] = 0.0
            b[64] = KILL(b[64])
            b[64] = fx_pos(b[0,v], 41, tpos(tgt(b[0,v])), 1, 0)
        p = bone(b[0,v], 168, vec(0.0, 0.0, 0.0, 1.0))
        q = tpos(tgt(b[0,v])); q[4] = q[4,f] - 90.0
        k = sin(b[88,f] * 1.5708)
        q = vadd(vmul(q, 1.0 - k), vmul(p, k))
        q[4] = q[4,f] - sin(b[88,f] * 3.1416) * 60.0; q[12] = 1.0
        if b[64] != 0: fx_setpos(b[64], q)
        b[88] = b[88,f] + ft() * 0.016667
        if b[88,f] >= 1.0: b[88] = 0.0
        yield_()
    b[64] = STOP(b[64])
    FREEB(b)

def GRAB(o):                     # KH1 sub 16/17
    if FLATDIST(o) > 1200.0: GLIDE(o, 0, 35.0)
    GRABBED = 0
    motion_change(o[4], 230, 8.0)
    if FX:                       # with a visible beam it reaches as far as in KH1
        p = pos(o); p[4] = p[4,f] - 100.0
        d = TODIR(o)
        SHOT(o, 2104, 60.0, p, d, 60.0, 8.0, 20.0, -1, -1, -1)
        TICKFACE(o, 8.0)
        fx_bind(o, 37, 1, 0)
        EFHAN = KILL(EFHAN)
        EFHAN = fx_bind(o, 38, 1, 0)
    elif FLATDIST(o) < 300.0: BLADE(o, -1, 2104, 240.0, 8.0, 12.0)
    FINISH(o, 230, 1)
    if FX and not GRABBED: WAIT(14.0)
    if GRABBED:
        motion_change(o[4], 231, 0.0)
        WRONG = 0
        NEWB(o, HELD_T, 0, 0.0)
        me = vec(0.0, 0.0, 0.0, 0.0); me[4] = player()
        capture(o, me, 252, 0.0)
        idle(me)
        reset_pos(me, pos(me))
        motion_push(me[4], 0, 0.0)
        if not SEALED:
            SEALED = 1
            NEWB(o, SEAL_T, 0, 0.0)
        if FX:
            TETHER(o)
            ORB(o, 0.0); ORB(o, 30.0); ORB(o, 60.0)
        BLADES(o, 2100, 90.0, 150.0, 20.0)
        BLADES(o, 2101, 110.0, 172.0, 24.0)
        t = 240.0
        yield_()
        while t > 0.0 and GRABBED and not motion_end(o[4]):
            FACE(o); yield_(); t -= ft()
        if FX: EFHAN = STOP(EFHAN)
        RESTM = 0; RESTT = 30
        if not GRABBED:
            RESTM = 232; RESTT = 45
    else:
        if FX: EFHAN = STOP(EFHAN)
        if PHASE == 1: COUNT += 2
        RESTM = 232; RESTT = 30

def HELD_T(b):                   # KH1: Sora floats, held by the beam (his own KH1 motion, played from our set as Lingering Will does)
    INITB(b)
    yield_()
    me = vec(0.0, 0.0, 0.0, 0.0); me[4] = player()
    h = hp(sheet(b[0,v]), 0)
    t = 0.0
    p = pos(me)
    b[64] = fx_pos(b[0,v], 42, p, 1, 0)
    b[132] = fx_pos(b[0,v], 43, p, 1, 0)
    while motion_id(b[4]) == 231 and t < 144.0 and GRABBED:
        q = vadd(pos(b[0,v]), vmul(TODIR(b), 190.0))
        p = pos(me)
        p = vadd(p, vmul(vsub(q, p), 0.15)); p[12] = 1.0
        setpos(me, p)
        p[4] = p[4,f] - 100.0 * sin(t * 0.0218)    # the bubble goes up with him
        if ACT(b[64]): fx_setpos(b[64], p)
        if ACT(b[132]): fx_setpos(b[132], p)
        if hp(sheet(b[0,v]), 0) < h: GRABBED = 0
        yield_()
        t += ft()
    if t < 144.0:                # let go before the motion ends by itself
        motion_start(me[4], 0, 4.0)
        idle(me)
    b[64] = STOP(b[64]); b[132] = STOP(b[132])
    FREEB(b)

def SEAL_T(b):                   # the command roulette and the loss of health; they go on after the hold until Escape is chosen, as Lingering Will's
    INITB(b)
    yield_()
    me = vec(0.0, 0.0, 0.0, 0.0); me[4] = player()
    t = 0.0; mix = 40.0; long = 24.0; n = -1; loss = 8.0
    while t < 1200.0 and SEALED and 0 < hp(sheet(b[0,v]), 0):
        mix -= ft()
        if mix <= 0.0:           # the menu slows down
            if long < 90.0: long += 6.0
            mix = long
            n = n + 1 + ftoi(randf(2.99))
            if n > 3: n -= 4
        SEAL(b, n)
        loss -= ft()
        if loss <= 0.0:
            loss = 20.0
            if GRABBED: loss = 8.0
            if 1 < hp(sheet(me), 0): addhp(me, -1, 0, 0)
        if WRONG:                # "Fall" was chosen: a strike that cannot miss
            WRONG = 0
            k = attack_new(b[0,v], 2106, -1, 0)
            attack_pos(k, pos(me))
            strike(k, me, 0, 0)
            attack_free(k)
        yield_()
        t += ft()
    SEALED = 0
    FREEB(b)

def SEAL(o, n):                  # Lingering Will (B_EX420): 103 "-" while it starts, then three 722 "Fall" and one 723 "Escape"
    if n < 0: cmdtop(103, 103, 103, 103, o)
    elif n == 0: cmdtop(723, 722, 722, 722, o)
    elif n == 1: cmdtop(722, 723, 722, 722, o)
    elif n == 2: cmdtop(722, 722, 723, 722, o)
    else: cmdtop(722, 722, 722, 723, o)

# ---- decisions: one call picks one move; STEPN remembers the place in KH1's sequence
def DECIDE(o):
    r = randf(1.0); d = FLATDIST(o); s = STEPN; h = hprate(sheet(o), 0); HITN = 0
    if s == 0:
        if PHASE == 0 and h < 0.7:
            PHASE = 1; COUNT = 0; STEPN = 50
            if d > 600.0: act(o, 'warp')
            return
        if PHASE == 1 and h < 0.3:
            PHASE = 2; COUNT = 0; STEPN = 60
            act(o, 'atk_laser'); return
        if PHASE == 0: s = 1
        elif PHASE == 1:
            if COUNT > 4:
                COUNT = 0; STEPN = 50
                if d > 1200.0: act(o, 'warp')
                return
            COUNT += 1; s = 20
        else:
            if COUNT == 0:
                COUNT = 1; STEPN = 50; return
            if COUNT > 2:
                COUNT = 0; STEPN = 40
                if r < 0.7: act(o, 'atk_grab')
                return
            COUNT += 1; s = 20
    # phase 0
    if s == 1:
        STEPN = 5
        if d < 350.0:
            if r < 0.6: act(o, 'stance')
            elif r < 0.75: act(o, 'atk_lunge')
            else: act(o, 'atk_blades')
        elif d < 600.0:
            if r < 0.45: act(o, 'atk_lunge')
            else: act(o, 'atk_blades')
        else:
            STEPN = 3
            if r < 0.3:
                STEPN = 2; act(o, 'warp')
        return
    if s == 2:
        STEPN = 3; act(o, 'atk_lunge'); return
    if s == 3:
        STEPN = 4
        if r < 0.6: act(o, 'atk_blades')
        elif r < 0.8: act(o, 'atk_lunge')
        else: act(o, 'kh1_idle')
        return
    if s == 4:
        STEPN = 5
        if r < 0.8: act(o, 'warp')
        return
    if s == 5:
        STEPN = 0; act(o, 'kh1_walk'); return
    # phases 1 and 2
    if s == 20:
        if d < 600.0:
            STEPN = 21; act(o, 'warp_thru')
        else:
            STEPN = 23; act(o, 'warp')
        return
    if s == 21:
        STEPN = 22
        if r < 0.7: act(o, 'atk_ring')
        else: act(o, 'atk_blades')
        return
    if s == 22:
        STEPN = 24
        if r < 0.6: act(o, 'warp')
        else: act(o, 'kh1_idle')
        return
    if s == 23:
        STEPN = 24
        if PHASE == 1:
            if r < 0.4: act(o, 'atk_blades')
            elif r < 0.7: act(o, 'stance')
            else: act(o, 'atk_lunge')
        else:
            if r < 0.2: act(o, 'atk_blades')
            elif r < 0.5: act(o, 'atk_dance')
            elif r < 0.8: act(o, 'atk_ring')
            else: act(o, 'atk_lunge')
        return
    if s == 24:
        STEPN = 25
        if PHASE == 2 and r < 0.4: act(o, 'atk_grab')
        return
    if s == 25:
        STEPN = 0
        if PHASE == 1:
            if r < 0.35: act(o, 'atk_dance')
            elif r < 0.65: act(o, 'atk_ring')
            else: act(o, 'atk_blades')
        else:
            if r < 0.4: act(o, 'atk_dance')
            elif r < 0.9: act(o, 'atk_ring')
            else: act(o, 'atk_blades')
        return
    if s == 40:
        STEPN = 0; act(o, 'atk_laser'); return
    if s == 50:
        STEPN = 51; act(o, 'atk_grab'); return
    if s == 51:
        STEPN = 0; act(o, 'atk_dance'); return
    if s == 60:
        STEPN = 51; act(o, 'atk_ring'); return
    # answers after a combo (KH1 states 4, 6, 7)
    if s == 70:
        STEPN = 73
        if d < 350.0:
            if r < 0.7: act(o, 'stance')
            else: act(o, 'atk_lunge')
        elif d < 600.0:
            if r < 0.8: act(o, 'atk_lunge')
            else: act(o, 'stance')
        else: act(o, 'atk_blades')
        return
    if s == 71:
        STEPN = 0
        if PHASE == 0 or r >= 0.6: act(o, 'atk_blades')
        else: act(o, 'atk_ring')
        return
    if s == 73:
        STEPN = 0
        if PHASE == 1 and r < 0.7: act(o, 'atk_ring')
        return
    STEPN = 0

def SHOWUP(o):                   # a glide cut short must not leave the boss hidden
    if HIDDEN:
        HIDDEN = 0
        fadein(o[4], 8.0)
    unflag(o, 3)
    SWORDS(o, 1)
    ENDCHARGE(o)
    BLADESOFF(o)

def BATTLE(o):
    SHOWUP(o)
    RETARGET(o, 2)
    karma(o, 60.0)
    if REST(o): return
    DECIDE(o)

def REVENGE(o):
    SHOWUP(o)
    r = randf(1.0)
    if r < 0.4:
        STEPN = 71; act(o, 'warp_thru'); return
    if r < 0.7:
        STEPN = 70; act(o, 'mode_battle'); return
    STEPN = 73
    if r < 0.82: act(o, 'stance')
    elif r < 0.94: act(o, 'atk_blades')
    else: act(o, 'atk_lunge')

def DEATH(o):                    # KH1 death motion and burst
    flag(o, 3); flag(o, 6)
    motion_change(o[4], 73, 4.0)
    if FX:
        ENDCHARGE(o); SWORDS(o, 0); BLADESOFF(o)
        EFORB = STOP(EFORB)
        fx_bind(o, 49, 1, 0)
    FINISH(o, 73, 0)
    fadeout(o[4], 60.0)
    WAIT(60.0)
