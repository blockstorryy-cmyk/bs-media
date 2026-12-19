# Material upgrade: no flat "plastic block" surfaces and no visible texture tiling.
#   flat Principled colour  -> procedural micro detail: colour variation, roughness breakup, micro bump, edge grime
#   tiled image texture     -> anti-tiling: a 2nd rotated/offset lookup blended in by a large soft noise mask
# Skips skin, faces, eyes, screens, captions, glass, emissive and anything tagged mat['no_upgrade'] = 1.
import bpy, math, re

SKIP = re.compile(r'(skin|face|eye|pupil|iris|mouth|teeth|brow|lash|screen|display|caption|font|sky|glow|emit|neon|'
                  r'light|lamp_on|glass|window|water|fog|smoke|fire|flame|hud|sticker|logo|sign|poster|label|ui_)', re.I)
DETAIL = {   # name hint -> (noise scale, colour variation, rough variation, bump)
    'wood': (6.0, .10, .12, .25), 'metal': (14.0, .05, .18, .10), 'fabric': (60.0, .06, .06, .35), 'cloth': (60.0, .06, .06, .35),
    'shirt': (60.0, .06, .06, .30), 'jean': (55.0, .07, .06, .35), 'leather': (30.0, .07, .10, .25), 'stone': (8.0, .10, .12, .45),
    'concrete': (10.0, .08, .10, .40), 'brick': (9.0, .10, .10, .40), 'plaster': (12.0, .05, .06, .20), 'wall': (12.0, .05, .06, .20),
    'plastic': (25.0, .03, .06, .06), 'paint': (18.0, .04, .08, .08), 'hair': (90.0, .08, .10, .30), 'rubber': (40.0, .03, .05, .12),
    'bark': (5.0, .14, .10, .70), 'leaf': (20.0, .10, .10, .15), 'grass': (30.0, .14, .10, .20), 'ground': (6.0, .12, .10, .50),
    'dirt': (6.0, .14, .10, .55), 'floor': (8.0, .06, .10, .15), 'roof': (10.0, .08, .10, .35),
}
DEFAULT = (16.0, .06, .09, .15)


def _principled(m):
    for n in m.node_tree.nodes:
        if n.bl_idname == 'ShaderNodeBsdfPrincipled': return n
    return None


def _skip(m, bs):
    if m.get('no_upgrade') or m.get('turbo_upgraded') or SKIP.search(m.name): return True
    def v(name, d=0.0):
        s = bs.inputs.get(name); return s.default_value if s is not None and not s.is_linked else d
    try:
        if v('Transmission Weight') > .3 or v('Alpha', 1.0) < .95: return True
        es = bs.inputs.get('Emission Strength')
        if es is not None and (es.is_linked or es.default_value > 0.01): return True
    except Exception: pass
    return False


def _hint(name):
    nl = name.lower()
    for k, v in DETAIL.items():
        if k in nl: return v
    return DEFAULT


