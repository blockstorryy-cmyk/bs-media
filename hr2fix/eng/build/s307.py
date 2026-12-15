# "3:07" season 1 – shared stage: sets (hhall + hroom), cast, hero props, lights, camera presets.
#   from s307 import *; F, ST = stage('h307a', day=False)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lh import *
import emo, city
import viral.filmlook as FLK, viral.shots as SHS
import assets as A, hr_sets as HS
HS.MOVABLE_DOOR = True
from hr_sets import PRE

WX, WY = .6, 1.67            # wardrobe (bedroom back wall)
NX, NY = -.3, 1.62           # nightstand clock
EX, EY = -.78, .7            # Eli sitting on the bed edge
HX, HY = -1.38, 1.0          # hall console (clock)
DOOR_B = (.75, 1.65)         # bedroom door hole x-range (front wall y=-2)


class St: pass


def stage(key, day=False, hdri=None, eli_kw=None, mom_kw=None):
    _day = (2.2, (1.0, .2, 2.4), (1, .95, .85), 1.0, (.7, .72, .76), 60, 300, .05, (.6, .7, .85), (.8, .8, .78), (.9, .9, .88), .5)
    if day: PRE.update(hroom=_day, hhall=_day)
    CN.enable(); FLK.enable(fog=0.0 if day else .012, world=.6 if day else .3, key=8 if day else 10, vend=14.0, vtile='2', vsamp=64)
    VI.enable(mood={'hroom': 'horror', 'hhall': 'horror', '*': 'horror'}, target=2.4, maxlen=3.4); olr.frame_guard()
    F = FFilm(key); F.build('hhall', 'hroom'); c = F.coll; S = St(); S.c = c; S.day = day
    S.RM, S.HL = F.hroom, F.hhall; S.OR, S.OH = O['hroom'], O['hhall']
    try: F.kf(F.sun.data, 'energy', [(0, 3.5 if day else 0)], const=True)
    except Exception as e: print('sun', e)
    A.hdri(bpy.context.scene, hdri or ('preller_drive' if day else 'dikhololo_night'), strength=1.0 if day else .35, rot=1.2)
    L = F.T['lines']; S.L = L; S.S_ = lambda i: L[i]['start']; S.E_ = lambda i: L[i]['start'] + L[i]['dur']
    # ---- cast
    ek = dict(hs='messy', hair='#2a1a12', top='#4a5a7a', kit='pj', bottom='#3a4560', bottex='cloth', skinc='#e6b48e', iris='#3a2a1a', scale=.8, shoe='#8a8f98'); ek.update(eli_kw or {})
    mk = dict(hs='long', hair='#3a2418', top='#7a6a8a', kit='pj', bottom='#5a5068', bottex='cloth', skinc='#e8b896', iris='#3a5a4a', scale=.96, shoe='#5a5050'); mk.update(mom_kw or {})
    S.eli = F.add(anim.human(ek.pop('name', 'eli'), c, **ek))
    S.mom = F.add(anim.human(mk.pop('name', 'mom'), c, **mk))
    S.NZ = A.surface_z(S.OR + NX, NY, z0=1.2); S.HZ = A.surface_z(S.OH + HX, HY + .15, z0=1.4)
    MZ = A.surface_z(S.OR - .95, .7, z0=1.2); S.EZ = max(.1, MZ - .40)
    _props(F, S); _lights(F, S)
    return F, S


# ------------------------------------------------------------------ hero props
def _clock(c, name, txt, red=True):
    b = MB(name, 90); b.box((.22, .1, .1), (0, 0, .05), mat('clk', None, hexc('#18181b'), .32), bev=.02, guard=False)
    b.box((.17, .01, .06), (0, -.051, .055), mat('clkscr', None, (.02, .0, .0), .15), bev=.004, guard=False); o = b.obj(c)
    text(txt, (0, -.058, .055), (pi / 2, 0, 0), .048, mat('clkred', None, (1, .05, .03), .3, emit=(1, .05, .03), es=3.5), c, .003, parent=o); return o


def _paper(c, name, lines, w=.21, h=.28, ink='#6a0a0a', size=.05, torn=False):
    b = MB(name, 91); pap = mat('hr_note', None, hexc('#f3eee0'), .92)
    if torn:
        b.box((w * .52, .004, h), (-w * .25, 0, 0), pap, rot=(0, .05, 0), bev=0, guard=False); b.box((w * .5, .004, h), (w * .3, 0, .01), pap, rot=(0, -.08, 0), bev=0, guard=False)
    else:
        b.box((w, .004, h), (0, 0, 0), pap, rot=(0, .05, 0), bev=0, guard=False)
        for sx in (-1, 1): b.box((.06, .006, .022), (sx * w * .38, -.002, h / 2 - .005), mat('tape', None, hexc('#e8e0c0'), .35, alpha=.7), rot=(0, sx * .5, 0), bev=0, guard=False)
    o = b.obj(c); n = len(lines)
    for k, s in enumerate(lines): text(s, (0, -.004, (n - 1) / 2 * size * 1.4 - k * size * 1.4), (pi / 2, 0, 0), size, mat('ink_' + ink, None, hexc(ink), .6), c, .0015, parent=o)
    return o


