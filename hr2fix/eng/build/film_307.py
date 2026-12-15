# "3:07" season 1 – one script builds any part:  python film_307.py h307a   (or blender -b -P film_307.py -- h307a)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
KEY = (sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else sys.argv[-1])
from s307 import *
DAY = KEY == 'h307c'
F, S = stage(KEY, day=DAY)
if DAY: day_colors(S)
L = S.L; S_, E_ = S.S_, S.E_; eli, mom = S.eli, S.mom; OR, OH = S.OR, S.OH; EZ = S.EZ
END = F.END


def R(i): return F.B(i, 'hroom', 'hroom')
def H(i): return F.B(i, 'hhall', 'hhall')
def sit(B, ex='scared', look=None, u=0):
    B.p(eli, EX, EY, (1.0, .7, 1.0), 'sit', ex, z=EZ, u=u)
    if look is not None: B.look(eli, look, u, 1)
    return B
WARD_LOOK = (WX - .1, WY - .3, 1.4); DOOR_LOOK = (1.2, -2.0, 1.2); CLK_LOOK = (NX, NY, .7)


# ============================================================================ PART 1 – THE KNOCK
def part_a():
    mode(F, S, 0, 'room', 'night'); mode(F, S, 0, 'hall', 'night')
    clock_show(F, S, [(0, '3:07'), (1.25, '3:06'), (E_(4) + .2, '3:07')])
    S.eyes.at(0, (OR + WX - .05, WY - .2, 1.5)); S.eyes.on(0, 1.15); S.eyes.on(S_(9), S_(10) + .4)
    S.LEAF_A = [(0, -.5), (1.15, -.5), (1.2, 0), (S_(8), 0), (S_(8) + 1.6, -.24), (S_(10) + .6, -.24), (S_(10) + 1.6, 0)]
    S.KN = [E_(5) + .12, E_(5) + .42, E_(5) + .72]; leaf_anim(F, S)
    S.note.at(0, (OH + .0, 1.955, 1.5)); S.note.on(0, 999)
    S.note2.at(0, (OR + WX - .3, WY - .345, 1.3)); S.note2.on(S_(11) - .3, 999)
    S.shadow.at(0, (OR + 1.2, -2.5, 0)); S.shadow.on(S_(14), 999)
    B = H(0); B.sfx(.66, 'knockfar', .7).sfx(.74, 'knockfar', .6).sfx(.82, 'knockfar', .7)
    B.cams(CAM(B, S, 'cold', w=.5), CAM(B, S, 'hall_wide', w=1.3))
    B = H(1); B.p(mom, -.55, .5, (.7, -.6, 1.6), 'shush', 'worried'); B.look(mom, (.7, -.6, 1.6), 0, 1)
    B.cams(CAM(B, S, 'mom_ms'), CAM(B, S, 'door_note', w=.9))
    B = H(2); B.cams(CAM(B, S, 'door_note', lens=55, amt=.15), CAM(B, S, 'clockh', w=.8))
    B = R(3); sit(B, 'tired', DOOR_LOOK); B.sfx(.62, 'knockfar', .4).sfx(.7, 'knockfar', .35).sfx(.78, 'knockfar', .4)
    B.cams(CAM(B, S, 'room_wide'), CAM(B, S, 'eli_ms', w=.9))
    B = R(4); sit(B, 'worried'); B.look(eli, CLK_LOOK, 0, .6); B.look(eli, (1.0, 0, 1.2), .6, 1)
    B.cams(CAM(B, S, 'clock', w=.9), CAM(B, S, 'room_wide', w=1.2, slide=.2))
    B = R(5); sit(B, 'scared', WARD_LOOK); B.cams(CAM(B, S, 'eli_cu', lens=55))
    B = R(6); sit(B, 'scared', WARD_LOOK); B.cams(CAM(B, S, 'to_ward', w=.9), CAM(B, S, 'ward_cu', w=1.0, amt=.2))
    B = R(7); sit(B, 'worried', WARD_LOOK); B.cams(CAM(B, S, 'eli_ms'))
    B = R(8); sit(B, 'scared', WARD_LOOK); B.sfx(.35, 'creak', .8); B.cams(CAM(B, S, 'ward_cu', amt=.15))
    B = R(9); sit(B, 'shock', WARD_LOOK); B.sfx(.0, 'stab', 1.0); B.cams(CAM(B, S, 'ward_cu', lens=45, amt=.25), CAM(B, S, 'eli_cu', w=.8, lens=60))
    B = R(10); sit(B, 'scared', (EX + .2, EY - .3, .4)); B.cams(CAM(B, S, 'eli_ms', amt=.1), CAM(B, S, 'clock', w=.7))
    B = R(11); sit(B, 'worried', WARD_LOOK); B.cams(CAM(B, S, 'to_ward'))
    B = R(12); sit(B, 'worried', WARD_LOOK); B.cams(CAM(B, S, 'ward_note'))
    B = R(13); sit(B, 'scared', WARD_LOOK); B.cams(CAM(B, S, 'ward_note', lens=60, amt=.2))
    B = R(14); sit(B, 'scared', DOOR_LOOK); B.sfx(.2, 'steps', .6); B.cams(CAM(B, S, 'door_room'), CAM(B, S, 'door_gap', w=.9))
    B = R(15); sit(B, 'shock', DOOR_LOOK); B.cams(CAM(B, S, 'door_gap', amt=.2), CAM(B, S, 'ots_door', w=1.3))
    S.shadow.fn(S_(14), lambda t, st: (Vector((OR + 1.2 + .15 * math.sin(t * .9), -2.45, 0)), Euler((0, 0, 0)).to_quaternion(), 1.0))


