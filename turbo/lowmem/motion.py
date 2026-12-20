# ADAPTIVE STEP: how much moves on screen in each shot -> how many frames RIFE may safely make in between.
# Points tracked per sampled frame: the 8 box corners of every visible object (evaluated, so deforming meshes count)
# plus every pose bone head/tail of every armature (limbs, heads, faces move even when the body box does not).
# All are projected through the shot camera, so camera moves count too. The largest per-frame movement of any point
# that is on screen is compared with the straight line between two key frames (what interpolation assumes): the largest
# step whose error stays under DEV_MAX px (default 1.5) is used (STEP_MAX caps it, default 4).
# Shots with particles/rain/snow/sparks or animated lights in view are capped at 2 (random per-frame detail).
# The quality gate (qc_fast.py) still checks every shot against a real frame and re-renders any that fail.
import bpy, os, re
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

RENDERABLE = {'MESH', 'CURVE', 'SURFACE', 'FONT', 'META', 'CURVES', 'POINTCLOUD', 'VOLUME'}
RANDOMISH = re.compile(r'rain|snow|spark|drip|drop|dust|ember|fire|smoke|particle|flicker|glitch|static|noise', re.I)


def _points(sc, dg):
    pts = {}
    for o in sc.objects:
        if o.hide_render: continue
        if o.type in RENDERABLE:
            ev = o.evaluated_get(dg); M = ev.matrix_world
            for i, c in enumerate(ev.bound_box): pts[(o.name, i)] = M @ Vector(c)
        elif o.type == 'ARMATURE' and o.pose:
            M = o.matrix_world
            for b in o.pose.bones:
                pts[(o.name, b.name, 0)] = M @ b.head; pts[(o.name, b.name, 1)] = M @ b.tail
    return pts


def _randomish(sc):
    for o in sc.objects:
        if o.hide_render: continue
        if getattr(o, 'particle_systems', None) and len(o.particle_systems): return True
        if o.type in RENDERABLE and RANDOMISH.search(o.name): return True
        if o.type == 'LIGHT' and ((o.data.animation_data and o.data.animation_data.action) or (o.animation_data and o.animation_data.drivers)): return True
    return False


def shot_steps(sc, shots, step_max=None, every=1):
    """[(a, b)] -> [step]. What decides is NOT how much moves (RIFE follows a steady pan or a walking character
    perfectly) but how far the true position of every tracked point strays from a straight line between two key
    frames: that error is exactly what an interpolated frame would get wrong. Largest step whose worst error over the
    whole shot stays under DEV_MAX px (default 1.5) wins; handheld shake / sudden moves -> small step."""
    step_max = int(step_max or os.environ.get('STEP_MAX', 4)); dev_max = float(os.environ.get('DEV_MAX', 1.5))
    W, H = sc.render.resolution_x * sc.render.resolution_percentage / 100, sc.render.resolution_y * sc.render.resolution_percentage / 100
    rnd = _randomish(sc); out = []; keep = sc.frame_current
    for a, b in shots:
        if b - a < 3: out.append(1); continue
        P = {}
        for f in range(a, b + 1):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera; pr = {}
            for k, p in _points(sc, dg).items():
                v = world_to_camera_view(sc, cam, p)
                if v.z > 0.05 and -0.1 <= v.x <= 1.1 and -0.1 <= v.y <= 1.1: pr[k] = (v.x * W, v.y * H)
            P[f] = pr
        best, errs = 1, {}
        for st in range(2, min(step_max, 2 if rnd else step_max) + 1):
            keys = sorted(set(range(a, a + (b - a) // st * st + 1, st)) | {b}); worst = 0.0
            for k0, k1 in zip(keys, keys[1:]):
                p0, p1 = P[k0], P[k1]
                for f in range(k0 + 1, k1):
                    u = (f - k0) / (k1 - k0); pf = P[f]
                    for key, (x, y) in pf.items():
                        if key in p0 and key in p1:
                            lx = p0[key][0] + (p1[key][0] - p0[key][0]) * u; ly = p0[key][1] + (p1[key][1] - p0[key][1]) * u
                            e = ((x - lx) ** 2 + (y - ly) ** 2) ** .5
                            if e > worst: worst = e
                if worst > dev_max: break
            errs[st] = worst
            if worst <= dev_max: best = st
            else: break
        out.append(best)
        print('MOTION shot %d-%d: interpolation error %s px -> step %d%s' % (a, b, ', '.join('s%d %.1f' % kv for kv in errs.items()), best,
              ' (particles/flicker: max 2)' if rnd else ''), flush=True)
    sc.frame_set(keep)
    return out
