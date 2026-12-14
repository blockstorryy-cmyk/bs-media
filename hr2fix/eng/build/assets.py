# REAL asset layer: CC0 photoscanned models / PBR textures / HDRIs from the local library (E:\BLOCK STORY\_assets, catalog.json)
#   import assets as A; A.init(r'E:\BLOCK STORY\_assets')
#   A.place(coll, 'ArmChair_01', (x, y, 0), rz=0, fit=None)      -> one linked-duplicate instance (cheap: mesh data shared)
#   A.pbr('wood_floor_deck', tile=2)                              -> Principled material with albedo/normal/rough(/ao)
#   A.hdri(scene, 'moonless_golf', strength=.3, rot=0)            -> world lighting from a real sky
#   A.find(tags=('chair',), cats=('seating',))                    -> ids matching, for quick set dressing
import os, json, math, bpy
from mathutils import Vector

ROOT = None; CAT = {}; _MODEL_CACHE = {}; _MAT_CACHE = {}


def init(root):
    global ROOT, CAT
    ROOT = root; CAT = json.load(open(os.path.join(root, 'catalog.json')))
    if isinstance(CAT, dict) and isinstance(CAT.get('assets'), (dict, list)): CAT = CAT['assets']
    if isinstance(CAT, list): CAT = {a['id']: a for a in CAT}
    print('assets', len(CAT))


def find(tags=(), cats=(), kind='model', n=None):
    out = []
    for k, a in CAT.items():
        ty = a.get('type', kind); ty = {0: 'hdri', 1: 'texture', 2: 'model'}.get(ty, str(ty)).lower()
        if not (ty.startswith(kind[:4]) or kind.startswith(ty[:4])): continue
        hay = ' '.join([k, str(a.get('name', '')), str(a.get('group', ''))] + list(a.get('tags', [])) + list(a.get('categories', []))).lower()
        if all(t.lower() in hay for t in tags) and (not cats or any(c.lower() in hay for c in cats)): out.append(k)
    return out[:n] if n else out


def _blend_path(aid):
    a = CAT[aid]; fs = a.get('files') or a.get('paths') or {}
    if isinstance(fs, dict):
        for v in fs.values():
            if str(v).endswith('.blend'): return os.path.join(ROOT, v)
    if isinstance(fs, list):
        for v in fs:
            if str(v).endswith('.blend'): return os.path.join(ROOT, v)
    d = os.path.join(ROOT, 'models', aid)
    for r, _, files in os.walk(d):
        for f in files:
            if f.endswith('.blend'): return os.path.join(r, f)
    raise FileNotFoundError(aid)


def _load(aid):
    """append the asset's mesh objects once; returns (template objects, bbox min, bbox max) in the asset's own space"""
    if aid in _MODEL_CACHE: return _MODEL_CACHE[aid]
    with bpy.data.libraries.load(_blend_path(aid), link=False) as (src, dst): dst.objects = list(src.objects)
    obs = [o for o in dst.objects if o is not None and o.type == 'MESH']
    for o in obs:
        for sl in o.material_slots:
            m = sl.material
            if m and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.bl_idname == 'ShaderNodeBsdfPrincipled' and 'Emission Strength' in n.inputs and not n.inputs['Emission Strength'].is_linked: n.inputs['Emission Strength'].default_value = 0.0
                    if n.bl_idname == 'ShaderNodeEmission': n.inputs['Strength'].default_value = 0.0
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in obs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    _MODEL_CACHE[aid] = (obs, lo, hi); return _MODEL_CACHE[aid]


def place(coll, aid, loc, rz=0.0, fit=None, scale=1.0, name=None):
    """instance an asset: base centred on loc (x, y, floor z). fit=('h'|'w'|'d', metres) rescales to a target size."""
    obs, lo, hi = _load(aid); size = hi - lo
    s = scale
    if fit:
        ax, m = fit; s = m / max(1e-4, {'h': size.z, 'w': size.x, 'd': size.y}[ax])
        if max(size) * s > 2.5 * m: s = 2.5 * m / max(1e-4, max(size))      # never blow a prop up to wall size (thin axis fits)
    root = bpy.data.objects.new(name or ('A_' + aid), None); coll.objects.link(root)
    root.location = loc; root.rotation_euler = (0, 0, rz); root.scale = (s,) * 3
    off = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for o in obs:
        d = o.copy(); coll.objects.link(d); d.parent = root; d.matrix_parent_inverse.identity()
        d.matrix_basis = o.matrix_world.copy(); d.location = d.location - off
    return root


def _tex(tid, *keys):
    d = os.path.join(ROOT, 'textures', tid)
    for r, _, files in os.walk(d):
        for f in sorted(files):
            fl = f.lower()
            if any(k in fl for k in keys) and fl.rsplit('.', 1)[-1] in ('jpg', 'jpeg', 'png', 'exr'): return os.path.join(r, f)
    return None