# ============================================================================ PART 2 – TWO VOICES
def part_b():
    mode(F, S, 0, 'room', 'night'); mode(F, S, 0, 'hall', 'night')
    clock_show(F, S, [(0, '3:07')])
    S.note2.at(0, (OR + WX - .3, WY - .345, 1.3)); S.note2.on(0, 999)
    S.note.at(0, (OH + .0, 1.955, 1.5)); S.note.on(0, 999)
    S.LEAF_A = [(0, 0)]; leaf_anim(F, S)
    S.shadow.at(0, (OR + 1.2, -2.5, 0)); S.shadow.on(0, S_(9) + 1.5)
    S.shadow.fn(0, lambda t, st: (Vector((OR + 1.2 + (.12 * math.sin(t * .8) if t < S_(9) else min(1.8, (t - S_(9)) * 1.2)), -2.45, 0)), Euler((0, 0, 0)).to_quaternion(), 1.0))
    bdoor_keys(F, S, [(0, 0), (S_(10) + .3, 0), (S_(10) + 1.6, .9)])
    B = R(0); sit(B, 'scared', DOOR_LOOK); B.cams(CAM(B, S, 'door_gap', w=.6), CAM(B, S, 'ward_note', w=1.0), CAM(B, S, 'eli_cu', w=.9))
    B = R(1); sit(B, 'scared', DOOR_LOOK); B.cams(CAM(B, S, 'door_room', amt=.2))
    B = R(2); sit(B, 'scared', DOOR_LOOK); B.cams(CAM(B, S, 'eli_cu', lens=55))
    B = R(3); sit(B, 'scared', DOOR_LOOK); B.cams(CAM(B, S, 'door_gap', amt=.2))
    B = R(4); sit(B, 'worried', DOOR_LOOK); B.cams(CAM(B, S, 'ots_door'))
    B = R(5); sit(B, 'shock', DOOR_LOOK); B.cams(CAM(B, S, 'eli_ms', amt=.2))
    B = R(6); sit(B, 'scared', DOOR_LOOK); B.cams(CAM(B, S, 'room_wide'))
    B = R(7); sit(B, 'scared', DOOR_LOOK); B.cams(CAM(B, S, 'door_gap', lens=40))
    B = R(8); sit(B, 'shock', DOOR_LOOK); B.sfx(.15, 'knock', .9).sfx(.45, 'knock', .9).sfx(.75, 'knock', .9); B.cams(CAM(B, S, 'door_room', amt=.1))
    B = R(9); sit(B, 'scared', DOOR_LOOK); B.sfx(.1, 'steps', .7); B.cams(CAM(B, S, 'door_gap', amt=.1), CAM(B, S, 'eli_cu', w=.8))
    B = R(10); B.p(eli, EX, EY, DOOR_LOOK, 'sit', 'worried', z=EZ, u=0, u1=.4); B.sfx(.3, 'creak', .6)
    B.cams(CAM(B, S, 'door_room', w=.8), CAM(B, S, 'hall_wide', w=1.0, amt=.15))
    B = H(11); B.p(mom, 0, .9, (0, 2.0, 1.2), None, 'worried'); B.cams(CAM(B, S, 'mom_back'))
    B = H(12); B.p(mom, 0, .9, (.4, -2.0, 1.3), 'shush', 'scared'); B.look(mom, (.4, -2.0, 1.3), 0, 1); B.cams(CAM(B, S, 'mom_ms', lens=45))
    B = H(13); B.p(mom, 0, .9, (.4, -2.0, 1.3), None, 'scared'); B.cams(CAM(B, S, 'mom_back', lens=45, amt=.1), CAM(B, S, 'chain', w=.9))
    ch = city.point(S.c, (OH + .45, 1.45, 1.75), 0, (.62, .72, 1.0), .15, True); F.kf(ch.data, 'energy', [(0, 0), (S_(13) - .2, 35)], const=True)   # moonlight on the chain, readable on phones
    B = H(14); B.sfx(.0, 'stab', .9); B.cams(CAM(B, S, 'chain', lens=60, amt=.25), CAM(B, S, 'hall_wide', w=.9, amt=.1))