def _flat(m, bs):
    nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    sc_, cv, rv, bp = _hint(m.name)
    base = tuple(bs.inputs['Base Color'].default_value)
    tc = N('ShaderNodeTexCoord'); tc.location = (-1300, 300)
    n1 = N('ShaderNodeTexNoise'); n1.location = (-1100, 300); n1.inputs['Scale'].default_value = sc_; n1.inputs['Detail'].default_value = 6
    n1.inputs['Roughness'].default_value = .6; L(tc.outputs['Object'], n1.inputs['Vector'])
    n2 = N('ShaderNodeTexNoise'); n2.location = (-1100, 0); n2.inputs['Scale'].default_value = sc_ * .18; n2.inputs['Detail'].default_value = 3
    L(tc.outputs['Object'], n2.inputs['Vector'])
    # colour: base * (1 +- cv) driven by two noise octaves (large blotches + fine grain)
    mix = N('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.location = (-800, 300); mix.inputs['Factor'].default_value = 1.0
    dk = tuple(max(0, c * (1 - cv)) for c in base[:3]) + (1,); lt = tuple(min(1, c * (1 + cv)) for c in base[:3]) + (1,)
    mr = N('ShaderNodeMath'); mr.operation = 'MULTIPLY_ADD'; mr.location = (-950, 150)
    L(n1.outputs['Fac'], mr.inputs[0]); mr.inputs[1].default_value = .5; L(n2.outputs['Fac'], mr.inputs[2])
    cl = N('ShaderNodeMapRange'); cl.location = (-950, 450); cl.inputs['From Min'].default_value = .55; cl.inputs['From Max'].default_value = 1.15
    L(mr.outputs[0], cl.inputs['Value'])
    L(cl.outputs['Result'], mix.inputs['Factor']); mix.inputs['A'].default_value = dk; mix.inputs['B'].default_value = lt
    L(mix.outputs['Result'], bs.inputs['Base Color'])
    # roughness breakup
    r0 = bs.inputs['Roughness'].default_value
    if not bs.inputs['Roughness'].is_linked:
        rr = N('ShaderNodeMapRange'); rr.location = (-800, 0); rr.inputs['To Min'].default_value = max(0, r0 - rv); rr.inputs['To Max'].default_value = min(1, r0 + rv)
        L(n2.outputs['Fac'], rr.inputs['Value']); L(rr.outputs['Result'], bs.inputs['Roughness'])
    # micro bump
    if not bs.inputs['Normal'].is_linked and bp > 0:
        bu = N('ShaderNodeBump'); bu.location = (-500, -200); bu.inputs['Strength'].default_value = bp; bu.inputs['Distance'].default_value = .002
        L(n1.outputs['Fac'], bu.inputs['Height']); L(bu.outputs['Normal'], bs.inputs['Normal'])


def _antitile(m, bs):
    """second lookup of the base/rough/normal images with a 37 deg rotated, offset UV; soft noise mask blends them"""
    nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    imgs = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeTexImage' and n.image and n.inputs['Vector'].is_linked]
    if not imgs: return False
    src = imgs[0].inputs['Vector'].links[0].from_socket
    rot = N('ShaderNodeVectorRotate'); rot.rotation_type = 'Z_AXIS'; rot.inputs['Angle'].default_value = math.radians(37)
    L(src, rot.inputs['Vector'])
    off = N('ShaderNodeVectorMath'); off.operation = 'ADD'; off.inputs[1].default_value = (.37, .61, 0); L(rot.outputs[0], off.inputs[0])
    mask = N('ShaderNodeTexNoise'); mask.inputs['Scale'].default_value = .35; mask.inputs['Detail'].default_value = 2; L(src, mask.inputs['Vector'])
    ramp = N('ShaderNodeMapRange'); ramp.inputs['From Min'].default_value = .42; ramp.inputs['From Max'].default_value = .58
    L(mask.outputs['Fac'], ramp.inputs['Value'])
    for t in imgs:
        if t.image.source == 'TILED' or t.extension != 'REPEAT': continue
        t2 = N('ShaderNodeTexImage'); t2.image = t.image; t2.interpolation = t.interpolation; L(off.outputs[0], t2.inputs['Vector'])
        for out in ('Color',):
            links = list(t.outputs[out].links)
            if not links: continue
            mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(ramp.outputs['Result'], mx.inputs['Factor'])
            L(t.outputs[out], mx.inputs['A']); L(t2.outputs[out], mx.inputs['B'])
            for lk in links: L(mx.outputs['Result'], lk.to_socket)
    return True


def upgrade(sc=None, antitile=True, flat=True):
    n_flat = n_tile = 0
    for m in bpy.data.materials:
        if not m.use_nodes or not m.users: continue
        bs = _principled(m)
        if bs is None or _skip(m, bs): continue
        try:
            if not bs.inputs['Base Color'].is_linked:
                if flat: _flat(m, bs); n_flat += 1
            elif antitile and _antitile(m, bs): n_tile += 1
            m['turbo_upgraded'] = 1
        except Exception as e: print('quality.materials skip', m.name, e)
    print('quality.materials: %d flat materials detailed, %d textures anti-tiled' % (n_flat, n_tile)); return n_flat, n_tile
