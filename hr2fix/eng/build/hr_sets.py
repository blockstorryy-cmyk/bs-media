# REALISTIC horror sets built from the local CC0 library (Poly Haven models / 2k PBR textures / HDRIs).
#   hroom : Eli's bedroom, small and PACKED, 3.6 x 4.0 m, h 2.6. Bed (head on back wall, left), nightstand, wardrobe (back wall, right; procedural so the leaf can open),
#           window on the right wall with sheer curtains that breathe, desk under a shelf, books, toys, clothes on the floor, rug, ceiling lamp, frames.
#   hhall : entrance hall, 3.2 x 6 m. Panelled front door (back wall y=+2), console table with the clock, coat hooks, shoes, runner, frames, plant, mirror.
# Coordinates: x is relative to O[set] (engine convention), y/z absolute. Asset fronts face -Y (Poly Haven convention) -> rz picks the facing.
import math, random, bpy
from math import pi
from mathutils import Vector
from core import *
import worlds
from worlds import O, SETS, PRE
import assets as A

O.update(hroom=30000, hhall=30600)
_night = (0.0, (1.1, .1, 2.6), (.6, .7, 1.0), .35, (.08, .1, .16), 30, 200, .1, (.05, .07, .12), (.06, .08, .14), (.05, .06, .1), .3)
PRE.update(hroom=_night, hhall=_night)
import os
ROOT = os.environ.get('BS_ASSETS', r'E:\BLOCK STORY\_assets')
LOG = []
MOVABLE_DOOR = False      # s307 sets True: the bedroom door is an animated prop there
KEEP = []          # (abs x, y, radius): hero-prop spots no clutter may cover (clocks etc.)
def _free(x, y): return all((x - kx) ** 2 + (y - ky) ** 2 > kr * kr for kx, ky, kr in KEEP)
FACE = dict(s=0.0, n=pi, e=-pi / 2, w=pi / 2)          # which way the asset front looks: s = toward -y (stands on the +y wall), w = toward +x? see below
# front looks toward -y with rz=0 ; rz=+pi/2 -> front looks toward +x ; rz=-pi/2 -> toward -x ; rz=pi -> toward +y
LOOK = {'-y': 0.0, '+x': pi / 2, '-x': -pi / 2, '+y': pi}


def _init():
    if A.ROOT is None: A.init(ROOT)


def put(c, cands, loc, look='-y', fit=None, jitter=0.0, name=None, z=None, seed=0, outdoor=False):
    """place the first library model matching cands; z=None -> on the floor (loc[2]); returns root or None"""
    aid = A.pick(cands, indoor=not outdoor)
    if not aid: LOG.append(('MISSING', cands)); print('ASSET MISSING', cands); return None
    r = random.Random(hash((aid, loc[0], loc[1], seed)) & 0xffff)
    rz = LOOK[look] if isinstance(look, str) else look
    o = A.place(c, aid, (loc[0], loc[1], loc[2] if z is None else z), rz=rz + r.uniform(-jitter, jitter), fit=fit, name=name)
    LOG.append((aid, tuple(round(v, 2) for v in loc))); return o


def on_top(c, cands, x, y, look='-y', fit=None, jitter=.25, seed=0, z0=1.6):
    if not _free(x, y): return None
    z = A.surface_z(x, y, z0=z0)
    return put(c, cands, (x, y, z + .002), look, fit, jitter, seed=seed)


def T():
    """texture set (falls back to engine textures if the library lacks a group)"""
    tx = {}
    def tex(key, words_list, size, tint=None, rm=1.0, fb=None):
        tid = None
        for w in words_list:
            r = A.tex_id(*w)
            if r: tid = r[0]; break
        tx[key] = A.pbr(tid, size, tint, rm) if tid else fb
        LOG.append(('TEX', key, tid))
    tex('wall', [('painted', 'wall'), ('plaster',), ('painted',)], 2.2, (.78, .80, .86), fb=mat('hr_wallfb', 'plaster', (.7, .72, .78)))
    tex('wall2', [('plaster',), ('painted', 'wall')], 2.4, (.86, .82, .74), fb=mat('hr_wall2fb', 'plaster', (.8, .76, .7)))
    tex('floor', [('wood', 'floor'), ('laminate',), ('planks',)], 2.0, fb=mat('hr_floorfb', 'wood', (.6, .45, .32)))
    tex('wood', [('fine', 'wood'), ('wood', 'table'), ('wood',)], 1.2, fb=mat('hr_woodfb', 'wood', (.45, .32, .22)))
    tex('woodp', [('painted', 'wood'), ('planks',), ('wood',)], 1.5, (.92, .9, .86), fb=mat('hr_woodpfb', 'wood', (.85, .82, .78)))
    tex('fabric', [('fabric',), ('denim',), ('cloth',)], .6, fb=mat('hr_fabfb', 'cloth', (.4, .42, .5)))
    tex('fabric2', [('fabric', 'pattern'), ('fabric',)], .5, (.55, .6, .78), fb=mat('hr_fab2fb', 'cloth', (.4, .45, .6)))
    tex('carpet', [('carpet',), ('rug',), ('fabric',)], 1.0, (.75, .62, .55), fb=mat('hr_carpfb', 'fur', (.6, .5, .45)))
    tex('leather', [('leather',)], .6, fb=mat('hr_leafb', 'cloth', (.3, .2, .15)))
    tex('metal', [('metal',)], .5, fb=mat('hr_metfb', 'metal', (.6, .6, .6), metal=.9))
    tex('tile', [('tiles',)], 1.2, fb=mat('hr_tilefb', 'plaster', (.8, .8, .8)))
    return tx


