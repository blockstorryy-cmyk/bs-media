# HORROR pilot "3:07" v2 – REALISM rebuild: real CC0 library sets (hr_sets), PBR textures, night HDRI, breathing curtains, dust in the beams,
# finer volumetrics, smooth Bezier camera (cine STEP 6). Same voice/timeline as hr1 (/tmp/nt/hr1 -> key 'hr1').
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lh import *
import emo, city
import viral.filmlook as FLK, viral.shots as SHS
import assets as A, hr_sets as HS
CN.enable(); FLK.enable(fog=.012, world=.3, key=10, vend=14.0, vtile='2', vsamp=64)
VI.enable(mood={'hroom': 'horror', 'hhall': 'horror', '*': 'horror'}, target=2.6, maxlen=3.6); olr.frame_guard()
F = FFilm('hr1'); F.build('hhall', 'hroom'); c = F.coll; T = T_()
RM, HL = F.hroom, F.hhall
OR, OH = O['hroom'], O['hhall']
try: F.kf(F.sun.data, 'energy', [(0, 0)], const=True)
except Exception as e: print('sun', e)
A.hdri(bpy.context.scene, 'dikhololo_night', strength=.35, rot=1.2)
L = F.T['lines']; S_ = lambda i: L[i]['start']; E_ = lambda i: L[i]['start'] + L[i]['dur']
# ---------------------------------------------------------------- cast
eli = F.add(anim.human('eli', c, hs='messy', hair='#2a1a12', top='#4a5a7a', kit='pj', bottom='#3a4560', bottex='cloth', skinc='#e6b48e', iris='#3a2a1a', scale=.8, shoe='#8a8f98'))
mom = F.add(anim.human('mom', c, hs='long', hair='#3a2418', top='#7a6a8a', kit='pj', bottom='#5a5068', bottex='cloth', skinc='#e8b896', iris='#3a5a4a', scale=.96, shoe='#5a5050'))
# ---------------------------------------------------------------- props (LED clock, note, wardrobe with opening leaf, eyes)
def clock(name, txt):
    b = MB(name, 90); b.box((.22, .1, .1), (0, 0, .05), mat('clk', None, hexc('#18181b'), .32), bev=.02, guard=False)
    b.box((.17, .01, .06), (0, -.051, .055), mat('clkscr', None, (.02, .0, .0), .15), bev=.004, guard=False); o = b.obj(c)
    text(txt, (0, -.058, .055), (pi / 2, 0, 0), .048, mat('clkred', None, (1, .05, .03), .3, emit=(1, .05, .03), es=3.5), c, .003, parent=o); return o
def note(name):
    pap = mat('hr_note', None, hexc('#f3eee0'), .92)
    b = MB(name, 91); b.box((.21, .004, .28), (0, 0, 0), pap, rot=(0, .05, 0), bev=0, guard=False)
    for sx in (-1, 1): b.box((.06, .006, .022), (sx * .08, -.002, .135), mat('tape', None, hexc('#e8e0c0'), .35, alpha=.7), rot=(0, sx * .5, 0), bev=0, guard=False)
    o = b.obj(c)
    for k, (s, z) in enumerate((('NEVER', .07), ('OPEN', .0), ('THE DOOR', -.07))): text(s, (0, -.004, z), (pi / 2, 0, .0), .05, mat('ink', None, hexc('#6a0a0a'), .6), c, .0015, parent=o)
    return o
_wt = (A.tex_id('fine', 'wood') or A.tex_id('wood') or [None])[0]
WD = A.pbr(_wt, 1.0, (.78, .64, .52)) if _wt else mat('wardw', 'wood', hexc('#5a4030'), .55)
def wardrobe(name):
    b = MB(name, 92); dk = mat('wardin', None, (.004, .004, .005), .9)
    for (sz, lc, m) in (((1.2, .04, 2.15), (0, .29, 1.075), WD), ((.05, .62, 2.15), (-.575, 0, 1.075), WD), ((.05, .62, 2.15), (.575, 0, 1.075), WD),
                        ((1.2, .62, .05), (0, 0, .025), WD), ((1.2, .62, .05), (0, 0, 2.125), WD), ((1.1, .02, 2.0), (0, .26, 1.05), dk)):
        b.box(sz, lc, m, bev=.008, guard=False)
    _ft = (A.tex_id('fabric') or A.tex_id('denim') or [None])
    for k in range(7):
        col = [(.16, .16, .2), (.3, .14, .12), (.14, .22, .2), (.22, .18, .28), (.1, .1, .12), (.36, .3, .22), (.2, .24, .34)][k]
        cm = A.pbr(_ft[k % len(_ft)], .4, col) if _ft[0] else mat('coat%d' % k, 'cloth', col)
        b.box((.13 + .03 * (k % 2), .46, .8 + .12 * (k % 3)), (-.46 + k * .15, .04, 1.36 - .06 * (k % 3)), cm, rot=(0, .05 * (k % 2), .1 * (k - 3)), bev=.06, guard=False)
        b.box((.16, .48, .1), (-.46 + k * .15, .04, 1.72), cm, bev=.05, guard=False)                      # shoulders
        b.tube([(-.48 + k * .15, -.17, 1.76), (-.48 + k * .15, .05, 1.8), (-.48 + k * .15, .27, 1.76)], .006, mat('hr_hanger', None, (.6, .5, .35), .4), 4)
    b.cyl(.012, 1.1, (0, .05, 1.78), mat('hr_rail', 'metal', hexc('#888888'), .3, metal=.9), rot=(0, pi / 2, 0), seg=8)
    b.box((1.28, .68, .08), (0, 0, 2.18), WD, bev=.02); b.box((.6, .03, 2.0), (.3, -.31, 1.06), WD, bev=.008, guard=False)
    for zz in (.55, 1.45): b.box((.46, .035, .62), (.3, -.318, zz), WD, bev=.012, guard=False)
    for k, (x, h) in enumerate(((-.4, .3), (-.1, .22), (.35, .26))): b.box((.25, .3, h), (x, 0, 2.22 + h / 2), mat('hr_boxw%d' % k, 'plaster', hexc(['#b8a07a', '#9a8a6a', '#c0b090'][k]), .8), rot=(0, 0, .08 * k), bev=.01)
    return b.obj(c)
