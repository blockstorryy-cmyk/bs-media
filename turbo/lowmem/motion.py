# ADAPTIVE STEP: how much moves on screen in each shot -> how many frames RIFE may safely make in between.
# Points tracked per sampled frame: the 8 box corners of every visible object (evaluated, so deforming meshes count)
# plus every pose bone head/tail of every armature (limbs, heads, faces move even when the body box does not).
# All are projected through the shot camera, so camera moves count too. The largest per-frame movement of any point
# that is on screen (pixels at render size) decides the step:
#   < 1.5 px -> 4,  < 4 px -> 3,  < 12 px -> 2,  else 1   (STEP_MAX caps it, default 4)
# Shots with particles/rain/snow/sparks or animated lights in view are capped at 2 (random per-frame detail).
# The quality gate (qc_fast.py) still checks every shot against a real frame and re-renders any that fail.
import bpy, os, re
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

RENDERABLE = {'MESH', 'CURVE', 'SURFACE', 'FONT', 'META', 'CURVES', 'POINTCLOUD', 'VOLUME'}
RULES = [(1.5, 4), (4.0, 3), (12.0, 2)]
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


def shot_steps(sc, shots, step_max=None, every=2):
    """[(a, b)] -> [step] (also prints the motion found per shot)"""
    step_max = int(step_max or os.environ.get('STEP_MAX', 4))
    W, H = sc.render.resolution_x * sc.render.resolution_percentage / 100, sc.render.resolution_y * sc.render.resolution_percentage / 100
    rnd = _randomish(sc); out = []; keep = sc.frame_current
    for a, b in shots:
        if b - a < 3: out.append(1); continue
        prev = None; worst = 0.0
        for f in list(range(a, b + 1, every)) + ([b] if (b - a) % every else []):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera
            proj = {}
            for k, p in _points(sc, dg).items():
                v = world_to_camera_view(sc, cam, p)
                if v.z > 0.05 and -0.1 <= v.x <= 1.1 and -0.1 <= v.y <= 1.1: proj[k] = (v.x * W, v.y * H)
            if prev is not None:
                d = prev[1]; gap = f - prev[0]
                for k, (x, y) in proj.items():
                    if k in d:
                        m = ((x - d[k][0]) ** 2 + (y - d[k][1]) ** 2) ** .5 / gap
                        if m > worst: worst = m
            prev = (f, proj)
        st = next((s for lim, s in RULES if worst < lim), 1)
        st = min(st, step_max, 2 if rnd else step_max)
        out.append(st)
        print('MOTION shot %d-%d: max %.1f px/frame -> step %d%s' % (a, b, worst, st, ' (particles/flicker: max 2)' if rnd and st == 2 else ''), flush=True)
    sc.frame_set(keep)
    return out
