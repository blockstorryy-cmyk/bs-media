# SHOT CULLING - each Blender process only holds what its shots can see.
# A BLOCK STORY film keeps every set (bedroom, hallway, street, ...) in ONE scene: 800+ objects, 350+ materials.
# Eevee compiles shaders, uploads textures and builds GPU geometry for EVERY render-visible object, even ones in a set
# 30 m away, and NVIDIA's driver mirrors it in RAM -> 12-17 GB before frame 1 on a 16 GB PC.
# analyze(): walks the camera shots (timeline markers), tests every renderable object's box against the camera frustum
#   (+ a margin so near off-screen shadow casters stay), and groups consecutive shots while the union stays under
#   MAX_MATERIALS. render: render_fast.py hides everything outside its group (hide_render) -> per process only one set.
# Armatures, empties, lights and cameras are never hidden (rigs and lighting stay intact).
import bpy, json, os, math
from mathutils import Vector

RENDERABLE = {'MESH', 'CURVE', 'SURFACE', 'FONT', 'META', 'VOLUME', 'CURVES', 'POINTCLOUD', 'GREASEPENCIL'}


def shots(sc):
    mk = sorted([m for m in sc.timeline_markers if m.camera], key=lambda m: m.frame)
    if not mk: return [(sc.frame_start, sc.frame_end, sc.camera)]
    out = []
    for i, m in enumerate(mk):
        a = max(sc.frame_start, m.frame); b = (mk[i + 1].frame - 1) if i + 1 < len(mk) else sc.frame_end
        if i == 0: a = sc.frame_start
        b = min(b, sc.frame_end)
        if b >= a: out.append((a, b, m.camera))
    return out


def _planes(sc, cam, margin):
    """inward-facing frustum planes (normal, d) in world space, pushed outward by margin metres"""
    M = cam.matrix_world; cd = cam.data
    fr = [M @ v for v in cd.view_frame(scene=sc)]          # 4 corners of the image plane at distance ~1 (camera space z<0)
    o = M.translation
    if cd.type == 'ORTHO':
        return None
    pl = []
    for i in range(4):
        a, b = fr[i], fr[(i + 1) % 4]
        n = (a - o).cross(b - o).normalized()
        c = sum(fr, Vector()) / 4
        if n.dot(c - o) < 0: n = -n
        pl.append((n, -n.dot(o) + margin))
    fwd = (sum(fr, Vector()) / 4 - o).normalized()
    pl.append((fwd, -fwd.dot(o) + margin))                 # in front of the camera (minus margin)
    return pl, o, fwd


def _visible(box, pl, o, fwd, far, near_r):
    if min((v - o).length for v in box) < near_r: return True
    c = sum(box, Vector()) / 8
    if (c - o).dot(fwd) - max((v - c).length for v in box) > far: return False
    for n, d in pl:
        if all(n.dot(v) + d < 0 for v in box): return False
    return True


def analyze(sc=None, margin=None, far=None, near_r=None, max_mat=None, step=None):
    sc = sc or bpy.context.scene
    margin = float(margin or os.environ.get('CULL_MARGIN', 3.0)); far = float(far or os.environ.get('CULL_FAR', 45.0))
    near_r = float(near_r or os.environ.get('CULL_NEAR', 3.0)); max_mat = int(max_mat or os.environ.get('CULL_MAX_MATERIALS', 110))
    step = int(step or os.environ.get('CULL_STEP', 12))
    cands = [ob for ob in sc.objects if ob.type in RENDERABLE and not ob.hide_render]
    dg = bpy.context.evaluated_depsgraph_get()
    per_shot = []
    for a, b, cam in shots(sc):
        keep = set(); fr = sorted(set(list(range(a, b + 1, step)) + [b]))
        for f in fr:
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
            P = _planes(sc, cam, margin)
            if P is None: keep = {ob.name for ob in cands}; break
            pl, o, fwd = P
            for ob in cands:
                if ob.name in keep: continue
                e = ob.evaluated_get(dg); box = [e.matrix_world @ Vector(v) for v in e.bound_box]
                if max((box[0] - v).length for v in box) < 1e-6: keep.add(ob.name); continue      # empty bbox (GN holders): keep
                if _visible(box, pl, o, fwd, far, near_r): keep.add(ob.name)
        per_shot.append(dict(frames=[a, b], camera=cam.name, keep=keep))
    def mats(names):
        s = set()
        for n in names:
            ob = bpy.data.objects[n]
            for sl in getattr(ob, 'material_slots', []):
                if sl.material: s.add(sl.material.name)
        return s
    groups = []
    for s in per_shot:
        if groups:
            g = groups[-1]; u = g['keep'] | s['keep']
            if len(mats(u)) <= max_mat: g['keep'] = u; g['frames'][1] = s['frames'][1]; g['shots'] += 1; continue
        groups.append(dict(frames=list(s['frames']), keep=set(s['keep']), shots=1))
    allm = len(mats({ob.name for ob in cands}))
    res = dict(objects=len(cands), materials=allm, groups=[dict(frames=g['frames'], shots=g['shots'], objects=len(g['keep']), materials=len(mats(g['keep'])),
                                                               keep=sorted(g['keep'])) for g in groups])
    sc.frame_set(sc.frame_start)
    return res


def apply(sc, group):
    keep = set(group['keep']); n = 0
    for ob in sc.objects:
        if ob.type in RENDERABLE and not ob.hide_render and ob.name not in keep: ob.hide_render = True; n += 1
    sc.frame_start, sc.frame_end = group['frames']
    print('CULL: frames %d-%d, %d objects hidden, %d kept (%d materials)' % (group['frames'][0], group['frames'][1], n, len(keep), group.get('materials', -1)), flush=True)
    return n


if __name__ == '__main__':            # blender -b X.blend [--python-expr <mode setup>] -P cull.py -- out.json
    import sys
    out = sys.argv[sys.argv.index('--') + 1]
    r = analyze()
    json.dump(r, open(out, 'w'))
    print('CULL ANALYZE: %d objects / %d materials -> %d groups: %s' % (r['objects'], r['materials'], len(r['groups']),
          ', '.join('%d-%d:%dobj/%dmat' % (g['frames'][0], g['frames'][1], g['objects'], g['materials']) for g in r['groups'])), flush=True)