# ============================================================================ PART 3 – SEVEN NIGHTS (day)
def part_c():
    mode(F, S, 0, 'room', 'day'); mode(F, S, 0, 'hall', 'day')
    clock_show(F, S, [(0, '3:07')])
    S.ckh.on(0, 999)
    S.torn.at(0, (OH + 1.0, -1.62, .01), (-pi / 2, 0, .4 + pi)); S.torn.on(0, 999)
    S.note.at(0, (OH + .0, 1.955, 1.5)); S.note.on(0, 1.2)                    # cold open: the note is still there in the flash-back
    S.LEAF_A = [(0, 0)]; leaf_anim(F, S)
    try: HS.put(S.c, [('basket',), ('bin',), ('bucket',)], (OH + 1.25, -1.75, 0), 0, fit=('h', .45))
    except Exception as e: print('bin', e)
    B = H(0); B.cams(CAM(B, S, 'chain', w=.6, lens=55), CAM(B, S, 'hall_wide', w=1.2, amt=.15))
    B = H(1); B.p(mom, -.55, .5, (.7, -.6, 1.6), None, 'happy'); B.look(mom, (.7, -.6, 1.6), 0, 1); B.cams(CAM(B, S, 'mom_ms'))
    B = H(2); B.p(mom, -.55, .5, (.7, -.6, 1.6), None, 'happy'); B.look(mom, (.7, -.6, 1.6), 0, 1); B.cams(CAM(B, S, 'mom_ms', lens=50, mv='push', amt=.1))
    B = H(3); B.cams(CAM(B, S, 'door_far'))
    B = H(4); B.cams(CAM(B, S, 'trash', w=.9), CAM(B, S, 'torn', w=1.0))
    B = H(5); B.cams(CAM(B, S, 'torn', lens=55, amt=.2))
    B = R(6); B.p(eli, .3, -1.25, (.3, -2.0, 1.4), None, 'worried'); B.look(eli, (.3, -2.0, 1.45), 0, 1)
    B.cams(CAM(B, S, 'calendar', w=.9), CAM(B, S, 'calendar', lens=60, amt=.2))
    B = H(7); B.p(eli, .5, -1.6, (-.55, .5, 1.5), None, 'worried'); B.p(mom, -.55, .5, (.5, -1.6, 1.2), None, 'happy'); B.look(mom, (.5, -1.6, 1.2), 0, 1); B.look(eli, (-.55, .5, 1.5), 0, 1)
    B.cams(CAM(B, S, 'ots_mom'))
    B = H(8); B.p(eli, .5, -1.6, (-.55, .5, 1.5), None, 'worried'); B.p(mom, -.55, .5, (.5, -1.6, 1.2), None, 'happy'); B.look(mom, (.5, -1.6, 1.2), 0, 1)
    B.cams(CAM(B, S, 'mom_ms', lens=50, mv='push', amt=.12))
    B = H(9); B.p(mom, -.55, .5, (.5, -1.6, 1.2), None, 'happy'); B.look(mom, (.5, -1.6, 1.2), 0, 1); B.cams(CAM(B, S, 'mom_ms', lens=55, mv='push', amt=.12))
    B = H(10); B.sfx(.2, 'clockstop', 1.0); B.cams(CAM(B, S, 'clockh', w=.9), CAM(B, S, 'clock', w=1.0))
    B = R(11); B.sfx(.0, 'stab', .9); B.cams(CAM(B, S, 'clock', lens=60, amt=.25), CAM(B, S, 'room_wide', w=1.0))


