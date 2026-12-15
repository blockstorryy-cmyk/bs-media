# "3:07" season 2 – one script builds any part:  python film_307s2.py h307e   (or blender -b -P film_307s2.py -- h307e)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
KEY = (sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else sys.argv[-1])
import s307; s307.HS.MOVABLE_DOOR = True
from s307 import *
DAY = KEY == 'h307f'                       # part 6 is the morning after (lines 0-1 are keyed back to night)
F, S = stage(KEY, day=DAY)
stage_s2(F, S)
if not [b_ for b_ in getattr(S, 'boots', []) if b_]:          # library has no shoes -> Dad's brown leather shoes, built here
    lea = A.pbr(A.tex_id('leather')[0], .3, (.45, .3, .2)) if A.tex_id('leather') else mat('hr_leather', 'cloth', hexc('#3a2418'), .35); sole = mat('hr_sole', None, hexc('#141210'), .7)
    for k, x in enumerate((-.34, -.14)):
        sb = MB('dadshoe%d' % k, 117)
        sb.box((.105, .29, .025), (0, 0, .0125), sole, bev=.01, guard=False); sb.box((.095, .27, .07), (0, -.005, .06), lea, bev=.035, guard=False)
        sb.box((.088, .12, .05), (0, .07, .11), lea, bev=.025, guard=False); sb.box((.06, .1, .012), (0, -.07, .1), lea, rot=(.25, 0, 0), bev=.005, guard=False)
        o_ = sb.obj(S.c); o_.location = (S.OR + WX + x, WY - .12, .0); o_.rotation_euler = (0, 0, .15 * (k - .5))
L = S.L; S_, E_ = S.S_, S.E_; eli, mom = S.eli, S.mom; OR, OH = S.OR, S.OH; EZ = S.EZ; NZ = S.NZ
END = F.END
RM, HL = S.RM, S.HL


def R(i): return F.B(i, 'hroom', 'hroom')
def H(i): return F.B(i, 'hhall', 'hhall')
PHONE_POSE = dict(Rf=.85, Ro=-.12, Re=1.5, Rt=-.3, hp=.28)          # phone held in front of the chest, eyes on the screen
def sit(B, ex='scared', look=None, u=0, who=None, x=EX, y=EY, **k):
    extra = k.pop('pose', None); a = who or eli
    B.p(a, x, y, (1.0, .7, 1.0), 'sit', ex, z=EZ, u=u, **k)                # always really seated on the bed; arm poses layer on top
    if extra == 'phone': a.poses.append((B.u(u), B.u(1) + .02, 'chan', dict(PHONE_POSE)))
    if look is not None: B.look(a, look, u, 1)
    return B
WARD_LOOK = (WX - .1, WY - .3, 1.4); DOOR_LOOK = (1.2, -2.0, 1.2); CLK_LOOK = (NX, NY, .7); PH = (NX + .09, NY - .1)
EW = (WX + .04, WY - .74)                  # Eli in front of the wardrobe's fixed right door (open leaf swings out on the left, clear of him)
FD_LOOK = (0, 2.2, 1.3)