def leaf(name):
    b = MB(name, 93)
    b.box((.58, .03, 2.0), (.29, 0, 1.0), WD, bev=.008, guard=False)
    for zz in (.55, 1.45): b.box((.46, .035, .62), (.29, -.006, zz - .06), WD, bev=.012, guard=False)
    b.ball(.016, (.52, -.03, 1.1), mat('hr_iron', None, hexc('#2a2622'), .4, metal=.8), seg=12, rings=8); return b.obj(c)
def eyes(name):
    b = MB(name, 94); g = mat('eyeglow', None, (.9, .85, .6), .3, emit=(1, .9, .6), es=12)
    for sx in (-1, 1): b.ball(.015, (sx * .06, 0, 0), g, seg=10, rings=6)
    return b.obj(c)
CLK1 = F.prop(clock('clk306', '3:06')); CLK2 = F.prop(clock('clk307', '3:07')); CLKH = F.prop(clock('clkh', '3:07'))
NOTE = F.prop(note('note')); WARD = F.prop(wardrobe('ward')); LEAF = F.prop(leaf('leaf')); EYES = F.prop(eyes('eyes'))
for p in (CLK1, CLK2, CLKH, NOTE, WARD, LEAF, EYES): p.at(0, (0, 0, -300))
# ---- hall: clock on the console, note taped on the front door
HX, HY = -1.38, 1.0; HZ = A.surface_z(OH + HX, HY + .15, z0=1.4)
CLKH.at(0, (OH + HX, HY + .15, HZ + .002), (0, 0, pi / 2 + .25)); CLKH.on(0, S_(2))
NOTE.at(0, (OH + .0, 1.955, 1.5), (0, 0, 0)); NOTE.on(0, S_(2))
# ---- bedroom
WX, WY = .6, 1.67                                         # wardrobe on the back wall, right of the nightstand
WARD.at(0, (OR + WX, WY, 0)); WARD.on(S_(2) - .5, 99)
LEAF.at(0, (OR + WX - .6, WY - .31, .06)); LEAF.on(S_(2) - .5, 99)
KN = [E_(3) + .12, E_(3) + .42, E_(3) + .72]
def leaf_fn(t, st):
    a = 0.0
    for k in KN:
        if 0 <= t - k < .25: a += .012 * math.sin((t - k) * 90) * math.exp(-(t - k) * 14)
    u = max(0.0, min(1.0, (t - (S_(4) + 1.9)) / 2.2)); a -= .7 * (u * u * (3 - 2 * u))
    return (Vector((OR + WX - .6, WY - .31, .06)), Euler((0, 0, a)).to_quaternion(), 1.0)