# ============================================================================ PART 4 – NIGHT SEVEN
def part_d():
    mode(F, S, 0, 'room', 'flash'); mode(F, S, 0, 'hall', 'night')
    clock_show(F, S, [(0, '3:07'), (1.25, '3:05'), (S_(2) + .9, '3:06'), (S_(3), '3:07'), (S_(14) + .9, '3:08')])
    S.note2.at(0, (OR + WX - .3, WY - .345, 1.3)); S.note2.on(0, 1.2)
    S.LEAF_A = [(0, -1.3), (1.15, -1.3), (1.2, 0), (S_(5) + .2, 0), (S_(5) + 1.4, -1.45)]
    S.KN = [S_(13) + .5, S_(13) + .8]; leaf_anim(F, S)
    S.eyes.at(0, (OR + WX - .3, WY - .1, 1.5)); S.eyes.on(0, 1.15); S.eyes.on(S_(6) + .6, END)
    bdoor_keys(F, S, [(0, 0), (S_(9) + .2, 0), (S_(9) + 2.0, 1.15)])
    S.flash.on(1.2, END); S.flash.hold(1.2, eli, 'handR', (0, -.02, .03), (pi / 2, 0, 0))
    F.kf(S.flashlight.data, 'energy', [(0, 0), (1.2, 60)], const=True)
    B = R(0); sit(B, 'scared', WARD_LOOK, ); B.cams(CAM(B, S, 'cold', w=.5), CAM(B, S, 'calendar', w=1.0), CAM(B, S, 'room_wide', w=1.0))
    B = R(1); sit(B, 'tired', CLK_LOOK); B.cams(CAM(B, S, 'room_wide', slide=.2), CAM(B, S, 'eli_ms', w=.9))
    B = R(2); sit(B, 'worried', CLK_LOOK); B.cams(CAM(B, S, 'clock'))
    B = R(3); sit(B, 'scared', CLK_LOOK); B.cams(CAM(B, S, 'clock', lens=60, amt=.25))
    B = R(4); sit(B, 'worried', WARD_LOOK); B.cams(CAM(B, S, 'eli_cu'))
    B = R(5); sit(B, 'shock', WARD_LOOK); B.sfx(.15, 'creak', 1.0); B.cams(CAM(B, S, 'to_ward', w=.8), CAM(B, S, 'ward_cu', w=1.0, amt=.15))
    B = R(6); sit(B, 'shock', WARD_LOOK); B.cams(CAM(B, S, 'ward_cu', lens=45, amt=.2), CAM(B, S, 'eli_cu', w=.8, lens=60))
    B = R(7); sit(B, 'scared', WARD_LOOK); B.cams(CAM(B, S, 'ward_cu', lens=50, amt=.25))
    B = R(8); sit(B, 'scared', WARD_LOOK); B.cams(CAM(B, S, 'eli_ms', amt=.2))
    B = R(9); sit(B, 'shock', DOOR_LOOK); B.sfx(.25, 'creak', .8); B.cams(CAM(B, S, 'door_room', amt=.15))
    B = R(10); sit(B, 'scared', DOOR_LOOK); B.p(mom, 1.15, -1.55, (EX, EY, 1.0), None, 'happy'); B.look(mom, (EX, EY, 1.0), 0, 1)
    B.cams(CAM(B, S, 'ots_door', lens=35), CAM(B, S, 'mom_room', w=.9))
    B = R(11); sit(B, 'scared', (1.15, -1.55, 1.5)); B.p(mom, 1.15, -1.55, (EX, EY, 1.0), None, 'happy'); B.look(mom, (EX, EY, 1.0), 0, 1)
    B.cams(CAM(B, S, 'mom_room', lens=60, amt=.2))
    B = R(12); sit(B, 'scared', WARD_LOOK); B.p(mom, 1.15, -1.55, (EX, EY, 1.0), None, 'happy'); B.cams(CAM(B, S, 'room_wide2'))
    B = R(13); sit(B, 'shock', WARD_LOOK); B.p(mom, 1.15, -1.55, (EX, EY, 1.0), None, 'happy'); B.cams(CAM(B, S, 'eli_ms', amt=.25), CAM(B, S, 'ward_cu', w=.8))
    B = R(14); sit(B, 'shock', CLK_LOOK); B.sfx(.55, 'stab', 1.0); B.cams(CAM(B, S, 'clock', lens=55, amt=.3))


dict(h307a=part_a, h307b=part_b, h307c=part_c, h307d=part_d)[KEY]()
F.finish(); F.save(.0)
_w = bpy.context.scene.world; _v = _w.node_tree.nodes.get('FILM_FOG') if _w and _w.use_nodes else None
if _v and not DAY:                       # haze only while we are in the moonlit bedroom (hall haze = woven artefact)
    dv = _v.inputs['Density'].default_value; ks = []
    for i, l in enumerate(L):
        sh = [x for x in F.shots if x.get('set')]
    room_t = sorted(set(round(x['f0'] / 24, 2) for x in F.shots if x.get('set') == 'hroom')); hall_t = sorted(set(round(x['f0'] / 24, 2) for x in F.shots if x.get('set') == 'hhall'))
    ev = sorted([(t, dv) for t in room_t] + [(t, 0.0) for t in hall_t])
    if ev: F.kf(_w.node_tree, 'nodes["FILM_FOG"].inputs["Density"].default_value', ev, const=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(F.dir, F.key + '.blend'), compress=True)
import json; json.dump([(x['f0'], x['f1'], x.get('mv'), x.get('set')) for x in F.shots], open(os.path.join(F.dir, 'shots.json'), 'w'))
json.dump(HS.LOG, open(os.path.join(F.dir, 'assets_log.json'), 'w'), indent=0, default=str)
print('SHOTS', len(F.shots), 'END', END)