def _wardrobe(c, WD):
    b = MB('ward', 92); dk = mat('wardin', None, (.004, .004, .005), .9)
    for (sz, lc, m) in (((1.2, .04, 2.15), (0, .29, 1.075), WD), ((.05, .62, 2.15), (-.575, 0, 1.075), WD), ((.05, .62, 2.15), (.575, 0, 1.075), WD),
                        ((1.2, .62, .05), (0, 0, .025), WD), ((1.2, .62, .05), (0, 0, 2.125), WD), ((1.1, .02, 2.0), (0, .26, 1.05), dk)):
        b.box(sz, lc, m, bev=.008, guard=False)
    _ft = (A.tex_id('fabric') or A.tex_id('denim') or [None])
    for k in range(7):
        col = [(.16, .16, .2), (.3, .14, .12), (.14, .22, .2), (.22, .18, .28), (.1, .1, .12), (.36, .3, .22), (.2, .24, .34)][k]
        cm = A.pbr(_ft[k % len(_ft)], .4, col) if _ft[0] else mat('coat%d' % k, 'cloth', col)
        b.box((.13 + .03 * (k % 2), .46, .8 + .12 * (k % 3)), (-.46 + k * .15, .04, 1.36 - .06 * (k % 3)), cm, rot=(0, .05 * (k % 2), .1 * (k - 3)), bev=.06, guard=False)
        b.box((.16, .48, .1), (-.46 + k * .15, .04, 1.72), cm, bev=.05, guard=False)
    b.cyl(.012, 1.1, (0, .05, 1.78), mat('hr_rail', 'metal', hexc('#888888'), .3, metal=.9), rot=(0, pi / 2, 0), seg=8)
    b.box((1.28, .68, .08), (0, 0, 2.18), WD, bev=.02); b.box((.6, .03, 2.0), (.3, -.31, 1.06), WD, bev=.008, guard=False)
    for zz in (.55, 1.45): b.box((.46, .035, .62), (.3, -.318, zz), WD, bev=.012, guard=False)
    for k, (x, h) in enumerate(((-.4, .3), (-.1, .22), (.35, .26))): b.box((.25, .3, h), (x, 0, 2.22 + h / 2), mat('hr_boxw%d' % k, 'plaster', hexc(['#b8a07a', '#9a8a6a', '#c0b090'][k]), .8), rot=(0, 0, .08 * k), bev=.01)
    return b.obj(c)


def _leaf(c, WD):
    b = MB('leaf', 93); b.box((.58, .03, 2.0), (.29, 0, 1.0), WD, bev=.008, guard=False)
    for zz in (.55, 1.45): b.box((.46, .035, .62), (.29, -.006, zz - .06), WD, bev=.012, guard=False)
    b.ball(.016, (.52, -.03, 1.1), mat('hr_iron', None, hexc('#2a2622'), .4, metal=.8), seg=12, rings=8); return b.obj(c)


def _eyes(c, col=(1, .9, .6)):
    b = MB('eyes', 94); g = mat('eyeglow', None, (.9, .85, .6), .3, emit=col, es=12)
    for sx in (-1, 1): b.ball(.015, (sx * .06, 0, 0), g, seg=10, rings=6)
    return b.obj(c)


def _bdoor(c, WD):
    """bedroom door leaf, origin = hinge (x = DOOR_B[0]); opens into the room with +rz"""
    w = DOOR_B[1] - DOOR_B[0] - .02; b = MB('bdoor', 95)
    b.box((w, .045, 2.06), (w / 2, 0, 1.05), WD, bev=.006, guard=False)
    for zz in (.55, 1.5): b.box((w * .7, .012, .7), (w / 2, .028, zz), WD, bev=.012, guard=False)
    b.ball(.03, (w - .1, .05, 1.0), mat('hr_brass3', 'metal', hexc('#b8944a'), .3, metal=.95), seg=12, rings=8); return b.obj(c)