LEAF.fn(S_(2) - .5, leaf_fn)
EYES.at(0, (OR + WX - .14, WY - .26, 1.55)); EYES.on(S_(4) + 2.6, 99)
NX, NY = -.3, 1.62; NZ = A.surface_z(OR + NX, NY, z0=1.2)
CLK1.at(0, (OR + NX, NY, NZ + .002), (0, 0, .6)); CLK1.on(S_(2) - .5, KN[0] - .35)
CLK2.at(0, (OR + NX, NY, NZ + .002), (0, 0, .6)); CLK2.on(KN[0] - .35, 99)
MZ = A.surface_z(OR - .95, .7, z0=1.2); EZ = max(.1, MZ - .40); print('mattress', MZ, 'eli z', EZ)
# ---- lights
F.kf(RM.moon.data, 'energy', [(0, 0), (S_(2) - .01, 0), (S_(2), 4200)], const=True)
F.kf(RM.fill.data, 'energy', [(0, 0), (S_(2), 14)], const=True); F.kf(RM.under.data, 'energy', [(0, 0), (S_(2), 8)], const=True)
F.kf(RM.fairy.data, 'energy', [(0, 0), (S_(2), 6)], const=True); F.kf(RM.night.data, 'energy', [(0, 0), (S_(2), 4)], const=True)
red = city.point(c, (OR + NX, NY - .25, NZ + .1), 0, (1, .08, .05), .04, False); red.data['fog'] = 1; F.kf(red.data, 'energy', [(0, 0), (S_(2) - .5, 9)], const=True)
F.kf(HL.moon.data, 'energy', [(0, 160), (S_(2), 0)], const=True); F.kf(HL.lamp.data, 'energy', [(0, 0), (S_(1), 40), (S_(2), 0)], const=True); F.kf(HL.fill.data, 'energy', [(0, 14), (S_(2), 0)], const=True); F.kf(HL.night.data, 'energy', [(0, 3), (S_(2), 0)], const=True)
redh = city.point(c, (OH + HX + .2, HY + .15, HZ + .1), 0, (1, .08, .05), .04, False); F.kf(redh.data, 'energy', [(0, 18), (S_(2), 0)], const=True)
# ================================================================= 0  "Every night at three-oh-seven, someone knocks on our front door."
B = F.B(0, 'hhall', 'hhall')
B.sfx(.62, 'knock', .7).sfx(.72, 'knock', .6).sfx(.82, 'knock', .7)
B.cams(B.cp((-.75, -.6, 1.2), (-.45, 1.6, 1.05), lens=26, w=.9, nofix=1, mv='push', amt=.18, fstop=4.0, collide=False),
       B.cp((.1, -3.0, 1.5), (0, 2.0, 1.2), lens=30, w=1.1, nofix=1, mv='push', amt=.35))
# ================================================================= 1  "Mom has one rule. Never open it. Never even look."
B = F.B(1, 'hhall', 'hhall')
B.p(mom, -.55, .5, (.9, -.25, 1.55), 'shush', 'worried'); B.look(mom, (.9, -.25, 1.55), 0, 1)
B.cams(B.cp((.9, -.25, 1.58), mom, lens=40, w=1.0, nofix=1, mv='drift', collide=False),
       B.cp((.05, .9, 1.52), (0, 1.95, 1.5), lens=40, w=1.1, nofix=1, mv='push', amt=.3))
# ================================================================= 2  "Last night, I woke up at three-oh-six. The house was dead quiet."
B = F.B(2, 'hroom', 'hroom')
EX, EY = -.78, .7
B.p(eli, EX, EY, (1.0, .7, 1.0), 'sit', 'worried', z=EZ); B.ex(eli, 'worried', .4); B.look(eli, (NX, NY, NZ + .05), .25, .55); B.look(eli, (1.0, .2, 1.2), .6, 1)
B.cams(B.cp((-.05, .85, 1.0), (NX, NY, NZ + .06), lens=40, w=1.0, nofix=1, mv='rack', rk=eli, fstop=2.8, collide=False),
       B.cp((1.35, -1.55, 1.75), (EX + .1, EY + .2, .9), lens=26, w=1.2, nofix=1, mv='creep', slide=.25, collide=False))
# silence + "Then it knocked."
B = F.B(3, 'hroom', 'hroom')
B.p(eli, EX, EY, (1.0, .7, 1.0), 'sit', 'scared', z=EZ); B.look(eli, (WX, WY, 1.3), .9, 1)
B.cams(B.cp((.6, -.45, 1.3), eli, lens=35, w=1.0, nofix=1, mv='push', amt=.15, collide=False))
# ================================================================= 4  "But not on the front door. It came from inside my closet."
B = F.B(4, 'hroom', 'hroom')
B.p(eli, EX, EY, (WX, WY, 1.3), 'sit', 'scared', z=EZ); B.look(eli, (WX, WY - .3, 1.4), 0, 1); B.ex(eli, 'shock', .55)
B.sfx(.48, 'creak', .8)
B.cams(B.cp((1.3, -1.55, 1.6), (.05, 1.2, 1.05), lens=26, w=1.0, nofix=1, mv='push', amt=.2, collide=False),
       B.cp((WX + .5, WY - 1.65, 1.5), (WX - .25, WY - .22, 1.58), lens=35, w=1.4, nofix=1, mv='push', amt=.3))
F.finish(); F.save(.0)
# no haze in the hall (bright light on haze froxels = woven pattern on door/paper); haze only in the moonlit bedroom
_w = bpy.context.scene.world; _v = _w.node_tree.nodes.get('FILM_FOG') if _w and _w.use_nodes else None
if _v:
    _d = _v.inputs['Density']; dv = _d.default_value
    F.kf(_w.node_tree, 'nodes["FILM_FOG"].inputs["Density"].default_value', [(0, 0.0), (S_(2), dv)], const=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(F.dir, F.key + '.blend'), compress=True); print('fog keyed', dv)
import json; json.dump([(x['f0'], x['f1'], x.get('mv'), x.get('set')) for x in F.shots], open(os.path.join(F.dir, 'shots.json'), 'w'))
json.dump(HS.LOG, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hr2_assets_log.json'), 'w'), indent=0, default=str)
print('SHOTS', len(F.shots))
