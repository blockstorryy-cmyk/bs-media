# "THE BABYSITTER RULES" – one script builds any part:  python film_bs.py bsa   (or blender -b -P film_bs.py -- bsa)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
KEY = (sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else sys.argv[-1])
import s307; s307.HS.MOVABLE_DOOR = True; s307.FD_BIG = True
from s307 import *
# cast: S.eli = Theo (7), S.mom = Mrs. Hale; + Maya (16), the Other (tall, faceless), Mr. Hale
F, S = stage(KEY, day=False,
             eli_kw=dict(name='theo', hs='curly', hair='#6a4a2a', top='#5a8a5a', kit='pj', bottom='#3a5a4a', skinc='#f0c8a0', iris='#2a4a6a', scale=.74, shoe='#c0c4cc'),
             mom_kw=dict(name='hale', hs='bob', hair='#1e1612', top='#6a1a24', kit='dress', bottom='#2a1a1e', skinc='#e8c0a0', iris='#4a3a2a', scale=.96, shoe='#1a1416'))
stage_s2(F, S)
c = S.c
S.maya = F.add(anim.human('maya', c, hs='pony', hair='#b07a3a', top='#c8b8a0', kit='hoodie', bottom='#2a3550', bottex='denim', skinc='#f2c6a4', iris='#3a6a4a', scale=.9, shoe='#e8e8e8'))
S.other = F.add(anim.human('other', c, hs='long', hair='#0a0a0c', top='#121216', kit='dress', bottom='#121216', skinc='#8a8a90', iris='#0a0a0a', scale=1.12, shoe='#0c0c0e', wide=.82))
S.dad = F.add(anim.human('mrhale', c, hs='short', hair='#2a2018', top='#2a2e3a', kit='suit', bottom='#22252e', skinc='#dcb090', iris='#3a2a1a', scale=1.0, shoe='#151515', glasses='#1a1a1a'))
L = S.L; S_, E_ = S.S_, S.E_; theo, hale, maya, other, dad = S.eli, S.mom, S.maya, S.other, S.dad; eli, mom = theo, hale
OR, OH = S.OR, S.OH; EZ = S.EZ; NZ = S.NZ; END = F.END; RM, HL = S.RM, S.HL
for p in list(S.ck.values()) + [S.ckh, S.note, S.note2, S.torn, S.cal, S.eyes, S.shadow]: p.at(0, (0, 0, -300)); p.vis = []   # 3:07 props stay out


# ------------------------------------------------------------------ series props
def drawing(name, kind=0):
    b = MB(name, 120); pap = mat('bs_pap', None, hexc('#f6f2e8'), .9); b.box((.21, .003, .28), (0, 0, 0), pap, bev=0, guard=False)
    blk = mat('bs_cray_k', None, hexc('#141416'), .8); gr = mat('bs_cray_g', None, hexc('#9a9aa2'), .8); red = mat('bs_cray_r', None, hexc('#b8261e'), .8)
    yel = mat('bs_cray_y', None, hexc('#e8b820'), .8); grn = mat('bs_cray_gr', None, hexc('#3a8a3a'), .8); blu = mat('bs_cray_b', None, hexc('#3a5ab8'), .8)
    b.box((.21, .0035, .03), (0, -.001, -.125), grn, bev=0, guard=False)                                          # grass
    b.box((.022, .0035, .15), (-.04, -.002, -.03), blk, bev=0, guard=False); b.box((.045, .0035, .055), (-.04, -.002, .07), gr, bev=.01, guard=False)   # tall woman, blank face
    for sx in (-1, 1): b.box((.008, .0035, .13), (-.04 + sx * .022, -.002, -.02), blk, rot=(0, sx * .3, 0), bev=0, guard=False)                         # long arms
    b.box((.07, .0035, .006), (-.04, -.002, .035), blk, bev=0, guard=False)
    if kind in (0, 2):                                                                                            # the child
        b.box((.014, .0035, .05), (.05, -.002, -.085), blu, bev=0, guard=False); b.box((.026, .0035, .026), (.05, -.002, -.048), yel, bev=.006, guard=False)
    if kind == 1:                                                                                                 # the girl with no face
        b.box((.016, .0035, .065), (.05, -.002, -.075), red, bev=0, guard=False); b.box((.03, .0035, .03), (.05, -.002, -.03), gr, bev=.007, guard=False)
    if kind == 2:
        b.box((.06, .0035, .05), (.06, -.002, .06), red, bev=0, guard=False); b.box((.07, .0035, .02), (.06, -.002, .095), red, rot=(0, .5, 0), bev=0, guard=False)   # house
    b.box((.04, .0035, .04), (.075, -.002, .11), yel, bev=.012, guard=False)                                     # sun / moon
    return b.obj(c)


def robot():
    b = MB('robot', 121); bod = mat('bs_robot', None, hexc('#c83a2a'), .35, metal=.2); gry = mat('bs_robg', None, hexc('#9aa0a8'), .3, metal=.6)
    b.box((.09, .06, .1), (0, 0, .075), bod, bev=.012, guard=False); b.box((.07, .055, .06), (0, 0, .16), gry, bev=.01, guard=False)
    for sx in (-1, 1): b.box((.025, .03, .03), (sx * .03, 0, .015), gry, bev=.006, guard=False); b.box((.02, .02, .07), (sx * .058, 0, .08), gry, bev=.006, guard=False)
    b.cyl(.003, .05, (0, 0, .215), gry, seg=6); o = b.obj(c)
    e = MB('robot_led', 122); led = mat('bs_led', None, (.2, .6, 1), .2, emit=(.3, .7, 1), es=0); e.ball(.009, (-.018, -.029, .165), led, seg=8, rings=6); e.ball(.009, (.018, -.029, .165), led, seg=8, rings=6)
    eo = e.obj(c); eo.parent = o; return o, led


def gray_arm():
    b = MB('grayarm', 123); sk = mat('bs_grayskin', 'skin', hexc('#7e7e86'), rmul=.9, sss=.03)
    b.box((.07, .7, .07), (0, -.35, 0), sk, bev=.03, guard=False); b.box((.1, .12, .03), (0, .06, 0), sk, bev=.012, guard=False)
    for k in range(4): b.box((.016, .2 - .02 * abs(k - 1.5), .014), (-.036 + k * .024, .2, 0), sk, rot=(0, 0, (k - 1.5) * .06), bev=.006, guard=False)
    b.box((.016, .1, .014), (.06, .07, 0), sk, rot=(0, 0, -.7), bev=.006, guard=False)
    return b.obj(c)


def switch():
    b = MB('lswitch', 124); b.box((.08, .01, .12), (0, 0, 0), mat('bs_sw', None, hexc('#ece8dc'), .4), bev=.004, guard=False); b.box((.015, .012, .03), (0, -.008, 0), mat('bs_sw2', None, hexc('#dcd8cc'), .4), bev=.003, guard=False)
    return b.obj(c)


def mphone(name, lines, clock='11:40'):
    """a real-looking phone: graphite frame, glass, status bar, contact header, grey message bubbles, input field; the screen glows"""
    fr = mat('bs_mph', None, hexc('#2b2c31'), .25, metal=.7); gl = mat('bs_mphg', None, hexc('#050507'), .05)
    b = MB(name, 125); b.box((.074, .152, .0085), (0, 0, 0), fr, bev=.009, guard=False); b.box((.0705, .1485, .001), (0, 0, .0041), gl, bev=.008, guard=False)
    for k in range(3): b.box((.0012, .012 if k else .02, .003), (-.0375, .03 - k * .02, 0), fr, bev=0, guard=False)   # side buttons
    o = b.obj(c)
    bg = mat('bs_mphbg', None, (0, 0, 0), .2, emit=(.035, .035, .05), es=1.0); hdr = mat('bs_mphh', None, (0, 0, 0), .2, emit=(.11, .11, .13), es=1.0)
    bubm = mat('bs_bub', None, (0, 0, 0), .3, emit=(.23, .23, .26), es=1.6); av = mat('bs_mpha', None, (0, 0, 0), .3, emit=(.75, .32, .42), es=1.2)
    blk = mat('bs_mphk', None, (0, 0, 0), .4); tw = mat('bs_mtw', None, (1, 1, 1), .4, emit=(1, 1, 1), es=2.4); tg = mat('bs_mtg', None, (0, 0, 0), .4, emit=(.55, .55, .6), es=1.4)
    u = MB(name + 'ui', 126)
    u.box((.066, .142, .0006), (0, 0, .0047), bg, bev=.007, guard=False)
    u.box((.066, .03, .0004), (0, .056, .0051), hdr, bev=.004, guard=False)                       # header
    u.box((.019, .0055, .0005), (0, .0675, .0056), blk, bev=.0027, guard=False)                    # island
    u.box((.012, .012, .0005), (0, .055, .0056), av, bev=.0058, guard=False)                       # avatar
    for k in range(4): u.box((.0012, .0014 + k * .0008, .0004), (.016 + k * .0018, .0665 + k * .0004, .0057), mat('bs_mtw', None, (1, 1, 1), .4, emit=(1, 1, 1), es=2.4), bev=0, guard=False)   # signal
    u.box((.0065, .0032, .0004), (.0255, .0675, .0057), tw, bev=.0008, guard=False)                # battery
    y = .033
    for s_ in lines[1:]:
        w = min(.058, .009 + .00372 * len(s_)); u.box((w, .0095, .0004), (-.029 + w / 2, y, .0053), bubm, bev=.0035, guard=False); y -= .0125
    u.box((.05, .0085, .0004), (-.004, -.063, .0053), hdr, bev=.004, guard=False)                 # input field
    u.box((.0085, .0085, .0004), (.026, -.063, .0053), mat('bs_mphs', None, (0, 0, 0), .3, emit=(.2, .5, 1), es=1.6), bev=.0042, guard=False)   # send
    uo = u.obj(c); uo.parent = o
    text(clock, (-.022, .0672, .006), (0, 0, 0), .0042, tw, c, .0002, parent=o)
    text(lines[0][:1], (0, .0538, .006), (0, 0, 0), .006, tw, c, .0002, parent=o)
    text(lines[0], (0, .0445, .006), (0, 0, 0), .0042, tw, c, .0002, parent=o)
    y = .033
    for s_ in lines[1:]: text(s_, (-.029 + min(.058, .009 + .00372 * len(s_)) / 2, y - .0012, .0058), (0, 0, 0), .0052, tw, c, .0002, parent=o); y -= .0125
    text('Text Message', (-.012, -.0642, .0058), (0, 0, 0), .0036, tg, c, .0002, parent=o)
    p = F.prop(o); p.at(0, (0, 0, -300)); return p