# ------------------------------------------------------------------------------------------------ helpers
def _cloth_plane(c, name, w, h, loc, rot, m, waves=(.03, 9), seg=(24, 40)):
    """sheer curtain: subdivided plane with folds (cos ripples) + a slow Wave modifier = it breathes"""
    me = bpy.data.meshes.new(name); nx, nz = seg; V = []; Fc = []
    for j in range(nz + 1):
        for i in range(nx + 1):
            u = i / nx; v = j / nz; x = (u - .5) * w; z = -v * h
            y = waves[0] * math.cos(u * waves[1] * 2 * pi) * (1 - .3 * v)
            V.append((x, y, z))
    for j in range(nz):
        for i in range(nx): a = j * (nx + 1) + i; Fc.append((a, a + 1, a + nx + 2, a + nx + 1))
    me.from_pydata(V, [], Fc); me.uv_layers.new(name='UV')
    uvl = me.uv_layers['UV'].data
    for p in me.polygons:
        for li in p.loop_indices:
            vx, vy, vz = V[me.loops[li].vertex_index]; uvl[li].uv = (vx, vz)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); o = bpy.data.objects.new(name, me); c.objects.link(o); o.location = loc; o.rotation_euler = rot
    wv = o.modifiers.new('breath', 'WAVE'); wv.use_x = True; wv.use_y = False; wv.height = .012; wv.width = .9; wv.narrowness = 1.2; wv.speed = .006; wv.use_normal = True
    return o