# ------------------------------------------------------------------ extra props
def emis(m, keys):
    if m is None: return
    F.kf(m.node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', keys, const=True)
def M_(n): return MATS.get(n) if 'MATS' in globals() and n in MATS else bpy.data.materials.get(n)


def phone2(name, lines):
    b = MB(name, 110); b.box((.075, .155, .009), (0, 0, 0), mat('hr_phb', None, hexc('#151517'), .25, metal=.3), bev=.008, guard=False)
    b.box((.014, .03, .004), (-.022, .055, -.006), mat('hr_phc', None, hexc('#0a0a0a'), .1), bev=.003, guard=False)
    on = bool(lines)
    b.box((.068, .145, .001), (0, 0, .0047), mat('hr_phs_on' if on else 'hr_phs_off', None, (.05, .07, .1) if on else (.01, .01, .012), .1,
                                                emit=(.25, .35, .55) if on else None, es=.6 if on else 0), bev=0, guard=False)
    o = b.obj(S.c)
    if on:
        t = mat('hr_pht', None, (1, 1, 1), .4, emit=(1, 1, 1), es=2.6); red = mat('hr_phr', None, (1, .2, .2), .4, emit=(1, .2, .2), es=2.6)
        for s_, y, sz, m in zip(lines, (.05, .03, .012), (.0105, .0145, .0095), (t, red, t)): text(s_, (0, y, .0055), (0, 0, 0), sz, m, S.c, .0004, parent=o)
        for k in range(18):
            h = .004 + .014 * abs(math.sin(k * 1.7) * math.cos(k * .6)); bb = MB('%sw%d' % (name, k), 111); bb.box((.0022, h, .0008), (-.026 + k * .0031, -.02, .0052), t, bev=0, guard=False); bo = bb.obj(S.c); bo.parent = o
    p = F.prop(o); p.at(0, (0, 0, -300)); return p


def wet():
    m = bpy.data.materials.get('hr_wet') or bpy.data.materials.new('hr_wet'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (.008, .006, .005, 1); bs.inputs['Roughness'].default_value = .12; bs.inputs['Alpha'].default_value = .72
    bs.inputs['Specular IOR Level'].default_value = .25
    try: bs.inputs['Coat Weight'].default_value = .3; bs.inputs['Coat Roughness'].default_value = .05
    except Exception: pass
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m


def puddle(name, x, y, r=.28):
    m = wet(); b = MB(name, 112)
    for k, (dx, dy, rr) in enumerate(((0, 0, r), (r * .6, -r * .3, r * .6), (-r * .5, -r * .4, r * .5))): b.cyl(rr, .002, (dx, dy, 0), m, seg=20)
    p = F.prop(b.obj(S.c)); p.at(0, (0, 0, -300)); return p


def pancakes():
    b = MB('pancakes', 113); b.cyl(.13, .012, (0, 0, .006), mat('hr_plate', None, hexc('#f2f0ea'), .25), seg=28)
    pc = mat('hr_pcake', None, hexc('#c98a43'), .6)
    for k in range(4): b.cyl(.085 - k * .002, .014, (k * .004, 0, .02 + k * .015), pc, seg=24)
    b.cyl(.06, .004, (.01, 0, .08), mat('hr_syrup', None, hexc('#5a2a08'), .05), seg=18)
    b.box((.012, .18, .004), (.1, .05, .016), mat('hr_fork', 'metal', hexc('#c0c0c8'), .2, metal=.9), rot=(0, 0, .3), bev=.002, guard=False)
    p = F.prop(b.obj(S.c)); p.at(0, (0, 0, -300)); return p


def taperoll():
    b = MB('taperoll', 114); b.cyl(.05, .045, (0, 0, 0), mat('hr_tape', None, hexc('#d8cfa8'), .45), seg=20); b.cyl(.032, .047, (0, 0, 0), mat('hr_core', None, hexc('#8a7050'), .8), seg=16)
    p = F.prop(b.obj(S.c)); p.at(0, (0, 0, -300)); return p


def bag():
    b = MB('pbag', 115); b.box((.1, .19, .03), (0, 0, 0), mat('hr_bag', None, (.9, .92, .95), .08, alpha=.25), bev=.01, guard=False)
    o = b.obj(S.c); o.visible_shadow = False; p = F.prop(o); p.at(0, (0, 0, -300)); return p


def cable():
    b = MB('cable', 116); b.box((.004, .26, .004), (0, 0, 0), mat('hr_cab', None, hexc('#2a2a2c'), .5), bev=.0015, guard=False)
    p = F.prop(b.obj(S.c)); p.at(0, (0, 0, -300)); return p


def lights_out(t, room=True, hall=True):
    if room:
        for ob, e in ((RM.moon, 1100), (RM.fill, 3), (RM.under, 0), (RM.fairy, 0), (RM.night, 0), (S.red, 0)): F.kf(ob.data, 'energy', [(t, e)], const=True)
    if hall:
        for ob, e in ((HL.moon, 110), (HL.fill, 5), (HL.lamp, 0), (HL.night, 0), (S.redh, 0)): F.kf(ob.data, 'energy', [(t, e)], const=True)
    emis(M_('clkred'), [(0, 3.5), (t, 0)])
    m = M_('clkred')
    if m: F.kf(m.node_tree, 'nodes["Principled BSDF"].inputs["Base Color"].default_value', [(0, 1.0), (t, .015)], idx=0, const=True)


def clock_flicker(t0, t1, a='3:06', b='3:07', step=.55):
    seq = []; t = t0; k = 0
    while t < t1: seq.append((t, a if k % 2 == 0 else b)); t += step * (1 + .4 * math.sin(k * 2.1)); k += 1
    return seq


def leaf_bulge(t0, t1, amp=.05):
    S.LEAF_A += [(t0, 0)] + [(t0 + .25 * (k + 1), -amp * (1 if k % 2 else .3)) for k in range(int((t1 - t0) / .25))] + [(t1, 0)]


def world_strength(keys):
    w = bpy.context.scene.world
    try:
        bg = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND'][0]
        F.kf(w.node_tree, 'nodes["%s"].inputs["Strength"].default_value' % bg.name, keys, const=True)
    except Exception as e: print('world', e)


def foot_hall():
    wet()
    pts = []; y = 1.82; k = 0
    while y > -2.9: pts.append((OH + .08 + .02 * math.sin(k), y, -pi / 2)); y -= .52; k += 1
    o = footprint_path(S.c, 'fp_hall', pts); p = F.prop(o); p.at(0, (0, 0, 0)); return p


def foot_room():
    wet()
    a, b = (1.2, -1.85), (WX - .05, WY - .62); n = 8; yaw = math.atan2(b[1] - a[1], b[0] - a[0])
    pts = [(OR + a[0] + (b[0] - a[0]) * k / (n - 1), a[1] + (b[1] - a[1]) * k / (n - 1), yaw) for k in range(n)]
    o = footprint_path(S.c, 'fp_room', pts); p = F.prop(o); p.at(0, (0, 0, 0)); return p


def street():
    """what Mom sees through the open front door: wet lawn, sidewalk, road, and the dark houses across the street"""
    c = S.c; o = S.OH; tx = HS.T(); YB = 2.0
    def T_(words, size, fb, tint=None):
        for w in words:
            r = A.tex_id(*w)
            if r: return A.pbr(r[0], size, tint)
        return fb
    grass = T_([('grass',), ('lawn',)], 2.0, mat('st_grass', 'grass' if 'grass' in TILE else None, hexc('#4a6a34'), .9), (1.5, 1.7, 1.3))
    asph = T_([('asphalt',), ('road',)], 4.0, mat('st_asph', None, hexc('#34343a'), .3), (1.25, 1.25, 1.3))
    conc = T_([('concrete',), ('pavement',)], 2.0, mat('st_conc', None, hexc('#5a5a58'), .7))
    sid = T_([('siding',), ('wood', 'planks'), ('planks',)], 2.5, tx['wall2'], (.7, .72, .75))
    roof = T_([('roof',), ('shingle',), ('tiles',)], 2.0, mat('st_roof', None, hexc('#2a2422'), .8))
    dark = mat('st_win', None, hexc('#07090c'), .05)
    b = MB('street', 118)
    b.box((40, 10, .05), (o, YB + 8.0, -.03), grass, bev=0, guard=False)                       # front lawns
    b.box((40, 1.4, .06), (o, YB + 6.3, -.0), conc, bev=.01, guard=False)                     # sidewalk (our side)
    b.box((40, 7.0, .04), (o, YB + 10.5, -.0), asph, bev=0, guard=False)                      # road, wet
    b.box((40, 1.4, .06), (o, YB + 14.7, -.0), conc, bev=.01, guard=False)                    # sidewalk (far side)
    b.box((60, 14, .05), (o, YB + 22.0, -.03), grass, bev=0, guard=False)
    b.box((1.0, 4.5, .05), (o, YB + 4.0, .0), conc, bev=.01, guard=False)                     # front path
    for k, x in enumerate((-12.5, -4.2, 4.2, 12.5)):                                          # houses across the street, all dark
        y0 = YB + 20.0 + (k % 2) * 1.2; w_ = 7.0 + (k % 2) * 1.5
        b.box((w_, 6.0, 3.0), (o + x, y0, 1.5), sid, bev=.02, guard=False)
        b.box((w_ + .6, 3.6, .25), (o + x, y0 - 1.4, 3.6), roof, rot=(.6, 0, 0), bev=.02, guard=False); b.box((w_ + .6, 3.6, .25), (o + x, y0 + 1.4, 3.6), roof, rot=(-.6, 0, 0), bev=.02, guard=False)
        for wx in (-w_ / 3, 0, w_ / 3): b.box((.9, .06, 1.1), (o + x + wx, y0 - 3.02, 1.6), dark, bev=.01, guard=False); b.box((1.0, .08, .08), (o + x + wx, y0 - 3.03, 2.18), tx['woodp'], bev=.01, guard=False)
        b.box((1.0, .08, 2.1), (o + x + w_ / 2 - 1.0, y0 - 3.02, 1.05), tx['woodp'], bev=.01, guard=False)
        b.box((.25, .25, 1.0), (o + x - 2.0, YB + 15.8, .5), tx['woodp'], bev=.02, guard=False); b.box((.45, .3, .3), (o + x - 2.0, YB + 15.8, 1.1), tx['metal'], bev=.04, guard=False)   # mailboxes
        for fx in range(-int(w_), int(w_), 1): b.box((.08, .05, .9), (o + x + fx * .5, YB + 16.3, .45), tx['woodp'], bev=.01, guard=False)
    for x in (-8.0, 8.0): b.cyl(.07, 4.5, (o + x, YB + 7.2, 2.25), tx['metal'], seg=10); b.box((.6, .25, .12), (o + x + .25, YB + 7.2, 4.5), tx['metal'], bev=.03, guard=False); b.box((.4, .18, .03), (o + x + .3, YB + 7.2, 4.43), mat('st_lhead', None, hexc('#ffd59a'), .3, emit=(1, .78, .45), es=20), bev=0, guard=False)   # street lamps
    warm = mat('st_wwarm', None, hexc('#ffcf8a'), .3, emit=(1, .75, .42), es=9); plamp = mat('st_plamp', None, hexc('#ffd9a0'), .3, emit=(1, .8, .5), es=14)
    for k, x in enumerate((-12.5, -4.2, 4.2, 12.5)):
        y0 = YB + 20.0 + (k % 2) * 1.2; w_ = 7.0 + (k % 2) * 1.5
        for j, wx in enumerate((-w_ / 3, 0, w_ / 3)):
            if (k + j) % 3 != 0: b.box((.84, .07, 1.0), (o + x + wx, y0 - 3.035, 1.6), warm, bev=0, guard=False)
        b.box((.18, .12, .24), (o + x + w_ / 2 - 1.65, y0 - 3.08, 2.3), plamp, bev=.02, guard=False)          # porch lamp by each front door
        b.box((.5, .5, 1.4), (o + x - w_ / 4, y0 + .8, 3.9), tx['wall2'], bev=.02, guard=False)                 # chimney
        b.box((2.6, .06, 2.0), (o + x - w_ / 2 + 1.6, y0 - 3.02, 1.0), tx['woodp'], bev=.01, guard=False)       # garage door
    lf = mat('st_leaf', None, hexc('#26401e'), .85); lf2 = mat('st_leaf2', None, hexc('#33522a'), .85); bk = mat('st_bark', None, hexc('#3a2a1e'), .95)
    for k, (x, y, h) in enumerate(((-7, YB + 17.5, 6.0), (7.5, YB + 17.8, 6.5), (-15, YB + 18, 5.5), (15, YB + 18, 6.2), (-11, YB + 9.2, 5.0), (11.5, YB + 9.0, 5.4))):
        b.cyl(.18, h * .55, (o + x, y, h * .275), bk, seg=10)
        for q in range(7):
            a_ = q * 2.4; r_ = h * (.16 + .05 * (q % 3))
            b.ball(r_, (o + x + math.cos(a_) * h * .12, y + math.sin(a_) * h * .12, h * (.6 + .07 * (q % 4))), lf if q % 2 else lf2, seg=10, rings=7)
    for k, (x, y) in enumerate(((-2.2, YB + 3.2), (2.4, YB + 3.6), (-3.4, YB + 1.2), (3.6, YB + 1.0), (-1.6, YB + 5.4), (1.9, YB + 5.6))):
        for q in range(4): b.ball(.32 - .04 * q, (o + x + .25 * math.cos(q * 1.9), y + .2 * math.sin(q * 1.9), .28 + .05 * q), lf if (k + q) % 2 else lf2, seg=10, rings=7)
    import random as _r; _r.seed(7)
    for q in range(1500):                                                                      # grass tufts + a few flowers on the front lawn beds
        x = _r.uniform(-4.6, 4.6)
        if abs(x) < .62: continue
        y = _r.uniform(YB + 3.25, YB + 5.55); h = _r.uniform(.09, .22)
        b.cone(.045, h, (o + x, y, h / 2), lf if q % 3 else lf2, seg=5)
    for q in range(30):
        x = _r.uniform(-4.4, 4.4)
        if abs(x) < .7: continue
        b.ball(.03, (o + x, _r.uniform(YB + 3.4, YB + 5.4), .12), mat('st_flw%d' % (q % 3), None, ((.85, .8, .3), (.8, .3, .35), (.85, .85, .9))[q % 3], .6), seg=6, rings=4)
    b.obj(c)
    for k, x in enumerate((-12.5, -4.2, 4.2, 12.5)):
        y0 = YB + 20.0 + (k % 2) * 1.2; w_ = 7.0 + (k % 2) * 1.5; pl = city.point(c, (o + x + w_ / 2 - 1.65, y0 - 3.4, 2.2), 0, (1, .75, .45), .2, True); F.kf(pl.data, 'energy', [(0, 260)], const=True)
    for x in (-8.0, 8.0): sl = city.point(c, (o + x + .25, YB + 7.2, 4.3), 0, (1, .72, .4), .3, True); F.kf(sl.data, 'energy', [(0, 1600)], const=True)
    m = city.point(c, (o, YB + 12, 9), 0, (.55, .65, 1.0), 2.0, True); F.kf(m.data, 'energy', [(0, 1500)], const=True)   # cold moon wash on the wet street


def closet_light(t0):
    """cold air rolling out of the open closet: a faint blue glow low inside it"""
    l = city.point(S.c, (S.OR + WX - .3, WY - .05, .7), 0, (.55, .7, 1.0), .25, True); F.kf(l.data, 'energy', [(0, 0), (t0, 18)], const=True); return l


def ns_light(e=5):
    l = city.point(S.c, (S.OR + NX + .25, NY - .45, NZ + .55), 0, (1, .85, .65), .15, True); F.kf(l.data, 'energy', [(0, e)], const=True); return l


def floor_fill(where, xy, t0, t1, e=22):
    o = S.OR if where == 'room' else S.OH
    l = city.point(S.c, (o + xy[0], xy[1], 1.6), 0, (.6, .7, 1.0), .6, True); F.kf(l.data, 'energy', [(0, 0), (t0, e), (t1, 0)], const=True); return l


# ------------------------------------------------------------------ extra camera presets (relative x, absolute y/z)
ROOM_SAFE = (-.6, 1.5, -1.55, 1.22); HALL_SAFE = (-.95, 1.2, -2.8, .95)
def face_cam(at, face, side=1, d=1.05, z=1.3, box=ROOM_SAFE):
    """camera in front of an actor at `at` who faces point `face`, 35 deg to one side, kept inside the free floor of the room"""
    dx, dy = face[0] - at[0], face[1] - at[1]; n = math.hypot(dx, dy) or 1; dx, dy = dx / n, dy / n
    for sd in (side, -side):
        for ang, dd in ((.6, d), (1.0, d), (1.4, d), (.6, d * .8), (1.0, d * .8), (1.57, d * .8), (1.57, d * .65)):
            a = ang * sd; cx, cy = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
            x, y = at[0] + cx * dd, at[1] + cy * dd
            if box[0] <= x <= box[1] and box[2] <= y <= box[3]: return (x, y, z)
    return (min(max(at[0] + dx * d, box[0]), box[1]), min(max(at[1] + dy * d, box[2]), box[3]), z)


def cam_ang(at, face, ang, d, z):
    dx, dy = face[0] - at[0], face[1] - at[1]; n = math.hypot(dx, dy) or 1; dx, dy = dx / n, dy / n
    return (at[0] + (dx * math.cos(ang) - dy * math.sin(ang)) * d, at[1] + (dx * math.sin(ang) + dy * math.cos(ang)) * d, z)


HALL2 = ('mom_door_in', 'mom_side', 'hall_front', 'fd_open', 'porch_out', 'feet_hall', 'feet_cu', 'mom_fd', 'hall_back', 'hall_eli2')
def CAM2(B, S, name, **k):
    P = dict(
        closet_open=((WX - .3, WY - 1.05, 1.15), (WX - .26, WY - .1, .2), dict(lens=30, mv='push', amt=.12)),
        boots_cu=((WX - .3, WY - .78, .45), (WX - .24, WY - .1, .06), dict(lens=35, mv='push', amt=.1, fstop=2.8)),
        puddle=((WX - .35, WY - 1.0, .35), (WX - .22, WY - .4, 0), dict(lens=35, mv='push', amt=.1, fstop=2.8)),
        phone_cu=((PH[0] + .04, PH[1] - .17, NZ + .5), (PH[0], PH[1] - .01, NZ), dict(lens=45, mv='push', amt=.1, fstop=4)),
        ward_tape=((WX + .15, WY - 2.3, 1.45), (WX - .25, WY - .3, 1.1), dict(lens=28, mv='push', amt=.1)),
        feet_room=((1.15, -1.75, .95), (.45, .5, 0), dict(lens=28, mv='push', amt=.15)),
        plate=((-.35, -.15, 1.05), (-1.15, .5, .62), dict(lens=45, mv='push', amt=.1, fstop=2.8)),
        bed_two=((.75, .32, 1.25), (EX, .32, .95), dict(lens=26, mv='push', amt=.1)),
        fd_open=((-.3, -.4, 1.5), (0, 2.3, 1.1), dict(lens=28, mv='push', amt=.15)),
        porch_out=((-.05, .75, 1.5), (0, 4.5, 1.0), dict(lens=30, mv='push', amt=.12)),
        feet_hall=((.7, -.4, .8), (.05, 1.5, 0), dict(lens=30, mv='push', amt=.12)),
        feet_cu=((.38, .15, .38), (.08, .85, 0), dict(lens=45, mv='push', amt=.1, fstop=2.8)),
        mom_fd=((1.0, .2, 1.6), S.mom, dict(lens=34, mv='drift')),
        hall_back=((.3, -2.9, 1.5), (0, 1.5, 1.1), dict(lens=32, mv='creep', slide=.15)),
        hall_eli2=(face_cam(S.HEPOS, S.HEFACE, 1, 1.15, 1.35, HALL_SAFE), S.eli, dict(lens=38, mv='drift')),
        e34=(face_cam(S.EPOS, S.EFACE, -1, 1.3, 1.32), S.eli, dict(lens=28, mv='push', amt=.08)),
        ecu=(face_cam(S.EPOS, S.EFACE2, -1, 1.35, 1.3), S.eli, dict(lens=42, mv='push', amt=.08)),
        eback=((S.EPOS[0] - .35, S.EPOS[1] - .9, 1.45), (S.EPOS[0] - .1, S.EPOS[1] + .8, 1.0), dict(lens=28, mv='push', amt=.1)),
        mom_v=(face_cam(S.MPOS, S.MFACE, 1, 1.5, 1.5), S.mom, dict(lens=40, mv='push', amt=.1)),
        ots_e2m=((.68, .62, 1.32), (.55, -.6, 1.42), dict(lens=24, mv='push', amt=.08)),
        ots_m2e=((-.24, -1.33, 1.3), (.16, -.14, 1.12), dict(lens=24, mv='push', amt=.08)),
        mom_hi=((-.13, .73, 1.62), (.55, -.6, 1.5), dict(lens=40, mv='push', amt=.08)),
        mcu=(cam_ang(S.MPOS, S.MFACE, -1.2, 1.6, 1.4), S.mom, dict(lens=34, mv='push', amt=.08)),
        ecu2=(cam_ang(S.EPOS, S.EFACE, 1.2, 1.5, 1.2), S.eli, dict(lens=34, mv='push', amt=.08)),
        tape_side=((-.6, .35, 1.6), (.55, 1.3, 1.25), dict(lens=30, mv='push', amt=.08)),
        note_top=((.6, 1.12, 1.45), (WX - .3, WY - .33, 1.3), dict(lens=40, mv='push', amt=.1)),
        hug3=((.3, .9, 1.35), (.3, -.25, 1.05), dict(lens=30, mv='push', amt=.08)),
        mom_door_in=((.85, 1.72, 1.55), (.3, 1.22, 1.5), dict(lens=26, mv='push', amt=.08)),
        hug2=((.25, -1.5, 1.2), (.25, -.25, 1.0), dict(lens=28, mv='push', amt=.08)),
        clk_cu=((NX + .28, NY - .42, NZ + .25), (NX, NY, NZ + .06), dict(lens=40, mv='push', amt=.12, fstop=2.8)),
        two_p=((1.33, .49, 1.4), (.35, -.37, 1.15), dict(lens=28, mv='push', amt=.08)),
        mom_side=((1.05, 1.32, 1.5), (.15, 1.45, 1.4), dict(lens=30, mv='push', amt=.1)),
        hall_front=((.6, 1.0, 1.5), (0, -1.5, 1.15), dict(lens=28, mv='push', amt=.08)),
        hugcam=((1.4, -1.2, 1.45), (.25, -.25, 1.1), dict(lens=24, mv='push', amt=.08)),
        clock2=((NX - .55, NY - .55, NZ + .5), (NX, NY, NZ + .06), dict(lens=45, mv='push', amt=.15, fstop=2.8)),
        ear_cam=((WX - 1.15, WY - .62, 1.3), S.eli, dict(lens=24, mv='push', amt=.1)),
        two_door=((-.15, -1.3, 1.45), (.97, -1.35, 1.2), dict(lens=26, mv='push', amt=.1)),
        feet_end=((1.15, -1.6, .6), (WX - .05, WY - .6, .15), dict(lens=30, mv='push', amt=.15)),
    )
    if name not in P: return _cap(CAM(B, S, name, **k))
    pos, tg, kw = P[name]; kw = dict(kw); kw.update(k); kw.setdefault('w', 1.0); kw.setdefault('collide', False)
    home = 'hall' if name in HALL2 else 'room'; dx = O['hroom' if home == 'room' else 'hhall'] - B.o
    pos = (pos[0] + dx, pos[1], pos[2])
    if isinstance(tg, tuple) and not isinstance(tg[0], Rig): tg = (tg[0] + dx, tg[1], tg[2])
    return _cap(B.cp(pos, tg, nofix=1, **kw))
def _cap(d):
    """shots on an actor get split by the engine and the 2nd half punches in 1.45x: keep faces from filling the frame"""
    if isinstance(d.get('tg'), Rig): d['lens'] = min(d.get('lens', 28), 29)
    return d
C = CAM2
S.EPOS = (EX, EY); S.HEPOS = (.75, -1.25); S.HEFACE = (.3, 1.22); S.MPOS = (1.15, -1.55); S.EFACE = S.EFACE2 = (EX + 1, EY - .3); S.MFACE = (EX, EY)


def note_on_door(t0=0, t1=999):
    S.note.on(t0, t1); S.note.fn(t0, S.note_fn)


# ============================================================================ PART 5 – THE CLOSET
def part_e():
    mode(F, S, 0, 'room', 'night'); mode(F, S, 0, 'hall', 'night'); lights_out(S_(11) + .35)
    clock_show(F, S, [(0, '3:08')])
    S.LEAF_A = [(0, 0), (S_(1) + .5, 0), (S_(1) + 2.0, -1.35)]; S.KN = []; leaf_anim(F, S)
    S.note2.at(0, (OR + WX - .3, WY - .345, 1.3)); S.note2.on(0, S_(1) + .5)        # note on the leaf swings away with it
    note_on_door()
    pd = puddle('pud', 0, 0); pd.on(0, 999)
    pd.fn(0, lambda t, st: (Vector((OR + WX - .22, WY - .3, .006)), Euler((0, 0, 0)).to_quaternion(), .55 + .45 * min(1, max(0, (t - S_(5)) / 8))))
    fh = foot_hall(); fh.on(S_(24) + 1.6, 999); fr = foot_room(); fr.on(S_(24) + 1.6, 999)
    street(); closet_light(S_(1) + 1.0); floor_fill('hall', (.2, .4), S_(29), S_(33), 70); floor_fill('hall', (.1, 1.0), S_(29), S_(33), 45); floor_fill('room', (.8, -.6), S_(33), END, 70)
    S.FD_A = [(0, 0), (S_(24) + .3, 0), (S_(24) + 1.9, -1.25), (S_(28) + .2, -1.25), (S_(28) + 1.4, 0)]
    S.porchl.data.energy = 0; porch_flicker(F, S, 0, END, 45); emis(M_('hr_porchl'), [(0, 6)])
    MD = (1.15, -1.55); MB_ = (.95, -.85)                     # Mom: doorway, then behind Eli
    S.EPOS = EW; S.MPOS = MD; S.EFACE = (EW[0] - .1, EW[1] + 1); S.EFACE2 = MB_; S.MFACE = EW
    def mom_r(B, ex, at=MD, pose=None, look=None, u=0, **k):
        B.p(mom, at[0], at[1], look or (EW[0], EW[1], 1.1), pose, ex, u=u, **k); B.look(mom, look or (EW[0], EW[1], 1.1), u, 1); return B
    def eli_w(B, ex, look=WARD_LOOK, pose=None, **k):
        B.p(eli, EW[0], EW[1], look, pose, ex, **k); B.look(eli, look, 0, 1); return B
    B = R(0); eli_w(B, 'scared'); mom_r(B, 'fake'); B.cams(C(B, S, 'mom_v', w=.6, lens=55), C(B, S, 'room_wide2', w=1.0), C(B, S, 'eback', w=1.0, lens=24))
    B = R(1); eli_w(B, 'scared', pose='reachR', u1=.6); B.p(eli, EW[0], EW[1], WARD_LOOK, None, None, u=.6, on=False); B.on(eli); mom_r(B, 'fake')
    B.cams(C(B, S, 'room_wide', w=.8, slide=.15), C(B, S, 'eback', w=1.0))
    B = R(2); eli_w(B, 'shock'); B.sfx(.0, 'creak', 1.0).sfx(.1, 'cold', .8); B.cams(C(B, S, 'closet_open', amt=.18))
    B = R(3); eli_w(B, 'scared'); B.cams(C(B, S, 'eback', lens=24))
    B = R(4); eli_w(B, 'worried', (WX - .2, WY - .05, .2)); B.cams(C(B, S, 'closet_open', w=.8), C(B, S, 'boots_cu', w=1.0))
    B = R(5); eli_w(B, 'shock', (WX - .2, WY - .05, .2)); B.cams(C(B, S, 'boots_cu', lens=55, amt=.15))
    B = R(6); eli_w(B, 'scared', (WX - .2, WY - .05, .2)); B.sfx(.3, 'drip', .7); B.cams(C(B, S, 'boots_cu', lens=45))
    B = R(7); eli_w(B, 'scared', (WX - .2, WY - .3, 0)); B.sfx(.0, 'drip', .6); B.cams(C(B, S, 'puddle'))
    B = R(8); eli_w(B, 'sad', (WX - .2, WY - .05, .2)); B.cams(C(B, S, 'eback', lens=26))
    S.MPOS = MB_
    B = R(9); eli_w(B, 'scared', (MB_[0], MB_[1], 1.5)); mom_r(B, 'neutral'); B.g(mom, 0, .8, MB_[0], MB_[1])
    B.cams(C(B, S, 'ecu', w=.9), C(B, S, 'mom_v', w=1.0))
    B = R(10); eli_w(B, 'scared', (MB_[0], MB_[1], 1.5)); mom_r(B, 'menacing', MB_); B.cams(C(B, S, 'mom_v', lens=55, amt=.2))
    B = R(11); eli_w(B, 'shock', (MB_[0], MB_[1], 1.5)); mom_r(B, 'menacing', MB_); B.sfx(.3, 'lightsout', 1.0); B.cams(C(B, S, 'room_wide2'))
    B = R(12); eli_w(B, 'scared', (EX, EY, .6)); mom_r(B, 'menacing', MB_); B.cams(C(B, S, 'clk_cu', w=.9), C(B, S, 'ecu', w=1.0))
    B = R(13); eli_w(B, 'scared', (EW[0] + .2, EW[1] - .4, .9)); mom_r(B, 'menacing', MB_); B.cams(C(B, S, 'ecu', lens=50, amt=.15))
    B = R(14); eli_w(B, 'scared', DOOR_LOOK); mom_r(B, 'menacing', MB_, look=DOOR_LOOK)
    B.sfx(.55, 'knockfar', .8).sfx(.63, 'knockfar', .75).sfx(.71, 'knockfar', .8); B.cams(C(B, S, 'door_room', amt=.15))
    B = H(15); B.cams(C(B, S, 'fd_open', w=.9), C(B, S, 'door_note', w=1.0))
    B = R(16); eli_w(B, 'scared', (MB_[0], MB_[1], 1.5)); mom_r(B, 'menacing', MB_, look=(EW[0], EW[1], 1.1)); B.cams(C(B, S, 'mom_v', lens=50, amt=.15))
    B = R(17); eli_w(B, 'scared', (MB_[0], MB_[1], 1.4)); B.p(mom, MB_[0], MB_[1], DOOR_LOOK, None, 'menacing'); B.g(mom, .05, .95, 1.2, -2.3); B.sfx(.1, 'steps', .6)
    B.cams(C(B, S, 'room_wide', slide=.2))
    B = R(18); eli_w(B, 'worried', DOOR_LOOK); B.cams(C(B, S, 'ecu', lens=38, amt=.15))
    # hallway: Mom ahead toward the front door, Eli following
    MH0, MH1 = (-.15, -1.5), (.3, 1.22); EH0, EH1 = (.7, -2.0), (.75, -1.25)
    B = H(19); B.p(mom, MH0[0], MH0[1], FD_LOOK, None, 'menacing'); B.g(mom, 0, 1, -.05, -.6); B.p(eli, EH0[0], EH0[1], FD_LOOK, None, 'scared'); B.g(eli, .1, 1, EH0[0], -1.8)
    B.sfx(.0, 'steps', .5); B.cams(C(B, S, 'hall_front'))
    B = H(20); B.p(mom, -.05, -.6, FD_LOOK, None, 'menacing'); B.g(mom, 0, 1, .2, .5); B.p(eli, EH0[0], -1.8, FD_LOOK, None, 'scared'); B.g(eli, 0, 1, EH1[0], -1.6)
    B.sfx(.1, 'rain', .5); B.cams(C(B, S, 'hall_eli2'))
    B = H(21); B.p(mom, .2, .5, FD_LOOK, None, 'menacing'); B.g(mom, 0, .9, MH1[0], MH1[1]); B.p(eli, EH1[0], -1.6, FD_LOOK, None, 'worried'); B.g(eli, 0, .9, EH1[0], EH1[1])
    B.cams(C(B, S, 'mom_back', lens=40))
    def hall_pair(B, mex='menacing', eex='scared', mlook=FD_LOOK, elook=None, mpose=None):
        B.p(mom, MH1[0], MH1[1], mlook, mpose, mex); B.look(mom, mlook, 0, 1)
        B.p(eli, EH1[0], EH1[1], elook or (MH1[0], MH1[1], 1.5), None, eex); B.look(eli, elook or (MH1[0], MH1[1], 1.5), 0, 1); return B
    B = H(22); hall_pair(B, mlook=(0, 2.0, 1.5)); B.cams(C(B, S, 'door_note', lens=45, amt=.2))
    B = H(23); hall_pair(B, 'menacing', mpose='laugh'); B.p(mom, MH1[0], MH1[1], FD_LOOK, None, None, u=.55, on=False); B.cams(C(B, S, 'hall_back', lens=34, slide=.1))
    B = H(24); hall_pair(B, 'smug', 'shock', mpose='reachL'); B.sfx(.25, 'unlock', .8).sfx(.45, 'creak', .9).sfx(.6, 'rainin', 1.0); B.cams(C(B, S, 'hall_back', lens=48, amt=.15))
    MA = (.75, 1.0)
    def aside(B, mex='neutral'):
        B.p(mom, MA[0], MA[1], (0, 3.5, 1.2), None, mex); B.look(mom, (0, 3.5, 1.2), 0, 1)
        B.p(eli, EH1[0], EH1[1], FD_LOOK, None, 'scared'); B.look(eli, FD_LOOK, 0, 1); return B
    B = H(25); hall_pair(B, 'neutral', 'scared', elook=FD_LOOK, mpose=None); B.g(mom, .0, .5, MA[0], MA[1]); B.cams(C(B, S, 'fd_open', w=.8, lens=32), C(B, S, 'porch_out', w=.9))
    B = H(26); aside(B); B.cams(C(B, S, 'porch_out', lens=45, amt=.15))
    B = H(27); aside(B); B.cams(C(B, S, 'porch_out', lens=24, amt=.08))
    B = H(28); B.p(mom, MA[0], MA[1], FD_LOOK, None, 'neutral', u1=.15); B.on(mom); B.g(mom, 0, .15, MH1[0], MH1[1]); B.p(mom, MH1[0], MH1[1], FD_LOOK, 'reachL', 'neutral', u=.15, u1=.35, on=False); B.p(mom, MH1[0], MH1[1], (-.55, -2.8, 1.5), None, 'neutral', u=.35, on=False); B.g(mom, .45, 1, -.65, -2.9)
    B.p(eli, EH1[0], EH1[1], FD_LOOK, None, 'scared'); B.look(eli, (MH1[0], MH1[1], 1.5), 0, .4); B.look(eli, (-.6, -2.9, 1.5), .4, 1)
    B.sfx(.2, 'creak', .7).sfx(.35, 'doorshut', 1.0).sfx(.42, 'lock', .9).sfx(.5, 'steps', .5); B.cams(C(B, S, 'hall_wide', w=1.0))
    B = H(29); B.p(eli, EH1[0], EH1[1], (EH1[0] - .5, EH1[1] + .8, 0), None, 'worried'); B.look(eli, (EH1[0] - .5, EH1[1] + .8, 0), 0, 1); B.cams(C(B, S, 'hall_eli2', lens=45))
    B = H(30); B.p(eli, EH1[0], EH1[1], (.1, 1.0, 0), None, 'shock'); B.look(eli, (.1, 1.0, 0), 0, 1); B.cams(C(B, S, 'feet_hall', amt=.2))
    B = H(31); B.cams(C(B, S, 'feet_cu', lens=50, amt=.15))
    B = H(32); B.p(eli, EH1[0], EH1[1], (.1, -2.6, 0), None, 'scared'); B.look(eli, (.1, -2.6, 0), 0, 1); B.cams(C(B, S, 'hall_back', lens=28))
    B = R(33); B.sfx(.35, 'stab', 1.0); B.cams(C(B, S, 'feet_room', w=.9), C(B, S, 'feet_end', w=.9))


# ============================================================================ PART 6 – THE VOICE MEMO
def part_f():
    ns_light()
    T2 = S_(2)
    mode(F, S, 0, 'room', 'night'); mode(F, S, 0, 'hall', 'night'); mode(F, S, T2, 'room', 'day'); mode(F, S, T2, 'hall', 'day')
    for ob, e in ((RM.fill, 90), (RM.fairy, 18), (RM.night, 25)): F.kf(ob.data, 'energy', [(0, e), (T2, 60 if ob is RM.fill else 0)], const=True)   # "every light on"
    try: F.kf(F.sun.data, 'energy', [(0, 0), (T2, 3.5)], const=True)
    except Exception as e: print('sun', e)
    world_strength([(0, .3), (T2, 1.0)])
    clock_show(F, S, [(0, '3:08'), (T2, '3:07')])
    S.LEAF_A = [(0, 0), (S_(3), 0), (S_(3) + 1.2, -1.35)]; S.KN = [S_(14) + .15]; leaf_anim(F, S)
    note_on_door()
    fr = foot_room(); fr.on(0, T2)
    closet_light(S_(3) + .8); F.kf(S.red.data, 'energy', [(0, 9), (T2, 0)], const=True)
    dl = city.point(S.c, (OR + NX + .45, NY - .8, 1.8), 0, (1, .93, .82), 1.2, True); F.kf(dl.data, 'energy', [(0, 0), (S_(6), 140), (S_(17), 0)], const=True)   # soft daylight bounce on the nightstand
    S.porchl.data.energy = 0
    ph_off = phone2('ph_off', None); ph_on = phone2('ph_on', ('VOICE MEMO', '03:07 AM', '2 YEARS AGO')); bg = bag(); cb = cable()
    HOLD = ('handR', (0, -.03, .02), (pi / 2, 0, 0))
    bg.on(S_(5), S_(6)); bg.hold(S_(5), eli, *HOLD)
    ph_off.on(S_(5), S_(7) + .2); ph_off.hold(S_(5), eli, *HOLD); ph_off.at(S_(6) + .6, (OR + PH[0], PH[1], NZ + .006), (0, 0, .3))
    ph_on.on(S_(7) + .2, END); ph_on.at(S_(7) + .2, (OR + PH[0], PH[1], NZ + .006), (0, 0, .3)); ph_on.hold(S_(15), eli, *HOLD)
    cb.on(S_(6) + .6, S_(15)); cb.at(S_(6) + .6, (OR + PH[0], PH[1] + .2, NZ + .004), (0, 0, .3))
    S.EPOS = EW; S.EFACE = (EW[0] - .1, EW[1] + 1); S.EFACE2 = (EW[0], EW[1] - 1)
    def eli_bed(B, ex, look=(PH[0], PH[1], NZ), **k): return sit(B, ex, look, **k)
    B = R(0); sit(B, 'scared', (.5, .5, 0)); B.cams(C(B, S, 'feet_room', w=.6), C(B, S, 'eli_ms', w=1.0))
    B = R(1); sit(B, 'tired', DOOR_LOOK); B.cams(C(B, S, 'room_wide', slide=.2), C(B, S, 'eli_cu', w=.9))
    B = R(2); B.p(eli, .9, -1.0, (.5, .5, 0), None, 'worried'); B.look(eli, (.5, .5, 0), 0, 1); B.sfx(.0, 'birds', .6); B.cams(C(B, S, 'feet_room', amt=.1), C(B, S, 'room_wide', w=.9))
    B = R(3); B.p(eli, .9, -1.0, WARD_LOOK, None, 'worried'); B.g(eli, .1, .7, EW[0], EW[1]); B.cams(C(B, S, 'room_wide2', w=.8), C(B, S, 'boots_cu', w=.9))
    B = R(4); B.p(eli, EW[0], EW[1], (WX - .2, WY - .05, .1), 'kneel', 'worried'); B.p(eli, EW[0], EW[1], (WX - .2, WY - .05, .1), 'reachR', None, u=.3, on=False); B.sfx(.45, 'rattle', .8)
    B.cams(C(B, S, 'e34', lens=40), C(B, S, 'boots_cu', w=.8, lens=50))
    B = R(5); B.p(eli, EW[0], EW[1], (EW[0], EW[1] - .3, .8), 'holdR', 'shock'); B.look(eli, (EW[0] + .05, EW[1] - .35, .9), 0, 1); B.cams(C(B, S, 'ecu', lens=50, amt=.12))
    B = R(6); B.p(eli, EW[0], EW[1], PH + (NZ,), None, 'worried', u1=.25); B.on(eli); B.g(eli, .0, .5, EX + .2, EY - .1); eli_bed(B, 'worried', u=.55); B.cams(C(B, S, 'room_wide2', w=.9), C(B, S, 'phone_cu', w=1.0))
    B = R(7); eli_bed(B, 'shock'); B.sfx(.2, 'chime', .6); B.cams(C(B, S, 'phone_cu', lens=60, amt=.12))
    B = R(8); eli_bed(B, 'worried'); B.cams(C(B, S, 'eli_cu', lens=50))
    B = R(9); eli_bed(B, 'scared'); B.cams(C(B, S, 'phone_cu', lens=70, amt=.15))
    B = R(10); eli_bed(B, 'scared'); B.cams(C(B, S, 'phone_cu', lens=80, amt=.2))
    B = R(11); eli_bed(B, 'shock'); B.sfx(.0, 'static', .5); B.cams(C(B, S, 'eli_cu', lens=55, amt=.1))
    B = R(12); eli_bed(B, 'scared'); B.cams(C(B, S, 'phone_cu', lens=55), C(B, S, 'eli_ms', w=.9))
    B = R(13); eli_bed(B, 'scared', WARD_LOOK); B.cams(C(B, S, 'ward_cu', amt=.15), C(B, S, 'eli_cu', w=.9))
    B = R(14); eli_bed(B, 'shock', WARD_LOOK); B.sfx(.2, 'static', .5).sfx(.55, 'knock', 1.0); B.cams(C(B, S, 'ward_cu', lens=45, amt=.25))
    B = R(15); eli_bed(B, 'sad', (EX + .1, EY - .35, .8), pose='phone'); B.cams(C(B, S, 'eli_ms', amt=.15))
    B = R(16); eli_bed(B, 'sad', (EX + .1, EY - .35, .8), pose='phone'); B.cams(C(B, S, 'eli_cu', lens=55))
    # hallway, daylight: Mom at the front door
    MP = (.22, 1.15); EP0, EP1 = (.7, -2.2), (.6, -.2); S.HEPOS = EP1; S.HEFACE = MP
    def mom_d(B, ex, look=FD_LOOK, pose=None, **k): B.p(mom, MP[0], MP[1], look, pose, ex, **k); B.look(mom, look, 0, 1); return B
    B = H(17); mom_d(B, 'neutral'); B.cams(C(B, S, 'hall_back', w=1.0))
    B = H(18); mom_d(B, 'neutral'); B.p(eli, EP0[0], EP0[1], (MP[0], MP[1], 1.5), None, 'worried'); B.g(eli, .1, 1, .65, -1.2); B.sfx(.1, 'steps', .5); B.cams(C(B, S, 'hall_eli2'))
    B = H(19); mom_d(B, 'neutral'); B.p(eli, .65, -1.2, (MP[0], MP[1], 1.5), None, 'worried'); B.g(eli, 0, .8, EP1[0], EP1[1]); B.cams(C(B, S, 'mom_back', lens=40))
    def pair(B, mex, eex, mlook=None, mpose=None, **k):
        mom_d(B, mex, mlook or (EP1[0], EP1[1], 1.3), mpose, **k); B.p(eli, EP1[0], EP1[1], (MP[0], MP[1], 1.6), None, eex); B.look(eli, (MP[0], MP[1], 1.62), 0, 1); return B
    B = H(20); pair(B, 'neutral', 'worried', FD_LOOK); B.cams(C(B, S, 'hall_eli2', lens=45))
    B = H(21); pair(B, 'fake', 'worried'); B.cams(C(B, S, 'mom_ms', lens=45, mv='push', amt=.1))
    B = H(22); pair(B, 'fake', 'scared'); B.cams(C(B, S, 'hall_eli2', lens=50))
    B = H(23); pair(B, 'fake', 'sad'); B.cams(C(B, S, 'ots_mom', lens=45))
    B = H(24); pair(B, 'neutral', 'scared', mpose='chan', hr=.38, hy=.1); B.cams(C(B, S, 'mom_ms', lens=55, mv='push', amt=.15))
    B = H(25); pair(B, 'menacing', 'shock', mpose='chan', hr=.2); B.cams(C(B, S, 'mom_ms', lens=65, mv='push', amt=.2))
    B = H(26); pair(B, 'menacing', 'scared'); B.cams(C(B, S, 'mom_ms', lens=50))
    B = H(27); pair(B, 'smug', 'scared'); B.sfx(.0, 'hum', 1.0); B.cams(C(B, S, 'ots_mom', lens=40), C(B, S, 'mom_ms', w=.8, lens=55))
    B = H(28); pair(B, 'smug', 'shock'); B.cams(C(B, S, 'hall_eli2', lens=55, amt=.1))
    B = H(29); pair(B, 'smug', 'scared'); B.cams(C(B, S, 'hall_back', lens=35))
    B = H(30); pair(B, 'menacing', 'shock'); B.sfx(.3, 'stab', 1.0); B.cams(C(B, S, 'mom_ms', lens=70, mv='push', amt=.25))


# ============================================================================ PART 7 – NIGHT EIGHT
def part_g():
    ns_light()
    mode(F, S, 0, 'room', 'night'); mode(F, S, 0, 'hall', 'night')
    T10 = S_(10); clock_show(F, S, [(0, '3:06')] + clock_flicker(T10 + 1.0, S_(14)) + [(S_(14), '3:07')])
    for t, n in clock_flicker(T10 + 1.0, S_(14)): pass
    S.LEAF_A = [(0, 0)]; S.KN = [S_(14) + .2, S_(14) + .6, S_(14) + 1.0, S_(24) + .1, S_(24) + .35, S_(24) + .6]
    leaf_bulge(S_(25) + .2, S_(26)); leaf_anim(F, S)
    S.note2.at(0, (OR + WX - .3, WY - .345, 1.3)); S.note2.on(0, 999)
    note_on_door(); S.porchl.data.energy = 0
    pn = phone2('ph_on', ('VOICE MEMO', '03:07 AM', '2 YEARS AGO')); HOLD = ('handR', (0, -.03, .02), (pi / 2, 0, 0))
    pn.on(0, END); pn.hold(0, eli, *HOLD); pn.at(S_(20), (OR + PH[0], PH[1], NZ + .006), (0, 0, .3))
    pc = pancakes(); pz = A.surface_z(OR - 1.12, .45, z0=1.2); pc.at(0, (OR - 1.12, .45, pz + .002), (0, 0, .4)); pc.on(0, 999)
    PHL = (EX + .1, EY - .35, .8)
    B = R(0); sit(B, 'tired', PHL, pose='phone'); B.cams(C(B, S, 'clock', w=.5, lens=40), C(B, S, 'room_wide2', w=1.0), C(B, S, 'eli_ms', w=1.0))
    for i, (ex, cams) in enumerate((('tired', ('room_wide',)), ('tired', ('room_wide2',)), ('worried', ('eli_ms', 'eli_cu')), ('worried', ('bed_two',)),
                                    ('shock', ('eli_cu',)), ('scared', ('eli_cu',)), ('sad', ('e34',)), ('worried', ('door_room',)), ('scared', ('eli_cu',))), 1):
        B = R(i); sit(B, ex, DOOR_LOOK if i in (8, 9) else PHL, pose='phone')
        if i == 5: B.sfx(.3, 'static', .5)
        if i == 6: B.sfx(.0, 'static', .3)
        B.cams(*[C(B, S, n, w=.9 if k else 1.0, lens=50 if n == 'eli_cu' else None) if n == 'eli_cu' else C(B, S, n, w=.9 if k else 1.0) for k, n in enumerate(cams)])
    B = R(10); sit(B, 'worried', CLK_LOOK, pose='phone'); B.sfx(.3, 'tick', .6); B.cams(C(B, S, 'clock'))
    B = R(11); sit(B, 'scared', CLK_LOOK, pose='phone'); B.cams(C(B, S, 'clock', lens=60, amt=.25))
    B = R(12); sit(B, 'scared', CLK_LOOK, pose='phone'); B.cams(C(B, S, 'eli_ms'))
    B = R(13); sit(B, 'scared', WARD_LOOK, pose='phone'); B.sfx(.2, 'cold', .6); B.cams(C(B, S, 'room_wide2'))
    B = R(14); sit(B, 'shock', WARD_LOOK, pose='phone'); B.sfx(.2, 'knock', .45).sfx(.6, 'knock', .45).sfx(1.0, 'knock', .45); B.cams(C(B, S, 'ward_cu', amt=.2))
    B = R(15); sit(B, 'scared', WARD_LOOK, pose='phone'); B.cams(C(B, S, 'ward_cu', lens=45, amt=.15), C(B, S, 'eli_cu', w=.8))
    B = R(16); sit(B, 'scared', DOOR_LOOK, pose='phone'); B.cams(C(B, S, 'door_room', amt=.15))
    B = H(17); B.p(mom, -.55, .5, (.7, -2.6, 1.3), None, 'neutral'); B.look(mom, (.7, -2.6, 1.3), 0, 1); B.cams(C(B, S, 'mom_ms', lens=45, mv='push', amt=.12))
    B = R(18); sit(B, 'worried', WARD_LOOK, pose='phone'); B.cams(C(B, S, 'eli_cu', lens=50))
    B = R(19); sit(B, 'worried', CLK_LOOK, pose='phone'); B.cams(C(B, S, 'clock', lens=55))
    EC = (WX - .42, WY - .5); S.EPOS = EC; S.EFACE = S.EFACE2 = (EC[0] + .1, EC[1] + 1)
    B = R(20); B.p(eli, EX + .35, EY - .2, WARD_LOOK, None, 'scared'); B.g(eli, .05, .7, EC[0], EC[1]); B.look(eli, (EC[0] - 1.2, EC[1] + .05, 1.15), .75, 1); B.sfx(.05, 'steps', .4)
    B.cams(C(B, S, 'room_wide', slide=.15), C(B, S, 'e34', w=.9))
    def ear(B, ex): B.p(eli, EC[0], EC[1], (EC[0] - 1.2, EC[1] + .05, 1.15), None, ex); B.look(eli, (EC[0] - 1.2, EC[1] + .05, 1.15), 0, 1); return B
    B = R(21); ear(B, 'worried'); B.cams(C(B, S, 'eback', lens=32))
    B = R(22); ear(B, 'scared'); B.cams(C(B, S, 'ear_cam', amt=.12))
    B = R(23); ear(B, 'scared'); B.cams(C(B, S, 'room_wide', lens=26))
    B = R(24); ear(B, 'shock'); B.sfx(.1, 'knock', 1.0).sfx(.35, 'knock', 1.0).sfx(.6, 'knock', 1.0); B.shake(.1, .02); B.cams(C(B, S, 'ear_cam', lens=22, amt=.15))
    B = R(25); B.p(eli, EC[0], EC[1], WARD_LOOK, None, 'shock'); B.g(eli, .1, .6, EC[0] - .1, EC[1] - .5); B.sfx(.2, 'creak', .9); B.cams(C(B, S, 'ward_cu', amt=.2))
    S.EPOS = (EC[0] - .1, EC[1] - .5)
    B = R(26); B.p(eli, EC[0] - .1, EC[1] - .5, WARD_LOOK, None, 'scared'); B.look(eli, WARD_LOOK, 0, 1); B.cams(C(B, S, 'e34', lens=45))
    B = R(27); B.p(eli, EC[0] - .1, EC[1] - .5, WARD_LOOK, None, 'shock'); B.cams(C(B, S, 'e34', lens=38, amt=.2))
    B = R(28); B.p(eli, EC[0] - .1, EC[1] - .5, (PH[0], PH[1], NZ), None, 'scared'); B.look(eli, (PH[0], PH[1], NZ), 0, 1); B.cams(C(B, S, 'phone_cu', lens=55, amt=.12))
    B = R(29); B.p(eli, EC[0] - .1, EC[1] - .5, WARD_LOOK, None, 'shock'); B.sfx(.3, 'stab', 1.0); B.cams(C(B, S, 'ward_cu', lens=50, amt=.25))


# ============================================================================ PART 8 – 3:08
def part_h():
    mode(F, S, 0, 'room', 'night'); mode(F, S, 0, 'hall', 'night')
    clock_show(F, S, [(0, '3:07'), (E_(17) - .2, '3:08')])
    S.LEAF_A = [(0, 0)]; S.KN = [S_(8) + k * .5 for k in range(4)] + [S_(13) + .3, S_(13) + 1.1] + [S_(16) + k * .22 for k in range(14)]; leaf_anim(F, S)
    leaf_bulge(S_(16), S_(17) + 1.0, .035)
    S.note2.at(0, (OR + WX - .3, WY - .345, 1.3)); S.note2.on(0, S_(11))
    note_on_door(); S.porchl.data.energy = 0; street()
    t12, t14 = S_(12), E_(13)
    for k, p in enumerate(S.tape): p.on(t12 + (t14 - t12) * k / len(S.tape), 999)
    S.torn.at(0, (OR + WX - .3, WY - .352, 1.1), (0, 0, 0)); S.torn.on(S_(14) + .6, 999)
    MD = (1.15, -1.55); EB = (WX - .3, WY - 1.3); S.EPOS = (WX - .42, WY - .5); S.MPOS = MD; S.EFACE = S.EFACE2 = (WX - .3, WY + .5); S.MFACE = (.3, -.6)
    mn = S.mnote; mn.on(S_(6), END); mn.hold(S_(6), mom, 'handR', (0, -.02, .03), (pi / 2, 0, 0)); mn.hold(S_(6) + 1.2, eli, 'handR', (0, -.02, .03), (pi / 2, 0, 0))
    mn.at(S_(11), (OR + EX + .35, EY - .25, EZ + .45), (-pi / 2, 0, .4))
    tr = taperoll(); tr.on(S_(11), E_(14)); tr.hold(S_(11), mom, 'handR', (0, -.02, .04), (0, 0, 0))
    ns_light(); pb = phone2('ph_new', ('NEW VOICE MEMO', '03:07 AM', 'TONIGHT')); pb.on(S_(23), END)
    pb.fn(S_(23), lambda t, st: (Vector((OR + PH[0] + .003 * math.sin(t * 90) * (math.sin(t * 6) > 0), PH[1], NZ + .006)), Euler((0, 0, .3)).to_quaternion(), 1.0))
    B = R(0); B.p(eli, WX - .42, WY - .5, WARD_LOOK, None, 'scared'); B.cams(C(B, S, 'e34', lens=32))
    B = R(1); B.p(eli, WX - .42, WY - .5, WARD_LOOK, None, 'scared'); B.g(eli, .05, .95, EB[0], EB[1]); B.cams(C(B, S, 'room_wide2', lens=26))
    def mom_door(B, ex, pose=None): B.p(mom, MD[0], MD[1], (EB[0], EB[1], 1.1), pose, ex); B.look(mom, (EB[0], EB[1], 1.1), 0, 1); return B
    B = R(2); B.p(eli, EB[0], EB[1], (MD[0], MD[1], 1.5), None, 'scared'); mom_door(B, 'cry'); B.cams(C(B, S, 'ots_door', lens=32), C(B, S, 'mom_v', w=.9))
    B = R(3); B.p(eli, EB[0], EB[1], (MD[0], MD[1], 1.5), None, 'worried'); mom_door(B, 'cry'); B.cams(C(B, S, 'mom_v', lens=55, amt=.15))
    EM = (.8, -1.15)
    EM = (.0, .05)
    B = R(4); B.p(eli, EB[0], EB[1], (MD[0], MD[1], 1.5), None, 'worried'); B.g(eli, .3, 1, EM[0], EM[1]); mom_door(B, 'cry'); B.g(mom, .3, 1, .55, -.6); B.on(mom); B.cams(C(B, S, 'mom_v', lens=45), C(B, S, 'room_wide2', w=.9))
    MD = (.55, -.6); S.EPOS = EM; S.EFACE = S.EFACE2 = MD; S.MPOS = MD; S.MFACE = EM
    def close(B, mex='cry', eex='worried', mpose=None, epose=None):
        B.p(mom, MD[0], MD[1], (EM[0], EM[1], 1.2), None if mpose == 'holdR' else mpose, mex); B.look(mom, (EM[0], EM[1], 1.25), 0, 1)
        B.p(eli, EM[0], EM[1], (MD[0], MD[1], 1.5), None if epose == 'holdR' else epose, eex); B.look(eli, (MD[0], MD[1], 1.55), 0, 1)
        if epose == 'holdR': eli.poses.append((B.u(0), B.u(1) + .02, 'chan', dict(PHONE_POSE)))
        if mpose == 'holdR': mom.poses.append((B.u(0), B.u(1) + .02, 'chan', dict(PHONE_POSE)))
        return B
    B = R(5); close(B, mpose='give'); B.cams(C(B, S, 'room_wide2', lens=30, amt=.1))
    B = R(6); close(B, mpose='give', epose='holdR'); B.cams(C(B, S, 'e34', lens=30, amt=.12))
    B = R(7); close(B, epose='holdR'); B.cams(C(B, S, 'mom_hi', amt=.12))
    B = R(8); close(B, 'scared', 'shock', epose='holdR'); B.sfx(.1, 'laugh_d', 1.0); B.cams(C(B, S, 'mom_hi', lens=34, amt=.15))
    B = R(9); close(B, 'scared', 'shock', epose='holdR'); B.sfx(.0, 'laugh_m', 1.0).sfx(.55, 'laugh_e', 1.0); B.cams(C(B, S, 'e34', lens=32), C(B, S, 'room_wide2', w=.8, lens=28))
    B = R(10); close(B, 'scared', 'scared', epose='holdR'); B.cams(C(B, S, 'e34', lens=36, amt=.2))
    MW, EWt = (WX + .45, WY - .67), (WX - .45, WY - .67)
    B = R(11); close(B, 'worried', 'worried', mpose='holdR'); B.cams(C(B, S, 'room_wide2', lens=28))
    def tape(B, mex='worried', eex='scared', u=0):
        B.p(mom, MW[0], MW[1], WARD_LOOK, 'reachR', mex, u=u, on=u == 0); B.look(mom, WARD_LOOK, u, 1); B.p(eli, EWt[0], EWt[1], WARD_LOOK, 'reachR', eex, u=u, on=u == 0); B.look(eli, WARD_LOOK, u, 1); return B
    B = R(12); B.p(mom, MD[0], MD[1], WARD_LOOK, None, 'worried', u1=.15); B.g(mom, 0, .35, MW[0], MW[1]); B.p(eli, EM[0], EM[1], WARD_LOOK, None, 'scared', u1=.15); B.g(eli, 0, .35, EWt[0], EWt[1]); B.on(eli, mom)
    tape(B, u=.36); B.sfx(.45, 'tape', .9).sfx(.75, 'tape', .9); B.cams(C(B, S, 'room_wide2', w=1.0))
    B = R(13); tape(B); B.sfx(.1, 'tape', .9).sfx(.5, 'tape', .8); B.cams(C(B, S, 'room_wide', slide=.15))
    B = R(14); tape(B); B.cams(C(B, S, 'note_top', amt=.15))
    B = R(15); tape(B, 'cry'); S.EPOS = EWt; S.EFACE = (EWt[0], EWt[1] + 1); B.cams(C(B, S, 'eback', lens=30))
    B = R(16); tape(B, 'scared', 'shock'); B.shake(.1, .03); B.sfx(.0, 'knock', 1.0).sfx(.25, 'knock', 1.0).sfx(.5, 'knock', 1.0).sfx(.75, 'knock', 1.0); B.cams(C(B, S, 'room_wide2', lens=30, amt=.2))
    B = R(17); tape(B, 'scared', 'shock'); B.cams(C(B, S, 'clk_cu', amt=.15))
    B = R(18); tape(B, 'shock', 'shock'); B.sfx(.0, 'clockstop', .8); B.cams(C(B, S, 'room_wide', lens=28, slide=.1))
    B = R(19); tape(B, 'worried', 'worried'); B.cams(C(B, S, 'room_wide', slide=.15))
    B = R(20); tape(B, 'sad', 'sad'); B.sfx(.0, 'rain', .7); B.cams(C(B, S, 'room_wide2', lens=28))
    HG = (.25, -.25)
    B = R(21); B.p(eli, HG[0] + .24, HG[1], (HG[0] - .26, HG[1], 1.0), 'hug', 'cry'); B.p(mom, HG[0] - .26, HG[1], (HG[0] + .24, HG[1], .9), 'kneel', 'cry'); mom.poses.append((B.u(0), B.u(1) + .02, 'hug', {}))
    B.cams(C(B, S, 'room_wide2', lens=30), )
    B = R(22); sit(B, 'shut', (EX, -.2, .9)); sit(B, 'shut', (1.0, .0, 1.1), who=mom, y=-.08); B.cams(C(B, S, 'bed_two', w=1.0))
    B = R(23); sit(B, 'shut', None); sit(B, 'shut', None, who=mom, y=-.08); B.sfx(.2, 'buzz', 1.0); B.ex(eli, 'tired', .6); B.cams(C(B, S, 'phone_cu', lens=50, amt=.15), C(B, S, 'bed_two', w=.8))
    B = R(24); sit(B, 'worried', (PH[0], PH[1], NZ)); sit(B, 'shut', None, who=mom, y=-.08); B.sfx(.0, 'buzz', .8); B.cams(C(B, S, 'phone_cu', lens=70, amt=.2))
    B = R(25); sit(B, 'shock', (PH[0], PH[1], NZ)); sit(B, 'shut', None, who=mom, y=-.08); B.cams(C(B, S, 'bed_two', lens=28, amt=.15))
    B = R(26); sit(B, 'scared', (EX, .05, 1.0)); sit(B, 'shut', None, who=mom, y=-.08); B.cams(C(B, S, 'eli_cu', lens=45))
    B = H(27); B.sfx(.2, 'knockfar', .7).sfx(.45, 'knockfar', .65).sfx(.7, 'knockfar', .7); B.cams(C(B, S, 'fd_open', lens=35, amt=.25))
    porch_flicker(F, S, S_(27), END, 40)
    B = H(28); B.sfx(.0, 'stab', .9); B.cams(C(B, S, 'door_note', lens=40, amt=.3))


dict(h307e=part_e, h307f=part_f, h307g=part_g, h307h=part_h)[KEY]()
F.finish(); F.save(.0)
_w = bpy.context.scene.world; _v = _w.node_tree.nodes.get('FILM_FOG') if _w and _w.use_nodes else None
if _v and not DAY:
    dv = _v.inputs['Density'].default_value
    room_t = sorted(set(round(x['f0'] / 24, 2) for x in F.shots if x.get('set') == 'hroom')); hall_t = sorted(set(round(x['f0'] / 24, 2) for x in F.shots if x.get('set') == 'hhall'))
    ev = sorted([(t, dv) for t in room_t] + [(t, 0.0) for t in hall_t])
    # fog lives in a box around the bedroom only (not in the infinite world): hall/porch/street frames carry no volume at all,
    # which is what made the outdoor porch frames 27-46 s/frame on the PC
    _fm = bpy.data.materials.new('room_fog'); _fm.use_nodes = True; _fn = _fm.node_tree.nodes
    for _n in list(_fn): _fn.remove(_n)
    _fo = _fn.new('ShaderNodeOutputMaterial'); _pv = _fn.new('ShaderNodeVolumePrincipled')
    for _k in ('Density', 'Anisotropy', 'Color'): _pv.inputs[_k].default_value = _v.inputs[_k].default_value
    _fm.node_tree.links.new(_pv.outputs[0], _fo.inputs['Volume'])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(S.OR, 0.0, 1.32)); _fb = bpy.context.active_object; _fb.name = 'room_fog'
    _fb.scale = (5.2, 5.4, 2.62); _fb.data.materials.append(_fm)
    for _a in ('visible_diffuse', 'visible_glossy', 'visible_shadow'):
        try: setattr(_fb, _a, False)
        except Exception: pass
    for _l in [l for l in _w.node_tree.links if l.from_node == _v]: _w.node_tree.links.remove(_l)
    for t, d in ev:
        _fb.hide_render = d == 0.0; _fb.keyframe_insert('hide_render', frame=int(round(t * 24)))
    try:
        _act = _fb.animation_data.action; _fcs = list(getattr(_act, 'fcurves', []) or [])
        if not _fcs:
            for _ly in getattr(_act, 'layers', []):
                for _st in _ly.strips:
                    for _cb in _st.channelbags: _fcs += list(_cb.fcurves)
        for fc in _fcs:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    except Exception as _e: print('fog kf interp', _e)
_ro = bpy.data.objects.get('rain')                       # cheap rain: opaque thin streaks, camera-only, no motion-blur sampling (outdoor shots were 26 s/frame)
if _ro:
    for _a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter', 'visible_shadow'):
        try: setattr(_ro, _a, False)
        except Exception: pass
    try: _ro.cycles.use_motion_blur = False
    except Exception: pass
    for _m in _ro.data.materials:
        _b = _m.node_tree.nodes.get('Principled BSDF') if _m and _m.use_nodes else None
        if _b: _b.inputs['Alpha'].default_value = 1.0; _b.inputs['Emission Color'].default_value = (.6, .68, .8, 1); _b.inputs['Emission Strength'].default_value = .35
try: bpy.context.scene.cycles.transparent_max_bounces = 6
except Exception: pass
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(F.dir, F.key + '.blend'), compress=True)
import json; json.dump([(x['f0'], x['f1'], x.get('mv'), x.get('set')) for x in F.shots], open(os.path.join(F.dir, 'shots.json'), 'w'))
json.dump(HS.LOG, open(os.path.join(F.dir, 'assets_log.json'), 'w'), indent=0, default=str)
print('SHOTS', len(F.shots), 'END', END)
if os.environ.get('DBG'): exec(open(os.environ['DBG']).read())
if os.environ.get('QC'):                                  # cloud QC stills (Cycles CPU, tiny): QC=270 [QCF=f1,f2..]
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('QCS', 6)); sc.cycles.device = 'CPU'; sc.render.use_motion_blur = False
    try: sc.render.compositor_device = 'CPU'
    except Exception: pass
    sc.render.use_compositing = os.environ.get('QCCOMP') == '1'
    w = int(os.environ['QC']); sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, int(w * 16 / 9), 100
    fl = [int(x) for x in os.environ['QCF'].split(',')] if os.environ.get('QCF') else [x['f0'] + int((x['f1'] - x['f0']) * .6) for x in F.shots]
    od = '/tmp/qc/' + KEY; os.makedirs(od, exist_ok=True)
    for f in fl:
        sc.frame_set(f); sc.camera = [x['cam'] for x in F.shots if x['f0'] <= f][-1]; sc.render.filepath = os.path.join(od, 'f%05d.png' % f); bpy.ops.render.render(write_still=True)
    print('QC', len(fl))