def clock2(seq, where='room'):
    """custom clock texts (e.g. '9:01') on the nightstand or the hall console; seq = [(t, 'txt'), ...]"""
    made = {}
    for k, (t, s_) in enumerate(seq):
        if s_ not in made: made[s_] = F.prop(s307._clock(c, 'bclk%s%s' % (where[0], s_.replace(':', '')), s_))
        p = made[s_]; t1 = seq[k + 1][0] if k + 1 < len(seq) else 999
        if where == 'room': p.at(0, (OR + NX, NY, NZ + .002), (0, 0, .6))
        else: p.at(0, (OH + HX, HY + .15, S.HZ + .002), (0, 0, pi / 2 + .25))
        p.on(t, t1)


def drapes(t0, t1):
    """pull the bedroom curtains shut between t0 and t1"""
    for n, (y0, y1) in (('hr_drape0', (-1.0, -.42)), ('hr_drape1', (.8, .22))):
        o = bpy.data.objects.get(n)
        if not o: print('drape missing', n); continue
        F.kf(o, 'location', [(0, y0), (t0, y0), (t1, y1)], idx=1); F.kf(o, 'scale', [(0, 1), (t0, 1), (t1, 1.35)], idx=0)


def drape_shadow(t_on, t_sil0, t_sil1):
    """the closed drapes glow faintly (moonlit glass behind them) and the tall thin shape shows through the fabric as a shadow"""
    for n in ('hr_drape0', 'hr_drape1'):
        o = bpy.data.objects.get(n)
        if not o or not o.material_slots or not o.material_slots[0].material: continue
        m = o.material_slots[0].material.copy(); o.material_slots[0].material = m; nt = m.node_tree
        out = next((x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'), None); src = out.inputs['Surface'].links[0].from_socket if out and out.inputs['Surface'].links else None
        if not src: continue
        tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs['Color'].default_value = (.32, .36, .5, 1)
        mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .6
        nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    g = MB('bs_wglow', 127); g.box((.004, 1.3, 1.3), (OR + 1.83, -.1, 1.55), mat('bs_wglow', None, (.5, .6, 1), .5, emit=(.5, .62, 1), es=2.2), bev=0, guard=False); gp = F.prop(g.obj(c)); gp.on(t_on, 999)
    k = mat('bs_sil', None, (0, 0, 0), 1); sb = MB('bs_sil', 128); X0 = OR + 1.815
    sb.box((.004, .15, .78), (X0, -.12, 1.42), k, bev=0, guard=False); sb.box((.004, .14, .19), (X0, -.12, 1.95), k, bev=.03, guard=False)
    sb.box((.004, .34, .07), (X0, -.12, 1.8), k, bev=0, guard=False)
    for sy in (-1, 1):
        sb.box((.004, .04, .82), (X0, -.12 + sy * .19, 1.42), k, rot=(sy * .06, 0, 0), bev=0, guard=False)
        for q in range(3): sb.box((.004, .012, .16), (X0, -.12 + sy * (.19 + (q - 1) * .02), .95), k, bev=0, guard=False)
    sp = F.prop(sb.obj(c)); sp.on(t_sil0, t_sil1)


DRW = [F.prop(drawing('drw%d' % k, k % 3)) for k in range(5)]
for k, (x, z, r) in enumerate(((-1.55, 1.55, .08), (-1.25, 1.7, -.06), (-.98, 1.5, .1), (-.4, 1.45, -.05))): DRW[k].at(0, (OR + x, 1.965, z), (0, 0, r)); DRW[k].on(0, 999)
HOLD_D = DRW[4]
RULES = F.prop(s307._paper(c, 'rules', ('HOUSE RULES', '1. BED AT 9', '2. NO HIDE & SEEK', '3. NEVER OPEN THE DOOR', '4. HOME BEFORE 12 = NOT US'), .21, .28, '#1a1a40', .019))
RULES5 = F.prop(s307._paper(c, 'rules5', ('5. LIGHTS OUT?', "DON'T MOVE.", 'SHE ONLY SEES', 'WHAT MOVES.', 'SHE IS VERY GOOD', 'AT HIDE & SEEK'), .13, .13, '#6a0a0a', .013))
for p in (RULES, RULES5): p.at(0, (0, 0, -300))
ROB, LED = robot(); ROB = F.prop(ROB); ROB.at(0, (OR + .3, -.6, .012), (0, 0, .5))
ARM = F.prop(gray_arm()); ARM.at(0, (0, 0, -300))
SW = F.prop(switch()); SW.at(0, (OR + 1.74, -1.985, 1.2)); SW.on(0, 999)
SCAR = MB('scar', 127); SCAR.box((.05, .006, .004), (0, 0, 0), mat('bs_scar', 'skin', hexc('#b06a6a'), .5), bev=.002, guard=False); SCAR = F.prop(SCAR.obj(c)); SCAR.at(0, (0, 0, -300))
ROBOT_POS = (.3, -.6)

def bowl():
    b = MB('popbowl', 128); b.cyl(.1, .07, (0, 0, .035), mat('bs_bowl', None, hexc('#c83a2a'), .3), seg=24)
    pop = mat('bs_pop', None, hexc('#f4ead0'), .8); r = random.Random(4)
    for k in range(26): b.ball(.014, (r.uniform(-.07, .07), r.uniform(-.07, .07), .07 + r.uniform(0, .03)), pop, seg=6, rings=4)
    return b.obj(c)
BOWL = F.prop(bowl()); BOWL.at(0, (0, 0, -300))
MB_ = MB('money', 129); MB_.box((.07, .15, .012), (0, 0, 0), mat('bs_cash', None, hexc('#7a9a6a'), .7), bev=.002, guard=False); MONEY = F.prop(MB_.obj(c)); MONEY.at(0, (0, 0, -300))


def R(i): return F.B(i, 'hroom', 'hroom')
def H(i): return F.B(i, 'hhall', 'hhall')
PHONE_POSE = dict(Rf=.85, Ro=-.12, Re=1.5, Rt=-.3, hp=.28)          # phone held in front of the chest, eyes on the screen
def sit(B, ex='scared', look=None, u=0, who=None, x=EX, y=EY, **k):
    extra = k.pop('pose', None); a = who or eli
    B.p(a, x, y, (1.0, .7, 1.0), 'sit', ex, z=EZ, u=u, **k)                # always really seated on the bed; arm poses layer on top
    if extra == 'phone': a.poses.append((B.u(u), B.u(1) + .02, 'chan', dict(PHONE_POSE)))
    if look is not None: B.look(a, look, u, 1)
    return B
WARD_LOOK = (WX - .1, WY - .3, 1.4); DOOR_LOOK = (1.2, -2.0, 1.2); CLK_LOOK = (NX, NY, .7); PH = (NX + .17, NY - .12)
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
        t = mat('hr_pht', None, (1, 1, 1), .4, emit=(1, 1, 1), es=1.5); red = mat('hr_phr', None, (1, .2, .2), .4, emit=(1, .2, .2), es=1.5)
        for s_, y, sz, m in zip(lines, (.05, .033, .018), (.008, .011, .006), (t, red, t)): text(s_, (0, y, .0055), (0, 0, 0), sz, m, S.c, .0004, parent=o)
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
    grass = T_([('grass',), ('lawn',)], 2.0, mat('st_grass', 'grass' if 'grass' in TILE else None, hexc('#2a3a20'), .9))
    asph = T_([('asphalt',), ('road',)], 4.0, mat('st_asph', None, hexc('#1c1c1e'), .25))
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
    for x in (-8.0, 8.0): b.cyl(.07, 4.5, (o + x, YB + 7.2, 2.25), tx['metal'], seg=10); b.box((.6, .25, .12), (o + x + .25, YB + 7.2, 4.5), tx['metal'], bev=.03, guard=False)   # street lamps, off
    b.obj(c)
    for k, (x, y) in enumerate(((-7, YB + 17.5), (7.5, YB + 17.8), (-15, YB + 18), (15, YB + 18), (-2.2, YB + 3.2), (2.4, YB + 3.6))):
        HS.put(c, [('tree',)] if k < 4 else [('bush',), ('shrub',)], (o + x, y, 0), k * .9, fit=('h', 6.5 if k < 4 else 1.0), outdoor=True)
    m = city.point(c, (o, YB + 12, 9), 0, (.55, .65, 1.0), 2.0, True); F.kf(m.data, 'energy', [(0, 900)], const=True)   # cold moon wash on the wet street


def closet_light(t0):
    """cold air rolling out of the open closet: a faint blue glow low inside it"""
    l = city.point(S.c, (S.OR + WX - .3, WY - .05, .7), 0, (.55, .7, 1.0), .25, True); F.kf(l.data, 'energy', [(0, 0), (t0, 18)], const=True); return l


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


def _fd(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) or 1; return (dx / n, dy / n)


HALL2 = ('fd_open', 'porch_out', 'feet_hall', 'feet_cu', 'mom_fd', 'hall_back', 'hall_eli2')
def CAM2(B, S, name, **k):
    P = dict(
        closet_open=((WX - .3, WY - 1.05, 1.15), (WX - .26, WY - .1, .2), dict(lens=30, mv='push', amt=.12)),
        boots_cu=((WX - .3, WY - .78, .45), (WX - .24, WY - .1, .06), dict(lens=35, mv='push', amt=.1, fstop=2.8)),
        puddle=((WX - .35, WY - 1.0, .35), (WX - .22, WY - .4, 0), dict(lens=35, mv='push', amt=.1, fstop=2.8)),
        phone_cu=((NX + .22, NY - .75, NZ + .55), (PH[0], PH[1], NZ), dict(lens=42, mv='push', amt=.1, fstop=2.8)),
        ward_tape=((WX + .15, WY - 2.3, 1.45), (WX - .25, WY - .3, 1.1), dict(lens=28, mv='push', amt=.1)),
        feet_room=((1.15, -1.75, .95), (.45, .5, 0), dict(lens=28, mv='push', amt=.15)),
        plate=((-.35, -.15, 1.05), (-1.15, .5, .62), dict(lens=45, mv='push', amt=.1, fstop=2.8)),
        bed_two=((.6, -1.1, 1.5), (EX - .1, .4, .8), dict(lens=22, mv='push', amt=.1)),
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
        hugcam=((1.4, -1.2, 1.45), (.25, -.25, 1.1), dict(lens=24, mv='push', amt=.08)),
        clock2=((NX - .55, NY - .55, NZ + .5), (NX, NY, NZ + .06), dict(lens=45, mv='push', amt=.15, fstop=2.8)),
        ear_cam=((WX - 1.15, WY - .62, 1.3), S.eli, dict(lens=24, mv='push', amt=.1)),
        two_door=((-.15, -1.3, 1.45), (.97, -1.35, 1.2), dict(lens=26, mv='push', amt=.1)),
        feet_end=((1.15, -1.6, .6), (WX - .05, WY - .6, .15), dict(lens=30, mv='push', amt=.15)),
    )
    hall_now = B.o == O['hhall']; BOX = HALL_SAFE if hall_now else ROOM_SAFE
    AP = getattr(S, 'APOS', (0, 0)); AF = getattr(S, 'AFACE', (0, 1)); AF = AF[:2]
    P.update(
        hall_a=(face_cam(AP, AF, 1, 1.45, 1.5, BOX), S.maya, dict(lens=28, mv='push', amt=.08)),
        a34=(face_cam(AP, AF, 1, 1.3, 1.45, BOX), S.maya, dict(lens=28, mv='push', amt=.08)),
        acu=(face_cam(AP, AF, -1, 1.1, 1.5, BOX), S.maya, dict(lens=29, mv='push', amt=.08)),
        phone_m=((AP[0] + _fd(AP, AF)[0] * (.3 + .6 * .26), AP[1] + _fd(AP, AF)[1] * (.3 + .6 * .26), 1.1 + .8 * .26), (AP[0] + _fd(AP, AF)[0] * .3, AP[1] + _fd(AP, AF)[1] * .3, 1.1), dict(lens=50, mv='push', amt=.08, fstop=4.0)),   # straight down the screen normal: the whole phone UI fills the frame
        hale_v=(face_cam((.25, 1.05), (.3, -.6), 1, 1.3, 1.55, HALL_SAFE), S.mom, dict(lens=29, mv='push', amt=.08)),
        dad_v=((.95, -.95, 1.75), (.35, 1.0, 1.3), dict(lens=24, mv='push', amt=.08)),
        hands=((1.0, -.05, 1.45), (.27, .25, 1.2), dict(lens=34, mv='push', amt=.1, fstop=2.8)),
        rules_cu=((HX - .02, HY - .36, S.HZ + .62), (HX + .1, HY - .25, S.HZ), dict(lens=35, mv='push', amt=.1, fstop=2.8)),
        bowl=((-.75, 1.35, 1.35), (-1.33, 1.45, .85), dict(lens=38, mv='push', amt=.1, fstop=2.8)),
        glass=((.35, .3, 1.55), (.2, 2.0, 1.5), dict(lens=40, mv='push', amt=.12)),
        door_pair=((1.05, .35, 1.35), (.17, 1.6, 1.1), dict(lens=30, mv='push', amt=.1)),
        hale_hands=((.45, 1.6, 1.5), S.mom, dict(lens=29, mv='push', amt=.1)),
        porch_in=((-.3, 3.4, 1.5), (0, 2.0, 1.4), dict(lens=30, mv='push', amt=.1)),
        drawings=((-.3, .3, 1.45), (-1.2, 1.97, 1.55), dict(lens=30, mv='push', amt=.12)),
        drw_hand=((-1.0, .14, 1.25), (-1.0, .47, A.surface_z(-1.0 + S.OR, .47, z0=1.2)), dict(lens=40, mv='push', amt=.1, fstop=2.8)),
        window=(((.2, .4, 1.5) if AP[0] < 1.0 else (-.25, .55, 1.6)), ((1.8, -.1, 1.5) if AP[0] < 1.0 else (1.8, -.15, 1.5)), dict(lens=30, mv='push', amt=.1)),
        hide_w=((.85, -1.4, 1.35), (-.5, -.2, .6), dict(lens=26, mv='push', amt=.1)),
        hide_cu=((.26, -1.0, .88), (-.5, -.2, .7), dict(lens=29, mv='push', amt=.08)),
        rules_m=((-.13, -.88, .74), (-.1, -.72, .01), dict(lens=35, mv='push', amt=.1, fstop=2.8)),
        arm=((1.45, -1.0, 1.4), (1.58, -1.9, 1.22), dict(lens=35, mv='push', amt=.1)),
        robot=((.0, -1.1, .5), (.3, -.6, .08), dict(lens=35, mv='push', amt=.1, fstop=2.8)),
        eli_cu=((-.2, .02, 1.15), S.eli, dict(lens=29, mv='push', amt=.08)),
        eli_ms=((.45, -.35, 1.3), S.eli, dict(lens=28, mv='push', amt=.1)),
        two=((.4, .05, 1.35), (-.55, .92, 1.0), dict(lens=26, mv='push', amt=.08)),
        two_cu=((.25, .15, 1.25), (-.58, .9, .95), dict(lens=30, mv='push', amt=.08)),
        clk_cu=((NX + .45, NY - .5, NZ + .45), (NX, NY, NZ + .06), dict(lens=45, mv='push', amt=.12, fstop=2.8)),
        other_low=((-.55, -1.75, .9), (.6, -.9, 1.5), dict(lens=24, mv='push', amt=.08)),     # low corner angle up at the tall thing, hiders out of frame
        oth_hand=((-.1, -1.0, 1.6), S.other, dict(lens=29, mv='push', amt=.1)),
    )
    if name not in P: return _cap(CAM(B, S, name, **k))
    pos, tg, kw = P[name]; kw = dict(kw); kw.update(k); kw.setdefault('w', 1.0); kw.setdefault('collide', False)
    home = ('hall' if hall_now else 'room') if name in ('hall_a', 'a34', 'acu', 'phone_m') else ('hall' if name in HALL2 + ('hale_v', 'dad_v', 'hands', 'rules_cu', 'bowl', 'glass', 'door_pair', 'hale_hands', 'porch_in') else 'room'); dx = O['hroom' if home == 'room' else 'hhall'] - B.o
    pos = (pos[0] + dx, pos[1], pos[2])
    if os.environ.get('DBGCAM'): print('CAMDBG', name, round(B.t0, 2) if hasattr(B, 't0') else '', AP, AF, [round(v, 2) for v in pos])
    if isinstance(tg, tuple) and not isinstance(tg[0], Rig): tg = (tg[0] + dx, tg[1], tg[2])
    return _cap(B.cp(pos, tg, nofix=1, **kw))
def _cap(d):
    """shots on an actor get split by the engine and the 2nd half punches in 1.45x: keep faces from filling the frame"""
    if isinstance(d.get('tg'), Rig): d['lens'] = min(d.get('lens', 28), 29)
    return d
C = CAM2
S.EPOS = (EX, EY); S.HEPOS = (.75, -1.25); S.HEFACE = (.3, 1.22); S.MPOS = (1.15, -1.55); S.EFACE = S.EFACE2 = (EX + 1, EY - .3); S.MFACE = (EX, EY)




# ------------------------------------------------------------------ shared staging bits
KN_BED = (-.42, 1.08)                  # Maya kneeling beside Theo's bed
HIDE_M, HIDE_T = (-.65, -.34), (-.35, -.06)   # hiding on the floor beside the bed (parts 3-4)
MH = (.35, -.15)                       # Maya in the hall, facing the front door
CON = (-.85, .75)                      # Maya reading the list at the console
OUT = (.15, 2.75)                      # whoever stands on the porch, seen through the door glass
WIN_OUT = (2.25, -.1)                  # the shape outside Theo's window


def theo_bed(B, ex='worried', look=None, u=0, **k): return sit(B, ex, look if look is not None else (KN_BED[0], KN_BED[1], 1.1), u=u, **k)
def maya_at(B, xy, look, ex='worried', pose=None, u=0, **k):
    ph = pose == 'phone'; B.p(maya, xy[0], xy[1], look, None if ph else pose, ex, u=u, **k); B.look(maya, look, u, 1)
    if ph: maya.poses.append((B.u(u), B.u(1) + .02, 'chan', dict(PHONE_POSE)))
    S.APOS = xy; S.AFACE = look; return B
def kneel_m(B, ex='worried', look=None): return maya_at(B, KN_BED, look or (EX, EY, .9), ex, 'kneel')
def hide(B, mex='scared', tex='scared', look=DOOR_LOOK, ph=False):
    B.p(maya, HIDE_M[0], HIDE_M[1], look, 'kneel', mex); B.look(maya, look, 0, 1)
    if ph: maya.poses.append((B.u(0), B.u(1) + .02, 'chan', dict(PHONE_POSE)))
    B.p(theo, HIDE_T[0], HIDE_T[1], look, 'kneel', tex); B.look(theo, look, 0, 1); S.APOS = HIDE_M; S.AFACE = look; return B
def porch_hale(B, ex='fake', pose=None):
    B.p(hale, OUT[0], OUT[1], (OUT[0], 1.0, 1.4), pose, ex); B.look(hale, (MH[0], MH[1], 1.5), 0, 1); return B
S.APOS, S.AFACE = KN_BED, (EX, EY)
def phone_in(p, t0, t1, ap=None, face=None, where='hall'):
    """during a phone close-up the phone sits exactly where the POV camera looks, screen tilted to Maya's eyes; back in her hand afterwards"""
    ap = ap or MH; face = face or (MH[0], MH[1] - .3); fx, fy = _fd(ap, face); o = OH if where == 'hall' else OR
    p.at(t0, (o + ap[0] + fx * .3, ap[1] + fy * .3, 1.1), (.64, 0, math.atan2(-fx, fy) + pi))
    if t1 is not None: p.hold(t1, maya, 'handR', (0, -.03, .03), (pi / 2, 0, 0))
def glow_clock(moon=380):
    emis(M_('clkred'), [(0, 9.0)]); m = M_('clkred')
    if m: F.kf(m.node_tree, 'nodes["Principled BSDF"].inputs["Base Color"].default_value', [(0, 1.0)], idx=0, const=True)
    if moon: F.kf(RM.moon.data, 'energy', [(0, moon)], const=True)


def dust():
    """floating dust motes in both sets: tiny warm specks that catch the lamp / moon light and drift slowly through the haze"""
    import random as _r; rr = _r.Random(7); dm = mat('bs_dust', None, hexc('#e8dcc0'), .6, emit=(1, .92, .8), es=.45)
    for nm, o, box in (('dust_room', OR, (-1.7, 1.7, -2.0, 1.9, .25, 2.45)), ('dust_hall', OH, (-1.3, 1.1, -2.9, 1.9, .25, 2.45))):
        b = MB(nm, 131)
        for k in range(380):
            sz = rr.uniform(.0018, .0042); b.box((sz, sz, sz), (rr.uniform(box[0], box[1]), rr.uniform(box[2], box[3]), rr.uniform(box[4], box[5])), dm, rot=(rr.random() * 3, rr.random() * 3, 0), bev=0, guard=False)
        ob = b.obj(c); ob.location = (o, 0, 0)
        F.kf(ob, 'location', [(0, o - .05), (END, o + .05)], idx=0); F.kf(ob, 'location', [(0, .04), (END, -.04)], idx=1); F.kf(ob, 'location', [(0, .03), (END, -.09)], idx=2)
        F.kf(ob, 'rotation_euler', [(0, 0), (END, .02)], idx=2)


# ============================================================================ PREMISE HOOK (bsi1..bsi4, ~14 s, joined in front of every part)
def part_i():
    mode(F, S, 0, 'room', 'night'); mode(F, S, 0, 'hall', 'night'); glow_clock()
    clock2([(0, '11:40')], 'hall'); S.porchl.data.energy = 0; porch_flicker(F, S, 0, END, 50); street()
    RULES.on(0, 999); RULES.at(0, (OH + HX + .1, HY - .25, S.HZ + .003), (-pi / 2, 0, 1.4 + pi))
    B = H(0); maya_at(B, CON, (HX, HY, .9), 'worried'); porch_hale(B, 'fake')
    B.cams(C(B, S, 'rules_cu', w=.34, lens=40, amt=.15), C(B, S, 'hall_back', w=.56, lens=28), C(B, S, 'glass', w=1.0, lens=45, amt=.25))
    B = H(1); maya_at(B, CON, FD_LOOK, 'scared'); porch_hale(B, 'menacing'); B.sfx(.05, 'stab', 1.0).sfx(.35, 'knock', .8); B.cams(C(B, S, 'glass', lens=60, amt=.3))


# ============================================================================ PART 1 – THE LIST
def part_a():
    mode(F, S, 0, 'room', 'night'); mode(F, S, 0, 'hall', 'lamp'); glow_clock()
    clock2([(0, '8:52'), (S_(18), '9:01'), (S_(20), '9:01'), (S_(22), '11:40')], 'room'); clock2([(0, '8:41'), (S_(12), '9:00'), (S_(20) + 2, '11:40')], 'hall')
    S.porchl.data.energy = 0; porch_flicker(F, S, 0, END, 50); street()
    S.FD_A = [(0, 0), (S_(4) - .2, 0), (S_(4) + .6, -1.1), (S_(4) + 2.6, -1.1), (S_(4) + 3.4, 0)]
    RULES.on(0, 999); RULES.hold(S_(2) + .3, hale, 'handR', (0, -.03, .04), (pi / 2, 0, 0)); RULES.hold(S_(3) + .5, maya, 'handR', (0, -.03, .05), (pi / 2, 0, 0))
    RULES.at(S_(6) - .3, (OH + HX + .1, HY - .25, S.HZ + .003), (-pi / 2, 0, 1.4 + pi))
    SCAR.on(S_(2), S_(4)); SCAR.hold(S_(2), hale, 'handR', (0, .0, .035), (0, 0, .3))
    HOLD_D.on(S_(12), 999); HOLD_D.hold(S_(12), theo, 'handR', (0, -.03, .05), (pi / 2, 0, 0))
    ph = mphone('ph_a', ('MRS. HALE', 'Still at the restaurant.', 'Is Theo asleep?', "DON'T OPEN THE DOOR."), '11:40'); ph.on(S_(27) + .3, END); phone_in(ph, S_(27) + .3, None)
    HM = (.25, 1.05)
    B = H(0); maya_at(B, (.3, -.6), (HM[0], HM[1], 1.5), 'happy'); B.p(hale, HM[0], HM[1], (.3, -.6, 1.5), None, 'worried'); B.look(hale, (.3, -.6, 1.6), 0, 1)
    B.cams(C(B, S, 'hall_back', w=.6, lens=28), C(B, S, 'hall_a', w=1.0))
    B = H(2); maya_at(B, (.3, -.6), (HM[0], HM[1], 1.5), 'neutral'); B.p(hale, HM[0], HM[1], (.3, -.6, 1.5), 'give', 'worried'); B.look(hale, (.3, -.6, 1.6), 0, 1)
    B.cams(C(B, S, 'hale_v', lens=30), C(B, S, 'hall_a', w=.8))
    B = H(3); maya_at(B, (.3, -.6), (HM[0], HM[1], 1.5), 'worried', 'phone'); B.p(hale, HM[0], HM[1], (.3, -.6, 1.5), None, 'scared'); B.look(hale, (.3, -.6, 1.6), 0, 1); B.cams(C(B, S, 'hale_v', lens=29, amt=.15))
    B = H(4); maya_at(B, (.3, -.6), FD_LOOK, 'worried', 'phone'); B.p(hale, HM[0], HM[1], FD_LOOK, None, 'worried', u1=.12); B.g(hale, .1, .5, .25, 3.0); B.on(hale)
    B.sfx(.15, 'creak', .7).sfx(.62, 'doorshut', .9).sfx(.7, 'lock', 1.0).sfx(.8, 'car', .8); B.cams(C(B, S, 'fd_open', lens=26), C(B, S, 'hall_a', w=.8))
    for i in (6, 7, 8, 9):
        B = H(i); maya_at(B, CON, (HX, HY, .9), 'worried'); B.cams(C(B, S, 'rules_cu', lens=40 + 4 * (i - 6), amt=.12) if i != 8 else C(B, S, 'fd_open', lens=30), *([C(B, S, 'rules_cu', w=.8, lens=50)] if i == 8 else []))
    B = H(10); maya_at(B, CON, (-.2, -1.2, 1.3), 'happy'); B.p(theo, -.2, -1.2, (CON[0], CON[1], 1.4), None, 'neutral'); B.look(theo, (CON[0], CON[1], 1.5), 0, 1); B.cams(C(B, S, 'hall_a'))
    B = H(11); maya_at(B, CON, (-.2, -1.2, 1.3), 'neutral'); B.p(theo, -.2, -1.2, (CON[0], CON[1], 1.4), None, 'neutral'); B.look(theo, (CON[0], CON[1], 1.5), 0, 1); B.cams(C(B, S, 'hall_eli2', lens=29))
    S.HEPOS, S.HEFACE = (-.2, -1.2), CON
    B = R(12); theo_bed(B, 'tired', pose='phone'); maya_at(B, (-.3, 1.2), (EX, EY, .9), 'happy'); B.cams(C(B, S, 'room_wide'), C(B, S, 'drawings', w=.9))
    B = R(13); theo_bed(B, 'worried', pose='phone'); maya_at(B, (-.3, 1.2), (EX, EY, .9), 'neutral'); B.cams(C(B, S, 'drawings', lens=40, amt=.2), C(B, S, 'eli_ms', w=.9))
    B = R(15); theo_bed(B, 'scared', (-.15, .35, 1.4), pose='phone'); maya_at(B, (-.3, 1.2), (EX, EY, .9), 'worried'); B.cams(C(B, S, 'eli_ms', lens=29))
    B = R(16); theo_bed(B, 'sad', (1.8, -.1, 1.5)); kneel_m(B, 'worried'); B.cams(C(B, S, 'two'), C(B, S, 'eli_ms', w=.9, lens=32))
    B = R(17); theo_bed(B, 'neutral', (KN_BED[0], KN_BED[1], .9)); kneel_m(B, 'neutral'); B.cams(C(B, S, 'two_cu', lens=29))
    B = R(18); theo_bed(B, 'neutral'); kneel_m(B, 'worried', CLK_LOOK); B.cams(C(B, S, 'clk_cu', lens=45, amt=.2))
    B = R(19); theo_bed(B, 'happy'); kneel_m(B, 'neutral'); B.cams(C(B, S, 'two'), C(B, S, 'eli_ms', w=.9))
    B = H(20); maya_at(B, CON, (-.6, .3, 1.0), 'tired', pose='phone'); B.cams(C(B, S, 'hall_back', lens=26), C(B, S, 'hall_a', w=.8))
    B = H(22); maya_at(B, MH, FD_LOOK, 'shock'); B.sfx(.25, 'keys', 1.0); B.cams(C(B, S, 'fd_open', lens=30, amt=.2))
    B = H(23); maya_at(B, MH, FD_LOOK, 'scared'); porch_hale(B); B.sfx(.0, 'lockturn', 1.0).sfx(.4, 'chain', 1.0); B.cams(C(B, S, 'chain', lens=40, amt=.15))
    B = H(24); maya_at(B, MH, FD_LOOK, 'scared'); porch_hale(B); B.cams(C(B, S, 'glass', amt=.15), C(B, S, 'hall_a', w=.8))
    B = H(25); maya_at(B, MH, FD_LOOK, 'scared'); porch_hale(B); B.cams(C(B, S, 'acu'))
    B = H(27); maya_at(B, MH, (MH[0], MH[1] - .3, 1.0), 'worried', pose='phone'); porch_hale(B); B.sfx(.0, 'buzz', .9); B.cams(C(B, S, 'hall_a'))
    B = H(28); maya_at(B, MH, (MH[0], MH[1] - .3, 1.0), 'shock', pose='phone'); porch_hale(B, 'menacing'); B.sfx(.6, 'stab', 1.0)
    B.cams(C(B, S, 'phone_m', amt=.15), C(B, S, 'glass', w=.9, lens=40))
    # extra lines
    B = H(1); maya_at(B, (.3, -.6), (HM[0], HM[1], 1.5), 'happy'); B.p(hale, HM[0], HM[1], (.3, -.6, 1.5), None, 'worried'); B.look(hale, (.3, -.6, 1.6), 0, 1); B.cams(C(B, S, 'hale_v', lens=29))
    B = H(5); maya_at(B, (.3, -.6), FD_LOOK, 'worried', 'phone'); B.cams(C(B, S, 'fd_open', lens=28, amt=.15), C(B, S, 'acu', w=.9))
    B = R(14); theo_bed(B, 'worried', pose='phone'); maya_at(B, (-.3, 1.2), (-1.2, 1.97, 1.6), 'worried'); B.cams(C(B, S, 'drawings', lens=28, amt=.12))
    B = H(21); maya_at(B, CON, (-.6, .3, 1.0), 'tired', pose='phone'); B.sfx(.0, 'tv', .5); B.cams(C(B, S, 'hall_back', lens=28, amt=.12), C(B, S, 'hall_a', w=.9))
    B = H(26); maya_at(B, MH, FD_LOOK, 'worried', 'reachR'); porch_hale(B); B.cams(C(B, S, 'chain', lens=42, amt=.2))


# ============================================================================ PART 2 – HOME EARLY
def part_b():
    mode(F, S, 0, 'room', 'night'); mode(F, S, 0, 'hall', 'night'); glow_clock()
    clock2([(0, '11:41'), (S_(15), '11:44')], 'room'); clock2([(0, '11:41')], 'hall')
    S.porchl.data.energy = 0; porch_flicker(F, S, 0, END, 50); street()
    p1 = mphone('ph_b1', ('MRS. HALE', 'Still at the restaurant.', "DON'T OPEN THE DOOR."), '11:41'); p1.on(0, S_(1)); p1.on(S_(7), S_(8)); phone_in(p1, 0, None)
    p2 = mphone('ph_b2', ('MRS. HALE', "Don't let it see", 'your face.', 'Go to Theo. NOW.'), '11:44'); p2.on(S_(8), S_(9)); phone_in(p2, S_(8), None)
    HOLD_D.on(S_(14), 999); HOLD_D.hold(S_(14), theo, 'handR', (0, -.03, .05), (pi / 2, 0, 0))
    drapes(S_(26) + .2, S_(26) + 1.4); drape_shadow(S_(26) + 1.0, S_(26) + 1.6, 999)
    HOLD_D.at(S_(20) - .1, (OR - 1.0, .47, A.surface_z(OR - 1.0, .47, z0=1.2) + .004), (-pi / 2, 0, 0))
    wl = city.point(c, (OR + 3.2, -.1, 2.4), 0, (.6, .7, 1), .8, True); F.kf(wl.data, 'energy', [(0, 40), (S_(24), 90)], const=True)   # moon behind the shape
    S.KN = []
    B = H(0); maya_at(B, MH, FD_LOOK, 'scared', pose='phone'); porch_hale(B); B.cams(C(B, S, 'glass', w=.5, lens=38), C(B, S, 'hall_a', w=1.0))
    B = H(1); maya_at(B, MH, FD_LOOK, 'scared'); porch_hale(B); B.cams(C(B, S, 'chain', lens=38, amt=.12), C(B, S, 'acu', w=.9))
    B = H(3); maya_at(B, MH, FD_LOOK, 'scared'); porch_hale(B); B.cams(C(B, S, 'glass', amt=.2))
    B = H(4); maya_at(B, MH, FD_LOOK, 'worried'); porch_hale(B); B.cams(C(B, S, 'glass', lens=45, amt=.2))
    B = H(5); maya_at(B, MH, FD_LOOK, 'scared'); porch_hale(B, 'fake', 'frozenpose'); B.cams(C(B, S, 'glass', lens=55, amt=.25))
    B = H(7); maya_at(B, MH, (MH[0], MH[1] - .3, 1.0), 'worried', pose='phone'); porch_hale(B); B.sfx(.3, 'type', .6); B.cams(C(B, S, 'phone_m'))
    B = H(8); maya_at(B, MH, (MH[0], MH[1] - .3, 1.0), 'scared', pose='phone'); porch_hale(B); B.sfx(.0, 'buzz', .8); B.cams(C(B, S, 'phone_m', lens=50, amt=.15))
    B = H(9); B.p(maya, MH[0], MH[1], FD_LOOK, None, 'scared'); B.g(maya, .05, 1, MH[0] + .15, MH[1] - 1.2, back=True); porch_hale(B); B.cams(C(B, S, 'hall_back', lens=26))
    B = H(10); maya_at(B, (MH[0] + .15, MH[1] - 1.2), FD_LOOK, 'scared'); porch_hale(B); B.sfx(.0, 'keys', 1.0).sfx(.5, 'keys', 1.0); B.cams(C(B, S, 'chain', lens=45, amt=.2))
    B = H(11); maya_at(B, (MH[0] + .15, MH[1] - 1.2), FD_LOOK, 'shock'); porch_hale(B, 'menacing'); B.cams(C(B, S, 'glass', lens=50, amt=.2))
    B = H(12); maya_at(B, (MH[0] + .15, MH[1] - 1.2), FD_LOOK, 'shock'); porch_hale(B, 'menacing'); B.sfx(.2, 'stab', .9); B.cams(C(B, S, 'acu', amt=.2))
    B = R(14); B.p(maya, 1.2, -1.7, (EX, EY, 1.0), None, 'scared'); B.g(maya, .05, .6, -.3, 1.2); B.on(maya); theo_bed(B, 'scared', (1.2, -1.7, 1.4), pose='phone')
    B.sfx(.0, 'steps', .7).sfx(.55, 'doorshut', .8); bdoor_keys(F, S, [(0, .9), (S_(14) + .5, .9), (S_(14) + 1.0, 0)]); B.cams(C(B, S, 'door_room', lens=26), C(B, S, 'room_wide', w=.9))
    def pair(B, mex='scared', tex='worried', tlook=None):
        maya_at(B, (-.3, 1.2), (EX, EY, .9), mex); theo_bed(B, tex, tlook or (-.3, 1.2, 1.5), pose='phone'); return B
    B = R(15); pair(B); B.cams(C(B, S, 'eli_ms', lens=29))
    B = R(16); pair(B); B.cams(C(B, S, 'room_wide2', lens=30))
    B = R(17); pair(B, 'worried', 'sad'); B.cams(C(B, S, 'eli_ms', lens=32))
    B = R(18); pair(B, 'shock', 'sad'); B.cams(C(B, S, 'eli_cu', lens=29, amt=.15))
    B = R(19); pair(B, 'worried', 'sad'); B.cams(C(B, S, 'room_wide2', lens=36))
    B = R(20); pair(B, 'scared', 'sad'); B.cams(C(B, S, 'drw_hand', lens=40, amt=.2))
    B = R(21); pair(B, 'shock', 'sad'); B.sfx(.3, 'stab', .8); B.cams(C(B, S, 'drw_hand', lens=55, amt=.25))
    def win(B, mex, tex): maya_at(B, (-.3, 1.2), (1.8, -.1, 1.5), mex); theo_bed(B, tex, (1.8, -.1, 1.5), pose='phone'); return B
    B = R(24); win(B, 'shock', 'scared'); B.sfx(.3, 'tap', 1.0).sfx(.55, 'tap', 1.0).sfx(.8, 'tap', 1.0); B.cams(C(B, S, 'eli_ms', lens=30, amt=.15))
    B = R(25); win(B, 'scared', 'scared'); B.sfx(.2, 'tap', .9).sfx(.45, 'tap', .9).sfx(.7, 'tap', .9); B.cams(C(B, S, 'room_wide2', lens=30, amt=.2))
    B = R(26); maya_at(B, (-.3, 1.2), (1.8, -.1, 1.5), 'scared'); B.g(maya, .0, .3, 1.35, -.1); B.p(maya, 1.35, -.1, (1.8, -.1, 1.5), 'reachR', None, u=.3, on=False); B.on(maya); theo_bed(B, 'scared', (1.8, -.1, 1.5), pose='phone')
    B.sfx(.35, 'curtain', 1.0); B.cams(C(B, S, 'room_wide2', lens=24), C(B, S, 'room_wide', w=.9, lens=26))
    B.p(other, WIN_OUT[0], WIN_OUT[1], (0, -.1, 1.5), None, 'shut', u=.4); B.look(other, (0, -.1, 1.5), .4, 1)
    for i in (27, 28):
        B = R(i); maya_at(B, (1.35, -.1), (1.8, -.1, 1.5), 'shock'); theo_bed(B, 'scared', (1.8, -.1, 1.5), pose='phone'); B.p(other, WIN_OUT[0], WIN_OUT[1], (0, -.1, 1.5), None, 'shut'); B.look(other, (0, -.1, 1.5), 0, 1)
        B.cams(C(B, S, 'window', lens=24 + 2 * (i - 27), amt=.15))
    B = R(30); maya_at(B, (1.35, -.1), (EX, EY, 1.0), 'scared'); theo_bed(B, 'worried', (1.35, -.1, 1.5), pose='phone'); B.p(other, WIN_OUT[0], WIN_OUT[1], (0, -.1, 1.5), None, 'shut'); B.cams(C(B, S, 'eli_cu', lens=29))
    B = R(31); theo_bed(B, 'scared', (1.35, -.1, 1.5), pose='phone'); maya_at(B, (1.35, -.1), (EX, EY, 1.0), 'shock'); B.p(other, WIN_OUT[0], WIN_OUT[1], (0, -.1, 1.5), None, 'shut')
    B.sfx(.3, 'stab', 1.0); B.cams(C(B, S, 'eli_cu', lens=29, amt=.2), C(B, S, 'window', w=.8, lens=28))
    # extra lines
    B = H(2); maya_at(B, MH, FD_LOOK, 'scared'); porch_hale(B); B.cams(C(B, S, 'acu', lens=29, amt=.12))
    B = H(6); maya_at(B, MH, FD_LOOK, 'scared'); porch_hale(B, 'fake', 'frozenpose'); B.cams(C(B, S, 'glass', lens=60, amt=.2))
    B = H(13); maya_at(B, (MH[0] + .15, MH[1] - 1.2), FD_LOOK, 'shock'); porch_hale(B, 'menacing'); B.cams(C(B, S, 'acu', lens=29, amt=.15))
    B = R(22); pair(B, 'worried', 'sad'); B.cams(C(B, S, 'eli_ms', lens=29))
    B = R(23); pair(B, 'scared', 'sad'); B.cams(C(B, S, 'eli_cu', lens=29, amt=.15))
    B = R(29); maya_at(B, (1.35, -.1), (EX, EY, 1.0), 'worried'); theo_bed(B, 'sad', (1.35, -.1, 1.5), pose='phone'); B.p(other, WIN_OUT[0], WIN_OUT[1], (0, -.1, 1.5), None, 'shut'); B.cams(C(B, S, 'eli_cu', lens=29))


# ============================================================================ PART 3 – HIDE AND SEEK
def part_c():
    mode(F, S, 0, 'room', 'night'); mode(F, S, 0, 'hall', 'night'); glow_clock(); T5 = S_(7) + 1.2; lights_out(T5)
    clock2([(0, '11:46'), (S_(7), '11:50')], 'room')
    drapes(-2, -1); drape_shadow(0, 0, S_(1) + .8); S.porchl.data.energy = 0
    RULES.on(S_(3), END); RULES.at(S_(3), (OR - .16, -.74, A.surface_z(OR - .16, -.74, z0=.5) + .003), (-pi / 2, 0, .35)); RULES5.on(S_(4), END); RULES5.at(S_(4), (OR - .02, -.66, A.surface_z(OR - .02, -.66, z0=.5) + .006), (-pi / 2, 0, .2))
    emis(LED, [(0, 0), (S_(29) + .3, 4.0)]); ROB.on(0, 999)
    bdoor_keys(F, S, [(0, 0), (S_(21) + .1, 0), (S_(21) + 1.2, .45), (S_(31) + .1, .45), (S_(31) + .8, 1.1)])
    ARM.on(S_(22), S_(29)); ARM.fn(S_(22), lambda t, st: (Vector((OR + 1.56 + .07 * min(1, max(0, (t - S_(22)) / 2.2)) + .01 * math.sin(t * 3), -1.96 + .15 * min(1, max(0, (t - S_(22)) / 2.2)), 1.2 + .06 * min(1, max(0, (t - S_(23)) / 2)))), Euler((0, 0, -.5)).to_quaternion(), 1.0))
    hl = city.point(c, (OR + 1.25, -2.6, 2.0), 0, (.55, .65, 1), .6, True); F.kf(hl.data, 'energy', [(0, 0), (S_(10), 120)], const=True)   # cold moonlight in the hall behind the door
    B = R(0); win_l = (1.8, -.1, 1.5); maya_at(B, (1.35, -.1), win_l, 'scared'); theo_bed(B, 'scared', win_l, pose='phone'); B.p(other, WIN_OUT[0], WIN_OUT[1], (0, -.1, 1.5), None, 'shut', u1=.5)
    B.cams(C(B, S, 'window', w=.6, lens=42), C(B, S, 'room_wide2', w=1.0))
    B = R(1); maya_at(B, (1.35, -.1), win_l, 'worried'); theo_bed(B, 'worried', win_l, pose='phone'); B.cams(C(B, S, 'window', lens=36, amt=.1))
    B = R(3); hide(B, 'worried', 'worried', (-.1, -.72, 0)); B.ex(maya, 'worried'); B.cams(C(B, S, 'hide_w'), C(B, S, 'rules_m', w=.9))
    B = R(4); hide(B, 'worried', 'worried', look=(-.1, -.72, 0)); B.cams(C(B, S, 'rules_m', lens=45, amt=.2))
    B = R(5); hide(B, 'scared', 'worried', look=(-.1, -.72, 0)); B.cams(C(B, S, 'rules_m', lens=55, amt=.25))
    B = R(7); hide(B, 'scared', 'scared'); B.sfx(.45, 'lightsout', 1.0); B.cams(C(B, S, 'clk_cu', lens=45), C(B, S, 'hide_w', w=.9))
    B = R(8); hide(B, 'scared', 'scared'); B.cams(C(B, S, 'hide_cu'))
    B = R(10); hide(B, 'scared', 'scared'); B.sfx(.2, 'creak', .7); B.cams(C(B, S, 'door_room', lens=26, amt=.1))
    B = R(11); hide(B, 'shock', 'scared'); B.cams(C(B, S, 'hide_cu', lens=29, amt=.15))
    B = R(12); hide(B, 'scared', 'scared'); B.sfx(.0, 'stepswet', 1.0); B.cams(C(B, S, 'door_room', lens=36, amt=.15))
    B = R(13); hide(B, 'scared', 'scared'); B.cams(C(B, S, 'hide_w', lens=26))
    for i in (14, 15, 16):
        B = R(i); hide(B, 'scared', 'scared'); B.cams(C(B, S, 'door_room', lens=30 + 6 * (i - 14), amt=.15) if i != 15 else C(B, S, 'hide_cu', amt=.12))
    B = R(18); hide(B, 'scared', 'cry', (HIDE_M[0], HIDE_M[1], 1.0)); B.cams(C(B, S, 'hide_cu', lens=29, amt=.15))
    B = R(19); hide(B, 'scared', 'cry'); B.cams(C(B, S, 'door_room', lens=40, amt=.2))
    B = R(20); hide(B, 'shock', 'scared'); B.sfx(.4, 'stab', .8); B.cams(C(B, S, 'door_room', lens=44, amt=.2))
    B = R(21); hide(B, 'shock', 'scared'); B.sfx(.1, 'creak', 1.0); B.cams(C(B, S, 'door_room', lens=30, amt=.15))
    B = R(22); hide(B, 'scared', 'scared'); B.cams(C(B, S, 'arm', amt=.15))
    B = R(23); hide(B, 'scared', 'scared'); B.cams(C(B, S, 'arm', lens=45, amt=.2))
    B = R(25); hide(B, 'scared', 'scared'); B.cams(C(B, S, 'hide_cu', lens=29, amt=.1))
    B = R(26); hide(B, 'scared', 'scared'); B.sfx(.2, 'click', 1.0).sfx(.45, 'click', 1.0); B.cams(C(B, S, 'arm', lens=55, amt=.2))
    B = R(27); hide(B, 'scared', 'scared'); B.p(other, 1.25, -2.6, (HIDE_M[0], HIDE_M[1], 1.0), None, 'shut'); B.sfx(.2, 'breath2', 1.0); B.cams(C(B, S, 'door_room', lens=30, amt=.12), C(B, S, 'hide_cu', w=.8))
    B = R(29); hide(B, 'shock', 'shock', ROBOT_POS + (0,)); B.p(other, 1.25, -2.6, (HIDE_M[0], HIDE_M[1], 1.0), None, 'shut'); B.sfx(.35, 'beep', 1.0); B.cams(C(B, S, 'robot', amt=.2))
    B = R(30); hide(B, 'shock', 'shock', ROBOT_POS + (0,)); B.p(other, 1.25, -2.6, (ROBOT_POS[0], ROBOT_POS[1], 0), None, 'shut'); B.look(other, (ROBOT_POS[0], ROBOT_POS[1], 0), 0, 1); B.cams(C(B, S, 'door_room', lens=34, amt=.2))
    B = R(31); hide(B, 'shock', 'shock', (1.2, -1.6, 1.8)); B.p(other, 1.25, -2.6, (ROBOT_POS[0], ROBOT_POS[1], 0), None, 'shut'); B.g(other, .3, 1, 1.15, -1.5); B.sfx(.3, 'stepswet', 1.0).sfx(.8, 'stab', 1.0)
    B.cams(C(B, S, 'door_room', lens=28, amt=.15))
    # extra lines
    B = R(2); maya_at(B, (1.35, -.1), (EX, EY, 1.0), 'worried'); theo_bed(B, 'sad', (1.35, -.1, 1.5), pose='phone'); B.cams(C(B, S, 'eli_cu', lens=29))
    B = R(6); hide(B, 'scared', 'worried', look=(-.1, -.72, 0)); B.cams(C(B, S, 'rules_m', lens=60, amt=.2))
    B = R(9); hide(B, 'scared', 'scared'); B.cams(C(B, S, 'hide_cu', lens=29))
    B = R(17); hide(B, 'scared', 'cry'); B.cams(C(B, S, 'hide_cu', lens=29, amt=.15))
    B = R(24); hide(B, 'scared', 'scared'); B.cams(C(B, S, 'arm', lens=60, amt=.2))
    B = R(28); hide(B, 'scared', 'scared'); B.p(other, 1.25, -2.6, (HIDE_M[0], HIDE_M[1], 1.0), None, 'shut'); B.sfx(.1, 'breath2', 1.0); B.cams(C(B, S, 'door_room', lens=34, amt=.15))


# ============================================================================ PART 4 – MIDNIGHT
def part_d():
    mode(F, S, 0, 'room', 'night'); mode(F, S, 0, 'hall', 'night'); lights_out(0); TL = S_(12) + .3
    for ob in (RM.fill, RM.fairy, RM.night): F.kf(ob.data, 'energy', [(TL, {RM.fill: 14, RM.fairy: 6, RM.night: 4}[ob])], const=True)
    for ob, e in ((HL.moon, 160), (HL.fill, 14), (HL.lamp, 40), (HL.night, 3)): F.kf(ob.data, 'energy', [(TL, e)], const=True)
    emis(M_('clkred'), [(0, 9.0)]); m = M_('clkred')
    if m: F.kf(m.node_tree, 'nodes["Principled BSDF"].inputs["Base Color"].default_value', [(0, 1.0)], idx=0, const=True)
    clock2([(0, '11:58'), (S_(7), '12:00')], 'room'); clock2([(0, '12:00'), (S_(15), '12:04')], 'hall')
    drapes(-2, -1); S.porchl.data.energy = 0; street(); porch_flicker(F, S, S_(14), END, 50)
    bdoor_keys(F, S, [(0, 1.1)]); floor_fill('room', (.4, -.8), 0, S_(12), 30)
    emis(LED, [(0, 4.0), (S_(3) + 1.0, 0)]); ROB.on(0, 999); ROB.hold(S_(2), other, 'handR', (0, -.02, .06), (0, 0, 0)); ROB.at(S_(11), (0, 0, -300))
    cl = city.spot(c, (OR + 2.6, -1.5, 1.3), (-1, .6, 0), 0, (1, .95, .85), ang=.5, r=.1) if hasattr(city, 'spot') else None   # car headlights sweeping across the curtains
    if cl: F.kf(cl.data, 'energy', [(0, 0), (S_(10), 0), (S_(10) + .3, 260), (S_(10) + 2.0, 260), (S_(10) + 2.6, 0)])
    S.FD_A = [(0, 0), (S_(18) + .6, 0), (S_(18) + 1.6, -1.15), (S_(25), -1.15), (S_(25) + 1.4, 0)]
    pd = mphone('ph_d', ('MRS. HALE', "We're at the door.", '12:03 AM'), '12:03'); pd.on(S_(16), S_(17)); phone_in(pd, S_(16), None)
    B = R(0); hide(B, 'scared', 'scared'); B.p(other, 1.15, -1.5, (ROBOT_POS[0], ROBOT_POS[1], 0), None, 'shut'); B.cams(C(B, S, 'room_wide2', w=.6, lens=24), C(B, S, 'hide_w', w=1.0))
    B = R(1); hide(B, 'scared', 'scared', (ROBOT_POS[0], ROBOT_POS[1], .5)); B.p(other, 1.15, -1.5, (ROBOT_POS[0], ROBOT_POS[1], 0), None, 'shut'); B.g(other, .05, .9, ROBOT_POS[0] + .3, ROBOT_POS[1] - .3)
    B.sfx(.05, 'stepswet', 1.0); B.cams(C(B, S, 'hide_w', lens=26), C(B, S, 'robot', w=.9, lens=30))
    RB = (ROBOT_POS[0] + .3, ROBOT_POS[1] - .3)
    B = R(2); hide(B, 'scared', 'scared', (RB[0], RB[1], 1.0)); B.p(other, RB[0], RB[1], (ROBOT_POS[0], ROBOT_POS[1], 0), 'bend', 'shut', u1=.4); B.p(other, RB[0], RB[1], (HIDE_M[0], HIDE_M[1], 1.0), 'holdR', None, u=.4, on=False); B.on(other)
    B.cams(C(B, S, 'hide_w', lens=26, amt=.15), C(B, S, 'room_wide', w=.9, lens=26))
    B = R(3); hide(B, 'shock', 'shock', (RB[0], RB[1], 1.4)); B.p(other, RB[0], RB[1], (HIDE_M[0], HIDE_M[1], 1.0), 'holdR', 'shut'); B.sfx(.3, 'crunch', 1.0); B.cams(C(B, S, 'room_wide2', lens=34, amt=.2))
    B = R(4); hide(B, 'scared', 'cry', (RB[0], RB[1], 1.4)); B.p(other, RB[0], RB[1], (HIDE_M[0], HIDE_M[1], 1.0), None, 'shut'); B.sfx(.0, 'breath2', .9); B.cams(C(B, S, 'hide_cu', lens=29, amt=.12))
    B = R(6); hide(B, 'scared', 'scared'); B.p(other, RB[0], RB[1], (HIDE_M[0], HIDE_M[1], 1.0), None, 'shut'); B.sfx(.2, 'chime', 1.0); B.cams(C(B, S, 'room_wide', lens=28))
    B = R(7); hide(B, 'scared', 'scared'); B.p(other, RB[0], RB[1], (HIDE_M[0], HIDE_M[1], 1.0), None, 'shut'); B.sfx(.0, 'chimes', 1.0); B.cams(C(B, S, 'clk_cu', lens=45, amt=.2), C(B, S, 'hide_w', w=.9))
    B = R(8); hide(B, 'scared', 'scared'); B.p(other, RB[0], RB[1], (HIDE_M[0], HIDE_M[1], 1.0), None, 'shut'); B.cams(C(B, S, 'clk_cu', lens=50, amt=.25))
    B = R(9); hide(B, 'scared', 'scared'); B.p(other, RB[0], RB[1], (1.8, -.1, 1.6), None, 'shut'); B.look(other, (1.8, -.1, 1.6), .2, 1); B.cams(C(B, S, 'room_wide2', lens=28, amt=.15))
    B = R(10); hide(B, 'worried', 'scared', (1.8, -.1, 1.4)); B.p(other, RB[0], RB[1], (1.8, -.1, 1.6), None, 'shut'); B.sfx(.0, 'car', .9); B.cams(C(B, S, 'hide_w', lens=28, amt=.1))
    B = R(11); hide(B, 'shock', 'shock', (RB[0], RB[1], 1.4)); B.p(other, RB[0], RB[1], (1.8, -.1, 1.6), None, 'shut', u1=.35); B.sfx(.35, 'whoosh', .8); B.cams(C(B, S, 'hide_w', lens=26))
    B = R(12); hide(B, 'cry', 'cry'); B.sfx(.3, 'lightson', .8); B.cams(C(B, S, 'room_wide2', lens=24), C(B, S, 'hide_cu', w=.9, lens=29))
    B = H(14); maya_at(B, MH, FD_LOOK, 'worried'); B.p(theo, MH[0] - .45, MH[1] - .3, FD_LOOK, None, 'sad'); B.sfx(.2, 'keys', 1.0).sfx(.55, 'chain', .8); B.cams(C(B, S, 'chain', lens=38, amt=.15), C(B, S, 'hall_a', w=.9))
    B = H(15); maya_at(B, MH, FD_LOOK, 'worried'); B.p(theo, MH[0] - .45, MH[1] - .3, FD_LOOK, None, 'sad'); porch_hale(B, 'happy'); B.p(dad, OUT[0] + .5, OUT[1] + .2, (MH[0], MH[1], 1.5), None, 'neutral')
    B.cams(C(B, S, 'glass', lens=34, amt=.15))
    B = H(16); maya_at(B, MH, (MH[0], MH[1] - .3, 1.0), 'worried', pose='phone'); B.p(theo, MH[0] - .45, MH[1] - .3, FD_LOOK, None, 'sad'); porch_hale(B, 'happy'); B.sfx(.0, 'buzz', .8); B.cams(C(B, S, 'phone_m', amt=.15))
    B = H(17); maya_at(B, MH, FD_LOOK, 'worried'); B.p(theo, MH[0] - .45, MH[1] - .3, FD_LOOK, None, 'sad'); porch_hale(B, 'happy'); B.cams(C(B, S, 'glass', lens=34, amt=.15), C(B, S, 'acu', w=.9))
    B = H(18); maya_at(B, MH, FD_LOOK, 'worried', 'reachR', u1=.5); B.p(maya, MH[0], MH[1], FD_LOOK, None, None, u=.5, on=False); B.on(maya); B.p(theo, MH[0] - .45, MH[1] - .3, FD_LOOK, None, 'sad'); porch_hale(B, 'happy')
    B.p(dad, OUT[0] + .5, OUT[1] + .2, (MH[0], MH[1], 1.5), None, 'neutral'); B.sfx(.2, 'chain', 1.0).sfx(.45, 'creak', .8); B.cams(C(B, S, 'fd_open', lens=28, amt=.12))
    HI, DI = (.05, .95), (.6, 1.05)
    B = H(19); B.p(hale, OUT[0], OUT[1], (HI[0], HI[1], 1.4), None, 'happy'); B.g(hale, 0, .4, HI[0], HI[1]); B.p(hale, HI[0], HI[1], (-.1, -.3, 1.0), 'hug', 'happy', u=.45, on=False); B.on(hale)
    B.p(dad, OUT[0] + .5, OUT[1] + .2, (DI[0], DI[1], 1.4), None, 'happy'); B.g(dad, .05, .45, DI[0], DI[1]); B.p(theo, MH[0] - .45, MH[1] - .3, (HI[0], HI[1], 1.4), None, 'sad'); B.g(theo, .2, .5, -.05, .55)
    B.p(theo, -.05, .55, (HI[0], HI[1], 1.4), 'hug', 'cry', u=.55, on=False); B.on(theo); maya_at(B, (.55, -.35), (HI[0], HI[1], 1.5), 'tired'); S.HEPOS, S.HEFACE = (.55, -.35), HI
    B.cams(C(B, S, 'hall_back', lens=26), C(B, S, 'hall_a', w=.9))
    B = H(21); B.p(hale, HI[0], HI[1], (-.05, .55, 1.0), 'hug', 'happy'); B.p(theo, -.05, .55, (HI[0], HI[1], 1.4), 'hug', 'sad'); B.p(dad, DI[0], DI[1], (.55, -.35, 1.5), 'give', 'happy'); maya_at(B, (.55, -.35), (DI[0], DI[1], 1.6), 'tired', 'phone')
    B.cams(C(B, S, 'dad_v', lens=29))
    S.APOS, S.AFACE = (.55, -.35), FD_LOOK
    B = H(22); B.p(hale, HI[0], HI[1], (.55, -.35, 1.5), None, 'happy'); B.p(dad, DI[0], DI[1], (.55, -.35, 1.5), None, 'happy'); B.p(maya, .55, -.35, FD_LOOK, None, 'neutral'); B.g(maya, .05, .9, .3, 1.75)
    B.p(theo, -.05, .55, (.3, 1.75, 1.2), None, 'worried'); B.g(theo, .45, 1, .05, 1.45); B.cams(C(B, S, 'hall_back', lens=26))
    B = H(23); B.p(maya, .3, 1.75, (.05, 1.45, 1.0), None, 'worried'); B.look(maya, (.05, 1.45, .9), 0, 1); B.p(theo, .05, 1.45, (.3, 1.75, 1.5), 'reachR', 'scared'); B.look(theo, (.3, 1.75, 1.5), 0, 1)
    B.p(hale, HI[0] + .25, HI[1] - .5, (.3, 1.75, 1.5), None, 'happy'); B.p(dad, DI[0] + .25, DI[1] - .5, (.3, 1.75, 1.5), None, 'happy'); S.APOS, S.AFACE = (.3, 1.75), (.05, 1.45); B.cams(C(B, S, 'door_pair', amt=.15))
    B = H(24); B.p(maya, .3, 1.75, (HI[0] + .25, HI[1] - .5, 1.5), None, 'shock'); B.g(maya, .55, 1, .75, 2.6); B.p(theo, .05, 1.45, (.3, 1.75, 1.5), None, 'scared')
    B.p(hale, HI[0] + .25, HI[1] - .5, (.3, 1.75, 1.5), 'wave', 'happy'); B.p(dad, DI[0] + .25, DI[1] - .5, (.3, 1.75, 1.5), None, 'happy'); B.cams(C(B, S, 'hale_hands', amt=.15), C(B, S, 'door_pair', w=.9))
    B = H(25); B.p(hale, .1, 1.35, FD_LOOK, 'reachR', 'fake'); B.sfx(.1, 'doorshut', 1.0).sfx(.6, 'chain', 1.0); B.cams(C(B, S, 'porch_in', amt=.15))
    B = H(26); B.p(theo, .05, 1.6, (.75, 2.6, 1.5), None, 'scared'); B.look(theo, (.75, 2.6, 1.5), 0, 1); B.sfx(.0, 'stab', 1.0); B.cams(C(B, S, 'glass', lens=40, amt=.2))
    B = H(27); B.p(theo, .05, 1.6, (.75, 2.6, 1.5), 'reachR', 'cry'); B.look(theo, (.75, 2.6, 1.5), 0, 1); B.cams(C(B, S, 'porch_in', lens=40, amt=.15))
    B = H(28); B.p(theo, .05, 1.6, (.75, 2.6, 1.5), 'reachR', 'cry'); B.look(theo, (.75, 2.6, 1.5), 0, 1); B.cams(C(B, S, 'glass', lens=30, amt=.1))
    for i in (25, 26, 27, 28):
        B = H(i); B.p(maya, .75, 2.6, (.2, 1.5, 1.5), None, 'shock' if i < 28 else 'scared'); B.look(maya, (.2, 1.5, 1.6), 0, 1)
    # extra lines
    B = R(5); hide(B, 'scared', 'cry'); B.p(other, RB[0], RB[1], (HIDE_M[0], HIDE_M[1], 1.0), 'holdR', 'shut'); B.cams(C(B, S, 'hide_cu', lens=29, amt=.15))
    B = R(13); hide(B, 'cry', 'cry', (RB[0], RB[1], 0)); B.cams(C(B, S, 'robot', lens=36, amt=.15))
    ROB.at(S_(12), (OR + ROBOT_POS[0], ROBOT_POS[1], .03), (pi / 2, 0, .7))
    MONEY.on(S_(19), S_(21)); MONEY.hold(S_(19), dad, 'handR', (0, -.02, .04), (pi / 2, 0, 0))
    B = H(20); B.p(hale, HI[0], HI[1], (.55, -.35, 1.5), None, 'happy'); B.p(theo, -.05, .55, (.55, -.35, 1.4), None, 'sad'); B.p(dad, DI[0], DI[1], (.55, -.35, 1.5), 'holdR', 'neutral'); B.look(dad, (DI[0], DI[1] - .3, 1.1), 0, 1)
    maya_at(B, (.55, -.35), (DI[0], DI[1], 1.6), 'neutral'); B.cams(C(B, S, 'dad_v', lens=29, amt=.12))





dict(bsa=part_a, bsb=part_b, bsc=part_c, bsd=part_d, bsi1=part_i, bsi2=part_i, bsi3=part_i, bsi4=part_i)[KEY](); dust()
F.shots.sort(key=lambda x: x['t0'])
F.finish(); F.save(.0)
_w = bpy.context.scene.world; _v = _w.node_tree.nodes.get('FILM_FOG') if _w and _w.use_nodes else None
if _v:
    dv = _v.inputs['Density'].default_value
    room_t = sorted(set(round(x['f0'] / 24, 2) for x in F.shots if x.get('set') == 'hroom')); hall_t = sorted(set(round(x['f0'] / 24, 2) for x in F.shots if x.get('set') == 'hhall'))
    ev = sorted([(t, dv * 1.35) for t in room_t] + [(t, dv * .5) for t in hall_t])
    if ev: F.kf(_w.node_tree, 'nodes["FILM_FOG"].inputs["Density"].default_value', ev, const=True)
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
import json; json.dump([(x['f0'], x['f1'], x.get('mv'), x.get('set'), [round(v, 2) for v in x.get('pos', ())], x.get('lens')) for x in F.shots], open(os.path.join(F.dir, 'shots.json'), 'w'))
json.dump(HS.LOG, open(os.path.join(F.dir, 'assets_log.json'), 'w'), indent=0, default=str)
print('SHOTS', len(F.shots), 'END', END)
if os.environ.get('DBGPOS'):
    for fr in [int(v) for v in os.environ['DBGPOS'].split(',')]:
        for nm, a_ in (('maya', maya), ('theo', theo)):
            w = a_.world.get(fr)
            if w: print('POS', fr, nm, [round(v - (S.OR if v > 1000 else 0), 2) for v in w['head'].translation])
        for x in F.shots:
            if x['f0'] <= fr <= x['f1']: j = fr - x['f0']; print('CAM', fr, [round(v, 2) for v in x['pts'][min(j, len(x['pts']) - 1)]])
if os.environ.get('QC'):                                  # cloud QC stills (Cycles CPU, tiny): QC=270 [QCF=f1,f2..]
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('QCS', 6)); sc.cycles.device = 'CPU'; sc.render.use_motion_blur = False
    try: sc.render.compositor_device = 'CPU'
    except Exception: pass
    sc.render.use_compositing = False
    w = int(os.environ['QC']); sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, int(w * 16 / 9), 100
    fl = [int(x) for x in os.environ['QCF'].split(',')] if os.environ.get('QCF') else [x['f0'] + int((x['f1'] - x['f0']) * .6) for x in F.shots]
    od = '/tmp/qc/' + KEY; os.makedirs(od, exist_ok=True)
    for f in fl:
        sc.frame_set(f); sc.camera = [x['cam'] for x in F.shots if x['f0'] <= f][-1]; sc.render.filepath = os.path.join(od, 'f%05d.png' % f); bpy.ops.render.render(write_still=True)
    print('QC', len(fl))