def _calendar(c, marks=6):
    b = MB('calendar', 96); b.box((.34, .004, .46), (0, 0, 0), mat('hr_calp', None, hexc('#f4f0e6'), .85), bev=0, guard=False)
    b.box((.34, .006, .1), (0, -.002, .18), mat('hr_calh', None, hexc('#7a1a1a'), .6), bev=0, guard=False)
    grid = mat('hr_calg', None, hexc('#b8b0a0'), .7)
    for k in range(6): b.box((.3, .006, .003), (0, -.003, .1 - k * .055), grid, bev=0, guard=False)
    for k in range(8): b.box((.003, .006, .28), (-.15 + k * .043, -.003, -.04), grid, bev=0, guard=False)
    o = b.obj(c); text('DECEMBER', (0, -.006, .17), (pi / 2, 0, 0), .03, mat('hr_calt', None, (1, 1, 1), .5), c, .001, parent=o)
    for k in range(marks): text('X', (-.128 + (k % 7) * .043, -.006, .045 - (k // 7) * .055), (pi / 2, 0, 0), .04, mat('hr_calx', None, (.75, .05, .05), .5), c, .001, parent=o)
    return o


def _flashlight(c):
    b = MB('flash', 97); b.cyl(.018, .16, (0, 0, 0), mat('hr_flb', None, hexc('#1a1a1a'), .4), rot=(pi / 2, 0, 0), seg=12)
    b.cyl(.026, .04, (0, -.095, 0), mat('hr_flh', None, hexc('#2a2a2a'), .3, metal=.6), rot=(pi / 2, 0, 0), seg=14)
    b.cyl(.022, .004, (0, -.117, 0), mat('hr_fll', None, (1, 1, .9), .2, emit=(1, .95, .8), es=8), rot=(pi / 2, 0, 0), seg=14)
    o = b.obj(c); sp = city.spot(c, (0, 0, 0), (0, -1, 0), 0, (1, .92, .78), ang=.5, r=.02); sp.parent = o; sp.location = (0, -.12, 0)
    sp.rotation_euler = (pi / 2, 0, 0); return o, sp


def _props(F, S):
    c = S.c; _wt = (A.tex_id('fine', 'wood') or A.tex_id('wood') or [None])[0]
    WD = A.pbr(_wt, 1.0, (.78, .64, .52)) if _wt else mat('wardw', 'wood', hexc('#5a4030'), .55)
    S.ck = {t: F.prop(_clock(c, 'clk' + t.replace(':', ''), t)) for t in ('3:05', '3:06', '3:07', '3:08')}
    S.ckh = F.prop(_clock(c, 'clkh', '3:07'))
    S.note = F.prop(_paper(c, 'note', ('NEVER', 'OPEN', 'THE DOOR')))
    S.note2 = F.prop(_paper(c, 'note2', ("DON'T", 'TRUST MY', 'VOICE', 'TONIGHT'), .2, .26, '#1a1a40', .036))
    S.torn = F.prop(_paper(c, 'torn', ('IT KNOCKS FOR', '7 NIGHTS.', 'ON THE 7TH IT', "DOESN'T NEED", 'YOU TO OPEN'), .24, .3, '#1a1a1a', .03, torn=True))
    S.ward = F.prop(_wardrobe(c, WD)); S.leaf = F.prop(_leaf(c, WD)); S.eyes = F.prop(_eyes(c))
    S.bdoor = _bdoor(c, WD); S.bdoor.location = (S.OR + DOOR_B[0] + .01, -2.03, .02)
    S.cal = F.prop(_calendar(c, 6)); fo, sp = _flashlight(c); S.flash = F.prop(fo); S.flashlight = sp
    S.shadow = F.prop(MB('shadow_occ', 98).box((.5, .25, 1.7), (0, 0, .85), mat('hr_occ', None, (0, 0, 0), 1), bev=.05, guard=False).obj(c) if False else _occ(c))
    for p in list(S.ck.values()) + [S.ckh, S.note, S.note2, S.torn, S.ward, S.leaf, S.eyes, S.cal, S.flash, S.shadow]: p.at(0, (0, 0, -300))
    OR, OH = S.OR, S.OH
    S.ward.at(0, (OR + WX, WY, 0)); S.ward.on(0, 999)
    S.leaf.at(0, (OR + WX - .6, WY - .31, .06)); S.leaf.on(0, 999)
    S.ckh.at(0, (OH + HX, HY + .15, S.HZ + .002), (0, 0, pi / 2 + .25)); S.ckh.on(0, 999)
    S.cal.at(0, (OR + .3, -1.993, 1.5), (0, 0, pi)); S.cal.on(0, 999)
    S.LEAF_A = []          # (t, angle) keys for the wardrobe leaf; knock rattles added via S.KN
    S.KN = []


def _occ(c):
    b = MB('shadow_occ', 98); b.box((.45, .25, 1.75), (0, 0, .95), mat('hr_occ', None, (0, 0, 0), 1), bev=.08, guard=False); o = b.obj(c)
    o.visible_camera = False; return o


def clock_show(F, S, seq):
    """seq = [(t0, '3:06'), (t1, '3:07'), ...] on the nightstand"""
    for k, (t, s) in enumerate(seq):
        t1 = seq[k + 1][0] if k + 1 < len(seq) else 999
        p = S.ck[s]; p.at(0, (S.OR + NX, NY, S.NZ + .002), (0, 0, .6)); p.on(t, t1)


def leaf_anim(F, S):
    """S.LEAF_A = [(t, angle)] smooth (smootherstep between keys) + S.KN knock rattles"""
    keys = sorted(S.LEAF_A) or [(0, 0.0)]
    def ang(t):
        if t <= keys[0][0]: return keys[0][1]
        for (t0, a0), (t1, a1) in zip(keys, keys[1:]):
            if t0 <= t <= t1: u = (t - t0) / max(1e-3, t1 - t0); u = u * u * u * (u * (u * 6 - 15) + 10); return a0 + (a1 - a0) * u
        return keys[-1][1]
    def fn(t, st):
        a = ang(t)
        for k in S.KN:
            if 0 <= t - k < .25: a += .012 * math.sin((t - k) * 90) * math.exp(-(t - k) * 14)
        return (Vector((S.OR + WX - .6, WY - .31, .06)), Euler((0, 0, a)).to_quaternion(), 1.0)
    S.leaf.fn(0, fn)


def bdoor_keys(F, S, keys):
    F.kf(S.bdoor, 'rotation_euler', [(t, a) for t, a in keys], idx=2)


# ------------------------------------------------------------------ lights
def _lights(F, S):
    RM, HL = S.RM, S.HL; c = S.c
    S.red = city.point(c, (S.OR + NX, NY - .25, S.NZ + .1), 0, (1, .08, .05), .04, False); S.red.data['fog'] = 1
    S.redh = city.point(c, (S.OH + HX + .2, HY + .15, S.HZ + .1), 0, (1, .08, .05), .04, False)


def mode(F, S, t, where, how='night'):
    """light rig for a time range start: where = 'room' | 'hall'; how = 'night' | 'day' | 'flash' | 'lamp'"""
    RM, HL = S.RM, S.HL; room = where == 'room'
    D = dict(night=dict(moon=4200, fill=14, under=8, fairy=6, nl=4, red=9, hmoon=160, hfill=14, hlamp=0, hnight=3, redh=18),
             lamp=dict(moon=4200, fill=14, under=8, fairy=6, nl=4, red=9, hmoon=160, hfill=14, hlamp=40, hnight=3, redh=18),
             day=dict(moon=9000, fill=60, under=0, fairy=0, nl=0, red=4, hmoon=1500, hfill=250, hlamp=0, hnight=0, redh=6),
             flash=dict(moon=2600, fill=8, under=6, fairy=4, nl=3, red=9, hmoon=160, hfill=14, hlamp=0, hnight=3, redh=18))[how]
    if S.day and how == 'day':
        F.kf(RM.moon.data, 'color', [(t, v) for v in [(1, .93, .8)]], const=True) if False else None
    for ob, k in ((RM.moon, 'moon'), (RM.fill, 'fill'), (RM.under, 'under'), (RM.fairy, 'fairy'), (RM.night, 'nl'), (S.red, 'red'),
                  (HL.moon, 'hmoon'), (HL.fill, 'hfill'), (HL.lamp, 'hlamp'), (HL.night, 'hnight'), (S.redh, 'redh')):
        if (k.startswith('h') or k == 'redh') == room: continue
        F.kf(ob.data, 'energy', [(t, D[k])], const=True)


def day_colors(S):
    S.RM.moon.data.color = (1, .93, .8); S.HL.moon.data.color = (1, .95, .85); S.RM.fill.data.color = (1, .96, .9); S.HL.fill.data.color = (1, .96, .9)


# ------------------------------------------------------------------ camera presets (relative x, absolute y/z)
def CAM(B, S, name, **k):
    eli, mom = S.eli, S.mom; P = dict(
        room_wide=((1.35, -1.55, 1.75), (-.3, 1.0, .9), dict(lens=24, mv='creep', slide=.25)),
        to_ward=((1.3, -1.55, 1.6), (.05, 1.2, 1.05), dict(lens=26, mv='push', amt=.2)),
        eli_ms=((.6, -.45, 1.3), eli, dict(lens=35, mv='push', amt=.15)),
        eli_cu=((.3, -.2, 1.15), eli, dict(lens=45, mv='push', amt=.08)),
        cold=((WX + .4, WY - 1.15, 1.5), (WX - .05, WY - .2, 1.5), dict(lens=40, mv='push', amt=.12)),
        room_wide2=((.15, -1.25, 1.7), (-.6, 1.0, .9), dict(lens=24, mv='push', amt=.1)),
        clock=((-.05, .85, 1.0), (NX, NY, S.NZ + .06), dict(lens=45, mv='push', amt=.12, fstop=2.8)),
        ward_cu=((WX + .55, WY - 1.65, 1.5), (WX - .14, WY - .26, 1.55), dict(lens=35, mv='push', amt=.3)),
        ward_note=((WX - .15, WY - 1.05, 1.42), (WX - .3, WY - .33, 1.32), dict(lens=40, mv='push', amt=.15)),
        door_room=((-.3, .25, 1.25), (1.2, -2.0, 1.05), dict(lens=30, mv='push', amt=.15)),
        door_gap=((1.05, -1.15, .3), (1.2, -1.98, .06), dict(lens=32, mv='push', amt=.12)),
        ots_door=((-1.05, 1.1, 1.18), (1.2, -2.0, 1.15), dict(lens=28, mv='drift')),
        calendar=((.3, -1.15, 1.45), (.3, -1.99, 1.47), dict(lens=40, mv='push', amt=.15)),
        hall_wide=((.1, -3.0, 1.5), (0, 2.0, 1.2), dict(lens=30, mv='push', amt=.3)),
        door_note=((.05, .9, 1.52), (0, 1.95, 1.5), dict(lens=40, mv='push', amt=.3)),
        door_far=((.1, -.6, 1.55), (0, 1.95, 1.35), dict(lens=30, mv='push', amt=.2)),
        chain=((.5, 1.25, 1.48), (.3, 1.97, 1.42), dict(lens=50, mv='push', amt=.15, fstop=2.8)),
        clockh=((-.8, .35, 1.25), (HX, HY + .15, S.HZ + .06), dict(lens=45, mv='push', amt=.12, fstop=2.8)),
        mom_ms=((.7, -.6, 1.6), mom, dict(lens=40, mv='drift')),
        mom_back=((.35, -2.4, 1.5), mom, dict(lens=35, mv='push', amt=.2)),
        hall_eli=((-.7, .3, 1.35), eli, dict(lens=35, mv='drift')),
        trash=((.75, -1.15, .95), (1.25, -1.75, .3), dict(lens=40, mv='push', amt=.15)),
        torn=((1.0, -1.3, .8), (1.0, -1.62, .02), dict(lens=40, mv='push', amt=.12)),
        ots_mom=((.75, -2.1, 1.35), mom, dict(lens=40, mv='drift')),
        mom_room=((-.2, .0, 1.5), mom, dict(lens=45, mv='push', amt=.12)),
    )[name]
    pos, tg, kw = P; kw = dict(kw); kw.update(k); kw.setdefault('w', 1.0); kw.setdefault('collide', False)
    home = 'hall' if name in HALL else 'room'; dx = O['hroom' if home == 'room' else 'hhall'] - B.o
    pos = (pos[0] + dx, pos[1], pos[2])
    if isinstance(tg, tuple) and not isinstance(tg[0], Rig): tg = (tg[0] + dx, tg[1], tg[2])
    return B.cp(pos, tg, nofix=1, **kw)


HALL = ('hall_wide', 'door_note', 'door_far', 'chain', 'clockh', 'mom_ms', 'mom_back', 'hall_eli', 'trash', 'torn', 'ots_mom')


# ================================================================== SEASON 2 extras
FD_BIG = False               # big glass pane in the front door (see who is outside)
FD_HINGE = (-.5, 2.0)        # hall front door hinge (relative x, y); leaf spans x -.5 .. +.5, opens inward (negative rz)


def _front_door(c):
    _w = (A.tex_id('fine', 'wood') or A.tex_id('wood') or [None])[0]
    dw = A.pbr(_w, 1.6, (.62, .48, .38), 1.1, normal=False) if _w else mat('fdw', 'wood', hexc('#4a3020'))
    W_ = .98; b = MB('fdoor', 99)
    if FD_BIG:                                                   # slab with a 0.7 x 0.8 m opening for the glass
        b.box((W_, .09, 1.05), (W_ / 2, .03, .525), dw, bev=.008, guard=False); b.box((W_, .09, .27), (W_ / 2, .03, 1.985), dw, bev=.008, guard=False)
        for xx in (.07, W_ - .07): b.box((.14, .09, .8), (xx, .03, 1.45), dw, bev=.006, guard=False)
    else: b.box((W_, .09, 2.12), (W_ / 2, .03, 1.06), dw, bev=.008, guard=False)
    for (px, pz, ph) in (((-.2, .45, .65), (.2, .45, .65)) if FD_BIG else ((-.2, .45, .65), (.2, .45, .65), (-.2, 1.2, .6), (.2, 1.2, .6))): b.box((.3, .02, ph), (W_ / 2 + px, -.025, pz), dw, bev=.02, guard=False)
    for zz in ((1.04, 1.86) if FD_BIG else (1.66, 1.98)): b.box((.74, .03, .03), (W_ / 2, -.03, zz), dw, bev=.006, guard=False)
    if FD_BIG:
        for xx in (-.37, .37): b.box((.03, .03, .85), (W_ / 2 + xx, -.03, 1.45), dw, bev=.006, guard=False)
        b.box((.02, .03, .82), (W_ / 2, -.032, 1.45), dw, bev=.004, guard=False); b.box((.72, .03, .02), (W_ / 2, -.032, 1.45), dw, bev=.004, guard=False)
    brass = mat('hr_brass', 'metal', hexc('#b8944a'), .3, metal=.95)
    b.ball(.032, (W_ / 2 + .38, -.08, 1.0), brass, seg=14, rings=10); b.box((.05, .02, .16), (W_ / 2 + .38, -.035, 1.0), brass, bev=.008, guard=False)
    b.cyl(.022, .03, (W_ / 2 + .38, -.04, 1.22), brass, rot=(pi / 2, 0, 0), seg=12); b.cyl(.012, .02, (W_ / 2, -.03, 1.55), brass, rot=(pi / 2, 0, 0), seg=10)
    for k in range(9): b.ball(.008, (W_ / 2 + .22 + k * .016, -.05, 1.42 - .04 * math.sin(k / 8 * pi)), brass, seg=6, rings=4)
    o = b.obj(c)
    g = MB('fdoor_glass', 100); g.box((.7, .015, .8), (W_ / 2, -.02, 1.45), HS.glassm(), bev=0, guard=False) if FD_BIG else g.box((.7, .015, .32), (W_ / 2, -.02, 1.82), HS.glassm(), bev=0, guard=False); go = g.obj(c); go.visible_shadow = False; go.parent = o
    return o


def _porch(F, S):
    c = S.c; o = S.OH; YB = 2.0; tx = HS.T()
    b = MB('porch', 101); conc = A.pbr((A.tex_id('concrete') or [None])[0], 2.0) if A.tex_id('concrete') else mat('pc', 'plaster', (.5, .5, .5))
    brick = A.pbr((A.tex_id('brick') or [None])[0], 1.5) if A.tex_id('brick') else tx['wall2']
    b.box((3.6, 2.6, .12), (o, YB + 1.45, -.06), conc, bev=.01, guard=False)
    b.box((3.6, .4, .3), (o, YB + 2.9, -.17), conc, bev=.01, guard=False)
    b.box((3.6, .1, 2.8), (o - 1.4 if False else o, YB + .21, 1.4), brick, bev=0, guard=False) if False else None
    for x0, x1 in ((-1.8, -.6), (.6, 1.8)): b.box((x1 - x0, .1, 2.8), (o + (x0 + x1) / 2, YB + .21, 1.4), brick, bev=0, guard=False)
    b.box((1.2, .1, .6), (o, YB + .21, 2.5), brick, bev=0, guard=False)
    b.box((3.8, 2.4, .1), (o, YB + 1.35, 2.75), tx['woodp'], bev=.01, guard=False)
    for x in (-1.6, 1.6):
        b.box((.12, .12, 2.7), (o + x, YB + 2.5, 1.35), tx['woodp'], bev=.01, guard=False)
        b.box((.06, 2.2, .06), (o + x, YB + 1.4, .9), tx['woodp'], bev=.008, guard=False)
        for k in range(8): b.box((.04, .04, .85), (o + x, YB + .45 + k * .28, .45), tx['woodp'], bev=.005, guard=False)
    lamp = mat('hr_porchl', None, (1, .85, .6), .3, emit=(1, .78, .5), es=6); b.box((.16, .12, .26), (o + .75, YB + .3, 1.95), tx['metal'], bev=.02, guard=False); b.box((.12, .1, .18), (o + .75, YB + .32, 1.95), lamp, bev=.01, guard=False)
    b.obj(c)
    S.porchl = city.point(c, (o + .75, YB + .5, 1.95), 0, (1, .78, .5), .1, True); S.porchl.data['fog'] = 1
    for k, (x, y) in enumerate(((-1.2, YB + 1.0), (1.25, YB + 1.1), (-1.3, YB + 2.2))):
        HS.put(c, [('bush',), ('shrub',), ('plant',)], (o + x, y, 0), k * 1.3, fit=('h', .9), outdoor=True)
    HS.put(c, [('tree',)], (o - 3.5, YB + 6.0, 0), .5, fit=('h', 6), outdoor=True)
    # rain: two stacked streak fields falling 4 m every .45 s (cyclic)
    r = random.Random(5); me = bpy.data.meshes.new('rain'); V = []; Fc = []
    for k in range(900):
        x, y, z = r.uniform(-1.9, 1.9), r.uniform(.4, 4.0), r.uniform(0, 8); L_ = r.uniform(.12, .25); w = .0018; i = len(V)
        V += [(x - w, y, z), (x + w, y, z), (x + w, y, z + L_), (x - w, y, z + L_)]; Fc.append((i, i + 1, i + 2, i + 3))
    me.from_pydata(V, [], Fc); rm = bpy.data.materials.new('hr_rain'); rm.use_nodes = True; bs = rm.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (.75, .8, .9, 1); bs.inputs['Roughness'].default_value = .1; bs.inputs['Alpha'].default_value = .35
    try: rm.surface_render_method = 'BLENDED'
    except Exception: pass
    me.materials.append(rm); ro = bpy.data.objects.new('rain', me); c.objects.link(ro); ro.location = (o, YB, 0); ro.visible_shadow = False
    F.kf(ro, 'location', [(0, 0.0), (.45, -4.0)], idx=2)
    try:
        fc = ro.animation_data.action.fcurve_ensure_for_datablock(ro, 'location', index=2); fc.modifiers.new('CYCLES')
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    except Exception as e: print('rain cycle', e)


def _phone(c):
    b = MB('phone', 102); b.box((.075, .155, .009), (0, 0, 0), mat('hr_phb', None, hexc('#151517'), .25, metal=.3), bev=.008, guard=False)
    b.box((.014, .03, .004), (-.022, .055, -.006), mat('hr_phc', None, hexc('#0a0a0a'), .1), bev=.003, guard=False)
    o = b.obj(c)
    sc_ = MB('phone_scr', 103); scm = mat('hr_phs', None, (.05, .07, .1), .1, emit=(.55, .7, 1.0), es=.0); sc_.box((.068, .145, .001), (0, 0, .0047), scm, bev=0, guard=False); so = sc_.obj(c); so.parent = o
    t = mat('hr_pht', None, (1, 1, 1), .4, emit=(1, 1, 1), es=1.5); red = mat('hr_phr', None, (1, .2, .2), .4, emit=(1, .2, .2), es=1.5)
    for s_, y, sz, m in (('VOICE MEMO', .05, .008, t), ('03:07 AM', .033, .011, red), ('2 YEARS AGO', .018, .006, t)):
        text(s_, (0, y, .0055), (0, 0, 0), sz, m, c, .0004, parent=o)
    for k in range(18):
        h = .004 + .014 * abs(math.sin(k * 1.7) * math.cos(k * .6)); bb = MB('phw%d' % k, 104); bb.box((.0022, h, .0008), (-.026 + k * .0031, -.02, .0052), t, bev=0, guard=False); bo = bb.obj(c); bo.parent = o
    return o, scm


def _footprints(c, name, pts):
    m = bpy.data.materials.new('hr_wet'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (.05, .045, .04, 1); bs.inputs['Roughness'].default_value = .04; bs.inputs['Alpha'].default_value = .75
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    b = MB(name, 105)
    for k, (x, y, yaw) in enumerate(pts):
        side = -1 if k % 2 else 1; dx, dy = math.cos(yaw) * .09 * side, -math.sin(yaw) * .09 * side
        b.cyl(.055, .002, (x + dx, y + dy, .003), m, seg=14)
        o_ = b.obj(c) if False else None
    o = b.obj(c)
    for p in o.data.vertices: pass
    return o


def footprint_path(c, name, pts, start_zero=True):
    """elongated (inhuman) bare footprints: pts = [(x, y, yaw)] absolute; returns object"""
    m = bpy.data.materials.get('hr_wet')
    if m is None:
        m = bpy.data.materials.new('hr_wet'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value = (.01, .008, .006, 1); bs.inputs['Roughness'].default_value = .12; bs.inputs['Alpha'].default_value = .72
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    b = MB(name, 105)
    for k, (x, y, yaw) in enumerate(pts):
        side = -1 if k % 2 else 1; ox, oy = math.cos(yaw) * .09 * side, math.sin(yaw) * .09 * side
        try: zz = A.surface_z(x + ox, y + oy, z0=.12) + .003
        except Exception: zz = .004
        zz = zz if 0 < zz < .1 else .004
        cx, cy, px, py = math.cos(yaw), math.sin(yaw), -math.sin(yaw), math.cos(yaw)
        def at(f, s_): return (x + ox + cx * f + px * s_, y + oy + cy * f + py * s_, zz)
        b.box((.075, .1, .003), at(-.13, 0), m, rot=(0, 0, yaw - pi / 2), bev=.036, guard=False)                    # heel
        b.box((.035, .14, .003), at(-.02, -.03 * side), m, rot=(0, 0, yaw - pi / 2), bev=.016, guard=False)       # outer arch
        b.box((.095, .1, .003), at(.1, .005 * side), m, rot=(0, 0, yaw - pi / 2), bev=.045, guard=False)          # ball
        for t_ in range(5): b.box((.022 - .002 * t_, .03 - .003 * t_, .003), at(.2 - .012 * t_, (.036 - .019 * t_) * side), m, rot=(0, 0, yaw - pi / 2), bev=.01, guard=False)   # long toes
    return b.obj(c)


def stage_s2(F, S):
    """season-2 additions: hinged front door (+note follows it), porch with rain, phone, footprints, tape, boots in the closet"""
    c = S.c; OH, OR = S.OH, S.OR
    for n in ('hr_door', 'hr_glass_d'):
        ob = bpy.data.objects.get(n)
        if ob: bpy.data.objects.remove(ob, do_unlink=True)
    S.fdoor = F.prop(_front_door(c)); S.FD_A = [(0, 0.0)]
    def fd_ang(t):
        keys = sorted(S.FD_A)
        if t <= keys[0][0]: return keys[0][1]
        for (t0, a0), (t1, a1) in zip(keys, keys[1:]):
            if t0 <= t <= t1: u = (t - t0) / max(1e-3, t1 - t0); u = u * u * (3 - 2 * u); return a0 + (a1 - a0) * u
        return keys[-1][1]
    S.fd_ang = fd_ang
    hx, hy = OH + FD_HINGE[0], FD_HINGE[1]
    S.fdoor.fn(0, lambda t, st: (Vector((hx, hy, 0)), Euler((0, 0, fd_ang(t))).to_quaternion(), 1.0))
    def note_fn(t, st):
        a = fd_ang(t); lx, ly = .49, -.045
        return (Vector((hx + lx * math.cos(a) - ly * math.sin(a), hy + lx * math.sin(a) + ly * math.cos(a), 1.5)), Euler((0, 0, a)).to_quaternion(), 1.0)
    S.note_fn = note_fn
    _porch(F, S)
    po, S.phone_scr = _phone(c); S.phone = F.prop(po); S.phone.at(0, (0, 0, -300))
    S.mnote = F.prop(_paper(c, 'mnote', ('3:07',), .12, .09, '#1a1a40', .045)); S.mnote.at(0, (0, 0, -300))
    S.tape = []
    tm = mat('hr_tape', None, hexc('#d8cfa8'), .45)
    for k, (x, z, w_, h_, rz) in enumerate(((-.6, 1.06, .05, 2.0, 0), (0, 1.06, .05, 2.0, 0), (-.3, 2.06, .62, .05, 0), (-.3, .1, .62, .05, 0),
                                            (-.3, 1.5, .7, .05, .5), (-.3, 1.5, .7, .05, -.5), (-.3, .7, .7, .05, .45), (-.3, .7, .7, .05, -.45))):
        tb = MB('tape%d' % k, 106); tb.box((w_, .004, h_), (0, 0, 0), tm, rot=(0, rz, 0), bev=0, guard=False); p = F.prop(tb.obj(c)); p.at(0, (OR + WX + x, WY - .345, z)); S.tape.append(p)
    try:
        S.boots = []
        for k, x in enumerate((-.32, -.12)):
            ob = HS.put(c, [('boot',), ('shoe',), ('sneaker',)], (OR + WX + x, WY - .05, .05), .2 * k, fit=('d', .3), outdoor=True); S.boots.append(ob)
    except Exception as e: print('boots', e)
    for p in S.tape: p.on(999, 1000)


def mode_dark(F, S, t, where):
    RM, HL = S.RM, S.HL
    if where == 'room':
        for ob, e in ((RM.moon, 900), (RM.fill, 2), (RM.under, 0), (RM.fairy, 0), (RM.night, 0), (S.red, 9)): F.kf(ob.data, 'energy', [(t, e)], const=True)
    else:
        for ob, e in ((HL.moon, 40), (HL.fill, 3), (HL.lamp, 0), (HL.night, 0), (S.redh, 18)): F.kf(ob.data, 'energy', [(t, e)], const=True)


def porch_flicker(F, S, t0, t1, base=60):
    r = random.Random(9); ks = [(t0, base)]; t = t0
    while t < t1: t += r.uniform(.05, .4); ks.append((t, base * (r.choice((1, 1, 1, .2, .05)))))
    F.kf(S.porchl.data, 'energy', ks, const=True)
