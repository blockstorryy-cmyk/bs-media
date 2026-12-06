# VIRAL v5 look (Blender 5.3 / Eevee). The reference look: saturated toy-like colours, glowing practical lights (bloom),
# soft GI + AO, warm lamp light against deep-blue night, shallow DOF on close-ups, motion blur on fast moves, whip-pans
# between locations. Everything here is cheap at render time: compositor ops run on the GPU after the Eevee pass.
#   import viral.look as look; look.apply(bpy.context.scene, mood='night')     (after rs.setup())
#   look.apply_whips(film.shots)                                              (after Film.cameras())
import math
import bpy
from mathutils import Quaternion

MOODS = {
    #           exposure, saturation, bloom threshold, bloom strength, bloom size(0..1), gain tint (r,g,b)
    'day':      (0.00, 1.14, 1.00, .28, .55, (1.00, 1.00, 1.00)),
    'interior': (0.10, 1.12, 0.85, .32, .55, (1.03, 1.00, .96)),
    'night':    (0.95, 1.20, 0.80, .45, .65, (.98, 1.00, 1.04)),   # reference night = bright saturated blue, faces always readable
    'horror':   (0.60, 1.08, 0.75, .40, .70, (.96, 1.00, 1.05)),
    'epic':     (0.05, 1.16, 0.80, .40, .70, (1.04, 1.00, .95)),
}


def _set(o, a, v):
    try: setattr(o, a, v); return True
    except Exception as e: print('look: skip', a, e); return False


def _inp(node, name, v):
    for s in node.inputs:
        if s.name == name and hasattr(s, 'default_value'):
            try: s.default_value = v; return True
            except Exception as e: print('look: skip input', name, e)
    return False


def apply(sc=None, mood='day', samples=None):
    """colour management + compositor (bloom, saturation, lift/gain, subtle lens dispersion). Safe to call twice."""
    sc = sc or bpy.context.scene; ex, sat, th, st, size, gain = MOODS.get(mood, MOODS['day'])
    vs = sc.view_settings; _set(vs, 'view_transform', 'AgX'); _set(vs, 'look', 'AgX - Medium High Contrast'); _set(vs, 'exposure', ex)
    r = sc.render; _set(r, 'filter_size', 1.20); _set(r, 'use_motion_blur', True); _set(r, 'motion_blur_shutter', .35)
    ee = sc.eevee
    if samples: _set(ee, 'taa_render_samples', samples)
    ng = bpy.data.node_groups.get('VIRAL_LOOK') or bpy.data.node_groups.new('VIRAL_LOOK', 'CompositorNodeTree')
    ng.nodes.clear()
    if not any(i.in_out == 'OUTPUT' for i in ng.interface.items_tree): ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    N = ng.nodes.new; L = ng.links.new
    rl = N('CompositorNodeRLayers'); rl.location = (-900, 0)
    gl = N('CompositorNodeGlare'); gl.location = (-650, 0)
    _inp(gl, 'Type', 'Bloom'); _inp(gl, 'Quality', 'Medium'); _inp(gl, 'Threshold', th); _inp(gl, 'Strength', st); _inp(gl, 'Size', size); _inp(gl, 'Saturation', 1.0)
    hs = N('CompositorNodeHueSat'); hs.location = (-420, 0); _inp(hs, 'Saturation', sat)
    cb = N('CompositorNodeColorBalance'); cb.location = (-200, 0)
    try:   # Lift/Gamma/Gain (default type): warm or cool the highlights per mood, lift shadows a touch (toy-like, never crushed)
        for s in cb.inputs:
            if s.identifier == 'Gain Color': s.default_value = (*gain, 1)
            elif s.identifier == 'Lift Base': s.default_value = .015
    except Exception as e: print('look: colour balance', e)
    ld = N('CompositorNodeLensdist'); ld.location = (20, 0); _inp(ld, 'Distortion', 0.0); _inp(ld, 'Dispersion', .006)
    out = N('NodeGroupOutput'); out.location = (240, 0)
    L(rl.outputs['Image'], gl.inputs['Image']); L(gl.outputs['Image'], hs.inputs['Image']); L(hs.outputs['Image'], cb.inputs['Image']); L(cb.outputs['Image'], ld.inputs['Image']); L(ld.outputs['Image'], out.inputs[0])
    sc.compositing_node_group = ng
    _set(sc.render, 'use_compositing', True)
    return ng