def sheer():
    m = bpy.data.materials.new('hr_sheer'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (.82, .84, .88, 1); bs.inputs['Roughness'].default_value = .8
    bs.inputs['Transmission Weight'].default_value = .55; bs.inputs['Alpha'].default_value = .72
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    for a in ('use_transparent_shadow',):
        try: setattr(m, a, True)
        except Exception: pass
    return m


def glassm():
    m = bpy.data.materials.new('hr_glass'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (.9, .95, 1, 1); bs.inputs['Roughness'].default_value = .02; bs.inputs['Transmission Weight'].default_value = 1.0
    bs.inputs['Alpha'].default_value = .18
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    for a in ('use_transparent_shadow',):
        try: setattr(m, a, True)
        except Exception: pass
    return m


def dust(c, name, center, size, n=260, seed=3):
    """floating dust motes (tiny lit specks) drifting slowly - visible where the moon beam hits"""
    r = random.Random(seed); me = bpy.data.meshes.new(name); V = []; Fc = []
    for k in range(n):
        x, y, z = (center[i] + r.uniform(-size[i] / 2, size[i] / 2) for i in range(3)); s = r.uniform(.0012, .0026)
        b = len(V); V += [(x - s, y, z), (x + s, y, z), (x, y, z + s), (x, y + s * .5, z - s)]; Fc += [(b, b + 1, b + 2), (b, b + 1, b + 3), (b + 1, b + 2, b + 3), (b, b + 2, b + 3)]
    me.from_pydata(V, [], Fc); m = bpy.data.materials.new(name + '_m'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (.9, .9, .88, 1); bs.inputs['Roughness'].default_value = .5; me.materials.append(m)
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    o.animation_data_create(); ac = bpy.data.actions.new(name + 'a'); o.animation_data.action = ac
    for i, amp in enumerate((.05, .04, .06)):
        fc = ac.fcurve_ensure_for_datablock(o, 'location', index=i); md = fc.modifiers.new('NOISE'); md.scale = 90 + 20 * i; md.strength = amp * 2; md.phase = seed * 7 + i
    return o


def books_row(b, x0, y, z, n, axis='x', seed=1, depth=.17, face='-y', m=None):
    """procedural spines with PBR fabric/leather variations (fills shelves densely)"""
    r = random.Random(seed); pos = 0.0
    cols = ['#6a2a24', '#24384a', '#2e4a2e', '#7a6a4a', '#3a2a40', '#8a7a60', '#1e1e22', '#5a3a22', '#a08050', '#304050']
    for k in range(n):
        t = r.uniform(.018, .045); h = r.uniform(.17, .27); lean = r.uniform(-.06, .06) if r.random() < .15 else 0
        mm = mat('hr_bk%d' % (k % 10), 'cloth', hexc(cols[(k + seed) % 10]), .7)
        if axis == 'x': b.box((t, depth, h), (x0 + pos + t / 2, y, z + h / 2), mm, rot=(0, lean, 0), bev=.003, guard=False)
        else: b.box((depth, t, h), (x0, y + pos + t / 2, z + h / 2), mm, rot=(lean, 0, 0), bev=.003, guard=False)
        pos += t + .002
    return pos


def scatter(c, rects, pools, n, seed, hr=(.06, .2), floor=False, mind=.16):
    """drop n DIFFERENT small library props at random points of the rects (x0,y0,x1,y1,ray_z0), on whatever surface is there.
    Keeps distance between items, skips spots where the surface is the floor unless floor=True."""
    r = random.Random(seed); used = set(l[0] for l in LOG); got = []; tries = 0
    ids = []
    for p in pools: ids += [a for a in A.find(cats=p) if a not in used and A.indoor_ok(a) and not A.is_flat(a) and A.CAT[a].get('dimensions_mm') and max(A.CAT[a]['dimensions_mm'][:3] if isinstance(A.CAT[a]['dimensions_mm'], list) else [400]) < 600]
    r.shuffle(ids)
    while ids and len(got) < n and tries < n * 12:
        tries += 1; x0, y0, x1, y1, z0 = r.choice(rects); x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if any((x - gx) ** 2 + (y - gy) ** 2 < mind * mind for gx, gy in got) or not _free(x, y): continue
        z = A.surface_z(x, y, z0=z0)
        if not floor and z < .05: continue
        aid = ids.pop(); h = r.uniform(*hr)
        try: A.place(c, aid, (x, y, z + .002), rz=r.uniform(0, 2 * pi), fit=('h', h))
        except Exception as e: print('scatter fail', aid, e); continue
        got.append((x, y)); LOG.append((aid, (round(x, 2), round(y, 2))))
    print('SCATTER', seed, len(got)); return got


# ------------------------------------------------------------------------------------------------ BEDROOM
def hroom(F, c):
    _init(); tx = T(); o = O['hroom']; KEEP.append((o - .3, 1.62, .2)); S = type('S', (), {})(); S.o = o; b = MB('hroom', 71); r = random.Random(71)
    XL, XR, YF, YB, H = -1.8, 1.8, -2.0, 2.0, 2.55
    # shell: floor planks, ceiling, walls (window hole on the right wall), skirting + crown, door frame on the front wall
    b.box((XR - XL + .4, YB - YF + .4, .1), (o, 0, -.05), tx['floor'], bev=0, guard=False)
    b.box((XR - XL + .4, YB - YF + .4, .1), (o, 0, H + .05), tx['wall2'], bev=0, guard=False)
    for x in (XL - .08, ): b.box((.16, YB - YF + .3, H), (o + x, 0, H / 2), tx['wall'], bev=0, guard=False)
    b.box((XR - XL + .3, .16, H), (o, YB + .08, H / 2), tx['wall'], bev=0, guard=False)
    WY0, WY1, WZ0, WZ1 = -.75, .55, .9, 2.2                                   # window on the right wall
    xr = XR + .08
    b.box((.16, WY0 - YF + .15, H), (o + xr, (YF - .15 + WY0) / 2, H / 2), tx['wall'], bev=0, guard=False)
    b.box((.16, YB + .15 - WY1, H), (o + xr, (WY1 + YB + .15) / 2, H / 2), tx['wall'], bev=0, guard=False)
    b.box((.16, WY1 - WY0, WZ0), (o + xr, (WY0 + WY1) / 2, WZ0 / 2), tx['wall'], bev=0, guard=False)
    b.box((.16, WY1 - WY0, H - WZ1), (o + xr, (WY0 + WY1) / 2, (WZ1 + H) / 2), tx['wall'], bev=0, guard=False)
    DX0, DX1 = .75, 1.65                                                      # door hole on the front wall
    b.box((DX0 - XL + .15, .16, H), (o + (XL - .15 + DX0) / 2, YF - .08, H / 2), tx['wall'], bev=0, guard=False)
    b.box((XR + .15 - DX1, .16, H), (o + (DX1 + XR + .15) / 2, YF - .08, H / 2), tx['wall'], bev=0, guard=False)
    b.box((DX1 - DX0, .16, H - 2.1), (o + (DX0 + DX1) / 2, YF - .08, 2.1 + (H - 2.1) / 2), tx['wall'], bev=0, guard=False)
    trim = tx['woodp']
    for (sz, lc) in (((.02, YB - YF, .12), (XL + .01, 0, .06)), ((XR - XL, .02, .12), (0, YB - .01, .06)), ((.02, YB - YF, .1), (XR - .01, 0, .05))):
        b.box(sz, (o + lc[0], lc[1], lc[2]), trim, bev=.004, guard=False)
    for (sz, lc) in (((.03, YB - YF, .07), (XL + .015, 0, H - .035)), ((XR - XL, .03, .07), (0, YB - .015, H - .035)), ((XR - XL, .03, .07), (0, YF + .015, H - .035)), ((.03, YB - YF, .07), (XR - .015, 0, H - .035))):
        b.box(sz, (o + lc[0], lc[1], lc[2]), trim, bev=.01, guard=False)
    for x in (DX0 - .04, DX1 + .04): b.box((.08, .05, 2.14), (o + x, YF + .02, 1.07), trim, bev=.006, guard=False)
    b.box((DX1 - DX0 + .16, .05, .08), (o + (DX0 + DX1) / 2, YF + .02, 2.14), trim, bev=.006, guard=False)
    if not MOVABLE_DOOR: b.box((DX1 - DX0 - .02, .04, 2.08), (o + (DX0 + DX1) / 2, YF - .03, 1.04), tx['woodp'], bev=.006, guard=False)    # closed door leaf
    for zz in (.55, 1.5):
        if not MOVABLE_DOOR: b.box(((DX1 - DX0) * .7, .012, .7), (o + (DX0 + DX1) / 2, YF - .005, zz), tx['woodp'], bev=.012, guard=False)
    if not MOVABLE_DOOR: b.ball(.03, (o + DX0 + .1, YF + .03, 1.0), tx['metal'], seg=12, rings=8)
    # window: frame, sill, glass, mullion, outside night (HDRI shows through), radiator under it
    wf = tx['woodp']
    for (sz, lc) in (((.12, WY1 - WY0 + .1, .06), (XR, (WY0 + WY1) / 2, WZ0 - .03)), ((.12, WY1 - WY0 + .1, .06), (XR, (WY0 + WY1) / 2, WZ1 + .03)),
                     ((.12, .06, WZ1 - WZ0), (XR, WY0 - .03, (WZ0 + WZ1) / 2)), ((.12, .06, WZ1 - WZ0), (XR, WY1 + .03, (WZ0 + WZ1) / 2)), ((.1, .05, WZ1 - WZ0), (XR + .02, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2)),
                     ((.1, WY1 - WY0, .045), (XR + .02, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2 + .2))):
        b.box(sz, (o + lc[0], lc[1], lc[2]), wf, bev=.006, guard=False)
    b.box((.26, WY1 - WY0 + .3, .04), (o + XR - .08, (WY0 + WY1) / 2, WZ0 - .02), wf, bev=.008, guard=False)
    gw = MB('hr_glass_w', 79); gw.box((.015, WY1 - WY0, WZ1 - WZ0), (o + XR + .05, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2), glassm(), bev=0, guard=False); g_ = gw.obj(c); g_.visible_shadow = False
    rad = tx['metal']
    # outside: a tree silhouette + neighbour's fence so the window is never an empty void
    put(c, [('tree',), ('bush',), ('shrub',)], (o + XR + 4.0, .2, 0), '-x', fit=('h', 5.5), outdoor=True) or None
    b.obj(c)
    S.win = (o + XR, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2)
    # curtains (sheer, breathing) + heavier side drapes + rod
    sm = sheer(); dr = tx['fabric2']
    for k, yy in enumerate((WY0 + .28, WY1 - .28)): _cloth_plane(c, 'hr_sheer%d' % k, .62, 2.05, (o + XR - .16, yy, 2.32), (0, 0, pi / 2), sm, (.025, 7)).visible_shadow = False
    for k, yy in enumerate((WY0 - .25, WY1 + .25)): _cloth_plane(c, 'hr_drape%d' % k, .5, 2.28, (o + XR - .2, yy, 2.34), (0, 0, pi / 2), dr, (.04, 5))
    rb = MB('hr_rod', 72); rb.cyl(.012, WY1 - WY0 + 1.2, (o + XR - .2, (WY0 + WY1) / 2, 2.36), tx['metal'], rot=(pi / 2, 0, 0), seg=10); rb.obj(c)
    # --- furniture from the library (fronts facing into the room)
    bd = MB('hr_bed', 77); BX, BW, BL = o - 1.22, 1.0, 2.0; y0 = YB - BL / 2 - .02
    bd.box((BW + .06, BL + .04, .22), (BX, y0, .25), tx['wood'], bev=.012, guard=False)                  # frame rails
    for sx in (-1, 1):
        for sy in (-1, 1): bd.box((.07, .07, .16), (BX + sx * (BW / 2 - .01), y0 + sy * (BL / 2 - .01), .08), tx['wood'], bev=.01, guard=False)
    bd.box((BW + .1, .06, .95), (BX, YB - .05, .48), tx['wood'], bev=.015, guard=False)                    # headboard
    for k in range(5): bd.box((.12, .02, .5), (BX - .36 + k * .18, YB - .085, .6), tx['wood'], bev=.008, guard=False)
    bd.box((BW - .02, BL - .04, .2), (BX, y0, .45), mat('hr_mattress', None, hexc('#e8e4dc'), .8), bev=.05, guard=False)
    bd.box((BW + .04, BL * .72, .09), (BX + .02, y0 - BL * .12, .58), tx['fabric2'], rot=(0, .02, .015), bev=.04, guard=False)   # duvet, thrown back
    bd.box((BW * .9, .34, .12), (BX + .03, y0 + BL * .27, .61), tx['fabric2'], rot=(.5, 0, .04), bev=.05, guard=False)            # folded-back edge
    bd.box((.6, .36, .14), (BX - .12, YB - .3, .63), mat('hr_pillow', None, hexc('#ece8e0'), .85), rot=(.25, 0, .08), bev=.06, guard=False)
    bd.box((.4, .3, .12), (BX + .28, YB - .35, .62), tx['fabric'], rot=(.35, 0, -.25), bev=.05, guard=False)
    bd.box((.24, .2, .26), (BX - .3, YB - .55, .7), mat('hr_plush', 'fur', hexc('#8a6a4a')), rot=(.2, 0, .4), bev=.1, guard=False)   # old teddy
    # nightstand: wood body, drawer, brass knob, open shelf below
    NSX, NSY = o - .33, YB - .27
    bd.box((.5, .4, .04), (NSX, NSY, .56), tx['wood'], bev=.008, guard=False)
    for sx in (-1, 1): bd.box((.03, .38, .54), (NSX + sx * .235, NSY, .29), tx['wood'], bev=.005, guard=False)
    bd.box((.47, .38, .025), (NSX, NSY, .26), tx['wood'], bev=.004, guard=False); bd.box((.47, .38, .03), (NSX, NSY, .04), tx['wood'], bev=.004, guard=False)
    bd.box((.47, .02, .18), (NSX, NSY + .19, .44), tx['wood'], bev=.004, guard=False)
    bd.box((.44, .025, .17), (NSX, NSY - .2, .45), tx['wood'], bev=.008, guard=False)
    bd.ball(.016, (NSX, NSY - .22, .45), mat('hr_brass2', 'metal', hexc('#b8944a'), .3, metal=.95), seg=10, rings=6)
    for k in range(5): bd.box((.035, .14, .2), (NSX - .17 + k * .04, NSY + .05, .375), mat('hr_bk%d' % k, 'cloth', hexc(['#6a2a24', '#24384a', '#2e4a2e', '#7a6a4a', '#3a2a40'][k]), .7), bev=.003, guard=False)
    # rugs (procedural, library has no rug models)
    bd.box((1.5, 1.1, .012), (o + .15, -.4, .006), tx['carpet'], rot=(0, 0, .05), bev=.004, guard=False)
    bd.obj(c); S.bed = True; S.nstand = True
    S.desk = put(c, [('desk',), ('table', 'office'), ('table',)], (o + XR - .36, YF + 1.0, 0), '-x', fit=('w', 1.1))
    S.chair = put(c, [('chair', 'office'), ('chair', 'wood'), ('chair',)], (o + XR - .9, YF + .95, 0), pi / 2 + .5, fit=('h', .9))
    S.shelf = put(c, [('bookshelf',), ('shelf',), ('bookcase',)], (o + XL + .2, YF + .75, 0), '+x', fit=('h', 1.9))
    S.dresser = put(c, [('dresser',), ('chest', 'drawers'), ('cabinet',)], (o - .2, YF + .3, 0), '+y', fit=('w', .9))
    put(c, [('ceiling', 'lamp'), ('pendant',), ('chandelier',)], (o, 0, H - .45), '-y', fit=('h', .45), z=H - .45)
    put(c, [('potted', 'plant'), ('plant',)], (o + XR - .3, YB - .3, 0), '-y', fit=('h', .9), jitter=.6)
    put(c, [('basket',), ('laundry',), ('bin',)], (o + XR - .35, YF + .35, 0), '-x', fit=('h', .45), jitter=.5)
    put(c, [('guitar',), ('instrument',)], (o + XL + .2, YF + .25, 0), 0.25, fit=('h', 1.0))
    put(c, [('shoe',), ('sneaker',), ('boot',)], (o - .55, YB - 1.9, 0), .9, fit=('d', .28), jitter=.4, seed=1)
    put(c, [('shoe',), ('sneaker',), ('boot',)], (o - .38, YB - 2.05, 0), .5, fit=('d', .28), jitter=.4, seed=2)
    put(c, [('backpack',), ('bag',)], (o + XR - .55, YF + 1.55, 0), -1.1, fit=('h', .45))
    put(c, [('ball',), ('toy',)], (o + .7, YF + .9, 0), 0, fit=('h', .2), jitter=3)
    put(c, [('box', 'cardboard'), ('crate',), ('box',)], (o + XL + .3, YB - 2.55, 0), '+x', fit=('h', .35), jitter=.3)
    bpy.context.view_layer.update()
    # clutter on surfaces (ray-cast heights)
    on_top(c, [('table', 'lamp'), ('lamp', 'shade')], o - .17, YB - .14, '-y', fit=('h', .34))
    # back wall above the nightstand: framed photo + pinned drawings + a hook with a cap
    put(c, [('frame', 'photo'), ('picture', 'frame'), ('painting',)], (o - .3, YB - .02, 1.25), '-y', fit=('w', .3), z=1.15, seed=13)
    on_top(c, [('desk', 'lamp'), ('lamp',)], o + XR - .25, YF + .7, '-x', fit=('h', .45), seed=5)
    on_top(c, [('book',), ('books',)], o + XR - .3, YF + 1.25, '-x', fit=('h', .1), seed=6)
    on_top(c, [('mug',), ('cup',)], o + XR - .5, YF + 1.35, '-x', fit=('h', .1), seed=7)
    on_top(c, [('pencil',), ('pen',), ('stationery',)], o + XR - .45, YF + 1.0, '-x', fit=('w', .15), seed=8)
    on_top(c, [('vase',), ('jar',)], o - .05, YF + .3, '+y', fit=('h', .22), seed=9)
    on_top(c, [('frame', 'photo'), ('picture', 'frame'), ('frame',)], o - .45, YF + .3, '+y', fit=('h', .2), seed=10)
    on_top(c, [('toy',), ('figurine',), ('statue',)], o + .05, YF + .25, '+y', fit=('h', .18), seed=11)
    on_top(c, [('alarm', 'clock'), ('radio',), ('speaker',)], o + XR - .25, YF + 1.45, '-x', fit=('h', .14), seed=12)
    # wall decor: frames/posters + map, kid's drawings pinned above the desk
    put(c, [('frame', 'wall'), ('painting',), ('picture',)], (o - 1.32, YB - .02, 1.45), '-y', fit=('w', .55), z=1.45)
    put(c, [('painting',), ('frame', 'wall'), ('picture',)], (o + XL + .02, -.6, 1.5), '+x', fit=('w', .6), z=1.5, seed=2)
    put(c, [('clock', 'wall'), ('wall', 'clock')], (o + .1, YF + .02, 1.9), '+y', fit=('w', .3), z=1.9)
    d = MB('hr_draw', 73)
    for k in range(4):
        d.box((.21, .004, .29), (o + XR - .02, YF + .65 + k * .26, 1.35 + (k % 2) * .08), mat('hr_paperc%d' % k, None, hexc(['#f2ecdc', '#efe8d4', '#f4f0e4', '#ece2cc'][k]), .88), rot=(0, 0, pi / 2 + r.uniform(-.06, .06)), bev=0, guard=False)
        d.box((.012, .006, .012), (o + XR - .025, YF + .65 + k * .26, 1.47 + (k % 2) * .08), mat('hr_pin', None, (.8, .1, .1), .3), bev=.003, guard=False)
    # shelf contents (dense rows of books on whatever shelf heights the ray cast finds)
    if S.shelf:
        for zz in (.45, .85, 1.25, 1.65):
            zs = A.surface_z(o + XL + .2, YF + .75, z0=zz + .2)
            if zs > .1: books_row(d, YF + .55, 0, zs, 14, 'y', int(zz * 10), .16) if False else books_row(d, o + XL + .2, YF + .4, zs, 15, 'y', int(zz * 10), .16)
    # clothes on the floor + hoodie on the chair (soft boxes with fabric PBR, slightly rumpled)
    for k, (x, y, rz) in enumerate(((.55, -1.2, .4), (.85, -1.45, 1.4), (-.2, -1.75, 2.2))):
        d.box((.42, .32, .035), (o + x, y, .02 + k * .006), [tx['fabric'], tx['fabric2'], tx['fabric']][k], rot=(0, .04, rz), bev=.015, guard=False)
    # wall shelf above the bed with stuff, fairy-light string (dim, warm) along the back wall
    d.box((.9, .2, .025), (o - 1.25, YB - .1, 1.62), tx['wood'], bev=.004, guard=False)
    for k in range(20):
        a = k / 19; d.ball(.008, (o - 1.75 + a * 1.4, YB - .03, 2.0 - .18 * math.sin(a * pi)), mat('hr_fairy', None, (1, .7, .35), .3, emit=(1, .62, .3), es=2.0), seg=6, rings=4)
    d.tube([(o - 1.75 + a * 1.4, YB - .03, 2.0 - .18 * math.sin(a * pi)) for a in [k / 19 for k in range(20)]], .002, mat('hr_wire', None, (.05, .05, .05), .5), 4)
    for k, (x, z, w_, hh, col) in enumerate(((.8, 1.5, .3, .42, '#e8dcc0'), (1.0, 1.08, .21, .29, '#f0e6d2'), (.75, .9, .2, .27, '#efe0c8'), (1.62, 1.6, .5, .7, '#2a3a5a'))):
        d.box((w_, .004, hh), (o + x, (YB - .64 if x < 1.3 else YB - .005), z), mat('hr_post%d' % k, 'cloth' if k == 3 else None, hexc(col), .8), rot=(0, (k - 1.5) * .03, 0), bev=0, guard=False)
    SZ = .9
    d.box((.6, .18, .025), (o - .32, YB - .09, SZ), tx['wood'], bev=.004, guard=False)
    for sx in (-1, 1): d.box((.02, .15, .1), (o - .32 + sx * .25, YB - .08, SZ - .06), tx['wood'], bev=.003, guard=False)
    books_row(d, o - .6, YB - .1, SZ + .0125, 9, 'x', 41, .14)
    d.box((.16, .1, .2), (o - .08, YB - .1, SZ + .11), mat('hr_jar', None, hexc('#c8d8e0'), .1), bev=.03, guard=False)
    d.box((.14, .02, .18), (o - .2, YB - .05, SZ + .1), tx['wood'], rot=(-.15, 0, 0), bev=.006, guard=False)
    d.box((.11, .022, .14), (o - .2, YB - .062, SZ + .1), mat('hr_photo1', None, hexc('#6a8aa8'), .4), rot=(-.15, 0, 0), bev=0, guard=False)
    for k, (x, z) in enumerate(((-.62, 1.32), (-.1, 1.36), (-.36, 1.62))):
        d.box((.2, .004, .27), (o + x, YB - .004, z), mat('hr_paperc%d' % (k % 4), None, hexc('#f2ecdc'), .88), rot=(0, (k - 1) * .07, 0), bev=0, guard=False)
        d.box((.012, .006, .012), (o + x, YB - .008, z + .12), mat('hr_pin', None, (.8, .1, .1), .3), bev=.003, guard=False)
    for (sz, lc) in (((.02, YB - YF, .9), (XL + .012, 0, .45)), ((DX0 - .1 - XL, .02, .9), ((XL + DX0 - .1) / 2, YF + .012, .45))):
        d.box(sz, (o + lc[0], lc[1], lc[2]), tx['woodp'], bev=0, guard=False)
    d.box((.03, YB - YF, .04), (o + XL + .02, 0, .92), tx['wood'], bev=.006, guard=False)
    cork = mat('hr_cork', 'cloth', hexc('#a07a50'), .9)
    d.box((.02, 1.0, .7), (o + XL + .015, 1.05, 1.5), cork, bev=.004, guard=False)
    for k in range(4): d.box((.03, 1.04 if k < 2 else .03, .03 if k < 2 else .74), (o + XL + .02, 1.05 + (0 if k < 2 else (-.51 if k == 2 else .51)), 1.5 + ((-.36 if k == 0 else .36) if k < 2 else 0)), tx['wood'], bev=.004, guard=False)
    for k in range(14):
        yy = .65 + (k % 5) * .19 + r.uniform(-.03, .03); zz = 1.28 + (k // 5) * .2 + r.uniform(-.03, .03); w_, hh = r.choice(((.1, .14), (.14, .1), (.12, .12), (.09, .09)))
        col = r.choice(['#f2ecdc', '#e8d8b8', '#d0e0f0', '#f0d0c0', '#ffffff', '#e0e8c8', '#202830', '#584030'])
        d.box((.004, w_, hh), (o + XL + .03, yy, zz), mat('hr_ph_' + col, None, hexc(col), .6), rot=(r.uniform(-.08, .08), 0, 0), bev=0, guard=False)
        d.box((.008, .012, .012), (o + XL + .034, yy, zz + hh / 2 - .015), mat('hr_pin%d' % (k % 3), None, [(.8, .1, .1), (.1, .3, .8), (.9, .8, .1)][k % 3], .3), bev=.003, guard=False)
    for k, (yy, col) in enumerate(((-.4, '#a02a2a'), (-.15, '#2a4a8a'), (.1, '#e0a020'))):
        d.poly([(-.12, 0), (.12, 0), (0, -.32)], .004, mat('hr_pen%d' % k, 'cloth', hexc(col), .8), xf=None) if False else d.box((.004, .2, .28), (o + XL + .02, yy, 2.05), mat('hr_pen%d' % k, 'cloth', hexc(col), .8), rot=(.25 * (k - 1), 0, 0), bev=0, guard=False)
    if not MOVABLE_DOOR: d.box((.3, .004, .4), (o + 1.0, YF + .005, 1.5), mat('hr_cal', None, hexc('#f4f0e6'), .85), bev=0, guard=False)
    if not MOVABLE_DOOR: d.box((.3, .02, .03), (o + 1.0, YF + .01, 1.72), tx['metal'], bev=.004, guard=False)
    d.obj(c)
    bpy.context.view_layer.update()
    # DENSE clutter pass: many distinct small library props on every free surface + floor edges
    scatter(c, [(o - 1.6, YB - .16, o - .9, YB - .05, 1.7)], [('decor',), ('toys',), ('vases',), ('books',)], 5, 21, (.08, .2))
    scatter(c, [(o + XR - .6, YF + .55, o + XR - .1, YF + 1.5, 1.2)], [('office',), ('electronics',), ('books',), ('dishes',), ('food',)], 6, 22, (.05, .16))
    scatter(c, [(o - .55, YF + .15, o + .15, YF + .45, 1.3)], [('decor',), ('containers',), ('props',), ('toys',)], 5, 23, (.06, .2))
    scatter(c, [(o + XL + .1, YF + .1, o + XL + .6, YB - 2.3, .3), (o + .2, YF + .15, o + XR - .2, YF + .4, .3), (o - .5, YB - .3, o - .1, YB - .1, .25)],
            [('toys',), ('books',), ('decor',), ('props',)], 9, 25, (.08, .28), floor=True)
    # dust in the moon beam + lights: moon (outside, cold, through the window), faint warm night spill under the door, nightlight
    S.dust = dust(c, 'hr_dust', (o + .9, -.1, 1.3), (1.6, 1.4, 1.6))
    S.moon = worlds.city.spot(c, (o + XR + 3.2, .9, 3.6), (o - .8, -.6, .2), 0, (.55, .68, 1.0), ang=.6, r=.06)
    S.under = worlds.city.point(c, (o + (DX0 + DX1) / 2, YF - .3, .05), 0, (1, .72, .45), .05, False)
    S.fill = worlds.city.point(c, (o, 0, 2.3), 0, (.6, .7, 1.0), 1.2, False)
    S.fairy = worlds.city.point(c, (o - 1.05, YB - .25, 1.9), 0, (1, .62, .32), .4, False)
    S.night = worlds.city.point(c, (o + .3, YF + .08, .25), 0, (1, .7, .4), .03, False)
    print('HROOM assets', len([l for l in LOG if l[0] != 'MISSING' and l[0] != 'TEX']))
    F.hroom = S; return S


# ------------------------------------------------------------------------------------------------ ENTRANCE HALL
def hhall(F, c):
    _init(); tx = T(); o = O['hhall']; KEEP.append((o - 1.38, 1.15, .2)); S = type('S', (), {})(); S.o = o; b = MB('hhall', 74); r = random.Random(74)
    XL, XR, YF, YB, H = -1.6, 1.6, -4.0, 2.0, 2.7
    b.box((XR - XL + .4, YB - YF + .4, .1), (o, (YF + YB) / 2, -.05), tx['floor'], bev=0, guard=False)
    b.box((XR - XL + .4, YB - YF + .4, .1), (o, (YF + YB) / 2, H + .05), tx['wall2'], bev=0, guard=False)
    for x in (XL - .08, XR + .08): b.box((.16, YB - YF + .3, H), (o + x, (YF + YB) / 2, H / 2), tx['wall2'], bev=0, guard=False)
    # wainscoting (lower painted panels) on both side walls
    for x, sx in ((XL + .01, 1), (XR - .01, -1)):
        b.box((.02, YB - YF, .95), (o + x, (YF + YB) / 2, .475), tx['woodp'], bev=0, guard=False)
        b.box((.04, YB - YF, .05), (o + x + sx * .015, (YF + YB) / 2, .97), tx['woodp'], bev=.008, guard=False)
        for k in range(8): b.box((.012, .55, .6), (o + x + sx * .012, YF + .45 + k * .75, .47), tx['woodp'], bev=.01, guard=False)
    DX0, DX1 = -.5, .5                                                        # front door hole, back wall y = YB
    b.box((DX0 - XL + .15, .16, H), (o + (XL - .15 + DX0) / 2, YB + .08, H / 2), tx['wall2'], bev=0, guard=False)
    b.box((XR + .15 - DX1, .16, H), (o + (DX1 + XR + .15) / 2, YB + .08, H / 2), tx['wall2'], bev=0, guard=False)
    b.box((DX1 - DX0, .16, H - 2.15), (o, YB + .08, 2.15 + (H - 2.15) / 2), tx['wall2'], bev=0, guard=False)
    b.box((XR - XL, .16, H), (o, YF - .08, H / 2), tx['wall2'], bev=0, guard=False)
    for x in (DX0 - .05, DX1 + .05): b.box((.1, .06, 2.2), (o + x, YB - .02, 1.1), tx['woodp'], bev=.008, guard=False)
    b.box((DX1 - DX0 + .2, .06, .1), (o, YB - .02, 2.2), tx['woodp'], bev=.008, guard=False)
    # front door: 6-panel, dark stained wood, small glass lite at the top (moon gets in), brass knob, deadbolt, chain, peephole
    _w = (A.tex_id('fine', 'wood') or A.tex_id('wood') or [None])[0]
    dw = A.pbr(_w, 1.6, (.62, .48, .38), 1.1, normal=False) if _w else tx['wood']; dk = MB('hr_door', 75)
    dk.box((DX1 - DX0 - .02, .09, 2.12), (o, YB + .03, 1.06), dw, bev=.008, guard=False)
    for (px, pz, ph) in ((-.2, .45, .65), (.2, .45, .65), (-.2, 1.2, .6), (.2, 1.2, .6)):
        dk.box((.3, .02, ph), (o + px, YB - .01, pz), dw, bev=.02, guard=False)
    gd = MB('hr_glass_d', 80); gd.box((.7, .015, .32), (o, YB - .005, 1.82), glassm(), bev=0, guard=False); g_ = gd.obj(c); g_.visible_shadow = False
    for zz in (1.66, 1.98): dk.box((.74, .03, .03), (o, YB - .01, zz), dw, bev=.006, guard=False)
    brass = mat('hr_brass', 'metal', hexc('#b8944a'), .3, metal=.95)
    dk.ball(.032, (o + .38, YB - .06, 1.0), brass, seg=14, rings=10); dk.box((.05, .02, .16), (o + .38, YB - .015, 1.0), brass, bev=.008, guard=False)
    dk.cyl(.022, .03, (o + .38, YB - .02, 1.22), brass, rot=(pi / 2, 0, 0), seg=12)
    dk.cyl(.012, .02, (o, YB - .01, 1.55), brass, rot=(pi / 2, 0, 0), seg=10)
    for k in range(9): dk.ball(.008, (o + .22 + k * .016, YB - .03, 1.42 - .04 * math.sin(k / 8 * pi)), brass, seg=6, rings=4)
    dk.obj(c)
    b.obj(c)
    # furniture
    S.console = put(c, [('console', 'table'), ('side', 'table'), ('table', 'wood'), ('table',)], (o + XL + .22, YB - 1.0, 0), '+x', fit=('w', 1.0))
    put(c, [('coat', 'rack'), ('hanger',), ('coat',)], (o + XR - .3, YB - .5, 0), '-x', fit=('h', 1.8))
    rg = MB('hr_runner', 78); rg.box((.9, 3.4, .012), (o, -.9, .006), tx['carpet'], bev=.004, guard=False)
    for zz in (2.0, ): pass
    # gallery walls: several real framed pictures on both side walls + back wall, wall sconces, cornice
    for sx, xw in ((1, XL + .02), (-1, XR - .02)):
        for k, yy in enumerate((-3.2, -2.2, -1.3, .1)):
            if sx == -1 and -1.8 < yy < -.5: continue
            put(c, [('painting',), ('frame', 'wall'), ('picture',)], (o + xw, yy, 0), '+x' if sx == 1 else '-x', fit=('w', .42 + .12 * (k % 2)), z=1.35 + .12 * (k % 2), seed=20 + k + (sx + 1) * 5)
        for yy in (-2.7, -.6):
            rg.box((.08, .12, .18), (o + xw + sx * .06, yy, 1.9), tx['metal'], bev=.01, guard=False)
            rg.ball(.05, (o + xw + sx * .12, yy, 1.98), mat('hr_sconce', None, (1, .85, .6), .3, emit=(1, .75, .45), es=.6), seg=10, rings=6)
        rg.box((.06, YB - YF, .08), (o + xw + sx * .02, (YF + YB) / 2, H - .04), tx['woodp'], bev=.01, guard=False)
    for xx in (-.8, .8):
        rg.box((.08, .1, .16), (o + xx, YB - .05, 1.85), tx['metal'], bev=.01, guard=False)
        rg.ball(.05, (o + xx, YB - .12, 1.92), mat('hr_sconce', None, (1, .85, .6), .3, emit=(1, .75, .45), es=.6), seg=10, rings=6)
    rg.box((.3, .08, .36), (o - 1.1, YB - .04, 1.62), tx['wood'], bev=.01, guard=False)
    for k in range(4): rg.cyl(.006, .04, (o - 1.2 + k * .065, YB - .1, 1.5), tx['metal'], rot=(pi / 2, 0, 0), seg=6)
    rg.obj(c)
    put(c, [('potted', 'plant'), ('plant',)], (o + XL + .3, YB - .3, 0), '-y', fit=('h', 1.2), jitter=.6)
    put(c, [('bench',), ('stool',), ('chair',)], (o + XR - .25, -1.0, 0), '-x', fit=('w', .9))
    put(c, [('shoe',), ('boot',), ('sneaker',)], (o + .55, YB - .45, 0), 2.6, fit=('d', .3), jitter=.3, seed=3)
    put(c, [('boot',), ('shoe',)], (o + .75, YB - .5, 0), 2.9, fit=('d', .3), jitter=.3, seed=4)
    put(c, [('umbrella',), ('cane',), ('broom',)], (o + .7, YB - .15, 0), .2, fit=('h', .9))
    put(c, [('mirror',)], (o + XL + .02, YB - 1.0, 1.55), '+x', fit=('h', .8), z=1.2)
    put(c, [('painting',), ('frame', 'wall'), ('picture',)], (o - 1.05, YB - .02, 1.5), '-y', fit=('w', .6), z=1.25, seed=7)
    put(c, [('clock', 'wall'), ('painting',)], (o + 1.05, YB - .02, 1.7), '-y', fit=('w', .32), z=1.6, seed=8)

    put(c, [('frame', 'wall'), ('painting',), ('picture',)], (o + XR - .02, -1.0, 1.55), '-x', fit=('w', .6), z=1.45, seed=3)
    put(c, [('painting',), ('frame', 'wall'), ('picture',)], (o + XR - .02, -2.6, 1.6), '-x', fit=('w', .5), z=1.5, seed=4)
    put(c, [('painting',), ('frame', 'wall')], (o + XL + .02, -2.2, 1.6), '+x', fit=('w', .7), z=1.45, seed=5)
    put(c, [('ceiling', 'lamp'), ('pendant',), ('lamp',)], (o, -.8, H - .4), '-y', fit=('h', .4), z=H - .4)
    bpy.context.view_layer.update()
    on_top(c, [('table', 'lamp'), ('lamp',)], o + XL + .22, YB - 1.35, '+x', fit=('h', .5))
    on_top(c, [('bowl',), ('plate',), ('tray',)], o + XL + .22, YB - .8, '+x', fit=('w', .22), seed=2)
    on_top(c, [('vase',), ('jar',)], o + XL + .2, YB - .62, '+x', fit=('h', .25), seed=3)
    on_top(c, [('key',), ('wallet',), ('phone',)], o + XL + .25, YB - .95, '+x', fit=('w', .08), seed=4)
    bpy.context.view_layer.update()
    scatter(c, [(o + XL + .08, YB - 1.45, o + XL + .38, YB - .55, 1.3)], [('decor',), ('containers',), ('books',)], 4, 31, (.06, .18))
    scatter(c, [(o + XR - .4, -1.4, o + XR - .1, -.6, .8)], [('containers',), ('props',), ('books',)], 3, 32, (.08, .25))
    scatter(c, [(o + XL + .1, YF + .2, o + XL + .5, YB - 1.8, .3), (o + XR - .5, YF + .2, o + XR - .1, -1.8, .3)], [('props',), ('containers',), ('decor',), ('toys',)], 6, 33, (.1, .35), floor=True)
    # wall-mounted coat hooks with real-ish hanging coats/scarf (soft fabric slabs) next to the door
    hk = MB('hr_hooks', 76); hk.box((.9, .03, .1), (o + XR - .02, YB - 1.3, 1.65), tx['wood'], rot=(0, 0, pi / 2), bev=.008, guard=False)
    for k in range(4):
        y = YB - 1.65 + k * .22; hk.cyl(.01, .07, (o + XR - .06, y, 1.66), brass, rot=(0, pi / 2, 0), seg=8)
        if k in (0, 3): hk.ball(.07, (o + XR - .1, y, 1.6), tx['leather'], seg=12, rings=8)
    hk.obj(c)
    S.dust = dust(c, 'hh_dust', (o, YB - 1.0, 1.5), (1.4, 1.6, 1.4), 180, 5)
    S.moon = worlds.city.spot(c, (o, YB - .25, 2.05), (o, YB - 3.0, .0), 0, (.55, .68, 1.0), ang=.9, r=.2)
    S.night = worlds.city.point(c, (o + XR - .05, -2.0, .3), 0, (1, .7, .4), .03, False)       # plug-in nightlight by the stairs
    S.fill = worlds.city.point(c, (o, -1.0, 2.4), 0, (.6, .7, 1.0), 1.5, False)
    S.lamp = worlds.city.point(c, (o + XL + .3, YB - 1.35, 1.25), 0, (1, .72, .45), .12, True)
    S.door = (o, YB)
    F.hhall = S; return S


SETS.update(hroom=hroom, hhall=hhall)