def pbr(tid, size=2.0, tint=None, rough_mul=1.0, uv='UV', bump=0.0, normal=True):
    """Principled material from a library texture. size = metres covered by one texture repeat.
    uv='UV' matches the engine's MB meshes (world-metre UVs)."""
    key = (tid, size, tint, rough_mul, uv, bump, normal)
    if key in _MAT_CACHE: return _MAT_CACHE[key]
    m = bpy.data.materials.new('P_' + tid); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    bs = N['Principled BSDF']; um = N.new('ShaderNodeUVMap'); um.uv_map = uv
    mp = N.new('ShaderNodeVectorMath'); mp.operation = 'SCALE'; mp.inputs['Scale'].default_value = 1.0 / size; L.new(um.outputs[0], mp.inputs[0])
    def img(path, color=True):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
        if not color: t.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs[0], t.inputs['Vector']); return t
    a = _tex(tid, '_diff', 'albedo', '_col', 'basecolor')
    cur = None
    if a:
        cur = img(a).outputs['Color']
        ao = _tex(tid, '_ao')
        if ao:
            t = img(ao, False); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = .8
            L.new(cur, mx.inputs['A']); L.new(t.outputs['Color'], mx.inputs['B']); cur = mx.outputs['Result']
        if tint:
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
            L.new(cur, mx.inputs['A']); mx.inputs['B'].default_value = (*tint, 1); cur = mx.outputs['Result']
        L.new(cur, bs.inputs['Base Color'])
    r = _tex(tid, '_rough')
    if r:
        t = img(r, False); mt = N.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = rough_mul
        L.new(t.outputs['Color'], mt.inputs[0]); L.new(mt.outputs[0], bs.inputs['Roughness'])
    n = _tex(tid, 'nor_gl', 'normal_gl', '_nor', 'normal') if normal else None
    if n:
        t = img(n, False); nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1.2; L.new(t.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], bs.inputs['Normal'])
    _MAT_CACHE[key] = m; return m


def tex_id(*words, no=('fabric', 'leather', 'carpet', 'rock', 'grass', 'soil', 'bark', 'metal', 'brick', 'concrete', 'asphalt', 'tile', 'roof', 'cobble')):
    """STRICT texture search on the asset id only (tags lie: a fabric can be tagged 'wood'); 'no' words excluded unless asked for"""
    out = []
    for k, a in CAT.items():
        ty = a.get('type'); ty = {0: 'hdri', 1: 'texture', 2: 'model'}.get(ty, str(ty)).lower()
        if not ty.startswith('tex'): continue
        kl = k.lower()
        if all(w in kl for w in words) and not any(b in kl for b in no if b not in words): out.append(k)
    return sorted(out)


def is_flat(aid, r=.12):
    d = CAT.get(aid, {}).get('dimensions_mm')
    if not isinstance(d, (list, tuple)) or len(d) < 3: return False
    d = sorted(float(x) for x in d[:3]); return d[0] < r * d[2]


def tex_find(*words, n=None):
    """texture ids whose id/name/group/tags contain ALL words"""
    return find(tags=words, kind='texture', n=n)


def pick(cands, kind='model', indoor=True):
    """first existing id from a list of keyword tuples / explicit ids (indoor=True drops outdoor/nature/industrial props)"""
    for c in cands:
        if isinstance(c, str):
            if c in CAT: return c
            continue
        r = find(tags=c, kind=kind)
        if indoor and kind == 'model': r = [x for x in r if indoor_ok(x)]
        if r: return r[0]
    return None


SKIP_RAY = ('hr_dust', 'hh_dust', 'hr_sheer', 'hr_drape', 'hr_rod', 'hr_fairy')
BAD = ('rock', 'tree', 'grass', 'picnic', 'drill', 'jerry', 'cleaner', 'mousetrap', 'power', 'security', 'camera_', 'fence', 'shed', 'building',
       'stump', 'log_', 'barrel', 'industrial', 'gas', 'canister', 'pallet', 'cinder', 'brick', 'pipe', 'boulder', 'cliff', 'debris', 'trash', 'dumpster', 'weed', 'moss', 'leaves', 'ground', 'forest', 'bermuda', 'rock_face', 'picnic', 'outdoor', 'garden', 'lion', 'statue', 'potted_plant_02')
def indoor_ok(aid):
    a = CAT.get(aid, {}); hay = (aid + ' ' + str(a.get('name', '')) + ' ' + ' '.join(map(str, a.get('tags', [])))).lower()
    return not any(b in hay for b in BAD)


def surface_z(x, y, z0=1.9, skip=SKIP_RAY):
    """height of the first surface below (x, y) (ray cast), for putting clutter on furniture"""
    vl = bpy.context.view_layer; vl.update(); dg = bpy.context.evaluated_depsgraph_get(); o = Vector((x, y, z0))
    for _ in range(8):
        hit, loc, nrm, idx, ob, mx = bpy.context.scene.ray_cast(dg, o, Vector((0, 0, -1)))
        if not hit: return 0.0
        if ob.name in skip or any(ob.name.startswith(p) for p in skip) or nrm.z < .5: o = loc - Vector((0, 0, .002)); continue
        return loc.z
    return 0.0


def hdri(sc, hid, strength=1.0, rot=0.0):
    p = None; d = os.path.join(ROOT, 'hdris')
    for r, _, files in os.walk(d):
        for f in files:
            if f.startswith(hid) and f.endswith(('.hdr', '.exr')): p = os.path.join(r, f)
    if not p: print('hdri missing', hid); return
    w = sc.world or bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links
    bg = [n for n in N if n.bl_idname == 'ShaderNodeBackground'][0]
    env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(p, check_existing=True)
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = rot
    L.new(tc.outputs['Generated'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], env.inputs['Vector'])
    for l in list(bg.inputs['Color'].links): nt.links.remove(l)
    L.new(env.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