def keyframe_mood(sc, t_mood, fps=24):
    """switch exposure per location (list of (t, mood)) - constant keys so a cut changes the grade, not a fade"""
    for t, m in t_mood:
        sc.view_settings.exposure = MOODS[m][0]; sc.view_settings.keyframe_insert('exposure', frame=round(t * fps) + 1)
    act = sc.animation_data.action if sc.animation_data else None
    if act:
        for fc in _fcurves(act):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def _fcurves(act):
    try: return [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    except Exception: return list(getattr(act, 'fcurves', []))


def apply_whips(shots, frames=4, deg=38.0):
    """whip-pan between locations: last frames of the outgoing shot and first frames of the incoming one get a fast
    yaw swing (same direction), motion blur smears it -> reads as one fast camera move (reference uses it on every jump)."""
    n = 0
    for i, x in enumerate(shots):
        cam = x.get('cam')
        if cam is None or not cam.animation_data or not cam.animation_data.action: continue
        sgn = 1 if (i % 2) else -1
        fcs = {}
        for fc in _fcurves(cam.animation_data.action):
            if fc.data_path == 'rotation_quaternion': fcs[fc.array_index] = fc
        if len(fcs) != 4: continue
        def swing(f, ang):
            ks = [{int(round(k.co[0])): k for k in fcs[j].keyframe_points}.get(f) for j in range(4)]
            if any(k is None for k in ks): return
            q = Quaternion([k.co[1] for k in ks]); q2 = Quaternion((0, 0, 1), ang) @ q
            for j in range(4): ks[j].co[1] = q2[j]
        if x.get('whip_out'):
            for k in range(frames):
                u = (k + 1) / frames; swing(x['f1'] - frames + 1 + k, sgn * math.radians(deg) * u * u)
            n += 1
        if x.get('whip_in'):
            sp = -1 if ((i - 1) % 2 == 0) else 1   # continue the previous shot's swing direction
            for k in range(frames):
                u = 1 - k / frames; swing(x['f0'] + k, -sp * math.radians(deg) * u * u)
        for fc in fcs.values(): fc.update()
    return n


KEY = {'night': (45, (.62, .76, 1.0)), 'horror': (40, (.70, .80, 1.0)), 'interior': (14, (1.0, .9, .78)), 'epic': (10, (1.0, .88, .72)), 'day': (0, (1, 1, 1))}


def face_key(film, mood_of):
    """per-shot soft key light on the subject (camera side, 35 deg up, shadowless = cheap). Night shots stay blue and
    moody but faces and expressions are always readable - the reference never hides a face in the dark."""
    sc = film.sc; ld = bpy.data.lights.new('viral_key', 'POINT'); ld.shadow_soft_size = 1.2
    try: ld.use_shadow = False
    except Exception: pass
    ob = bpy.data.objects.new('viral_key', ld); film.coll.objects.link(ob)
    for x in film.shots:
        if 'pts' not in x: continue
        j = len(x['pts']) // 2; p, a = x['pts'][j], x['aimp'][j]; v = (a - p); d = min(max(v.length, .8), 12); v.normalize()
        rt = v.cross((0, 0, 1)); rt = rt.normalized() if rt.length > .01 else rt
        pos = a - v * d * .55 + rt * d * .35; pos.z += d * .35
        k, col = KEY.get(mood_of(x), KEY['day']); f = x['f0']
        ob.location = pos; ob.keyframe_insert('location', frame=f)
        ld.energy = k * d * d; ld.color = col; ld.keyframe_insert('energy', frame=f); ld.keyframe_insert('color', frame=f)
    for idb in (ob, ld):
        if idb.animation_data and idb.animation_data.action:
            for fc in _fcurves(idb.animation_data.action):
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    return ob
