# INVISIBLE OPTIMIZER - less work for Eevee where the camera cannot see the difference.
# For the frames of one render group it measures how big every object ever gets on screen (bounding box projected
# through the shot cameras) and then, only for objects that stay small:
#   * lowers Subdivision/Multires render levels (every level = 4x polygons; a 40-pixel prop does not need level 3)
#   * adds a Decimate (collapse) to static, very dense meshes down to ~2 polygons per covered pixel
# Characters/deforming meshes (armature, shape keys, animated) never get Decimate. Objects that come close to the
# camera are never touched. opt_check.py renders frames with and without this and only enables it per group when
# the images match (SSIM >= 0.99); render_fast.py applies it when OPT_JSON says the group passed (or OPT=1).
import bpy, os, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

RENDERABLE = {'MESH', 'CURVE', 'SURFACE', 'FONT', 'META'}
SUB_RULES = [(0.02, 0), (0.06, 1), (0.15, 2)]              # max screen fraction -> max subdivision render level
DEC_MAX_FRAC = float(os.environ.get('OPT_DEC_MAX_FRAC', 0.2))   # decimate only objects never bigger than 20 % of the frame
DEC_PER_PX = float(os.environ.get('OPT_POLYS_PER_PX', 2.0))
DEC_MIN_POLYS = 5000


def _shots(sc):
    import cull
    return [s for s in cull.shots(sc) if s[1] >= sc.frame_start and s[0] <= sc.frame_end]


def _frac(sc, cam, ob):
    """largest side of the object's projected box as a fraction of the frame (1.0 if it reaches behind the camera)"""
    M = ob.matrix_world; pts = [world_to_camera_view(sc, cam, M @ Vector(c)) for c in ob.bound_box]
    front = [p for p in pts if p.z > 0.05]
    if not front: return 0.0                                     # wholly behind the camera: not seen in this frame
    if len(front) < 8: return 1.0                                # straddles the camera plane: treat as big
    xs = [p.x for p in pts]; ys = [p.y for p in pts]
    if max(xs) < 0 or min(xs) > 1 or max(ys) < 0 or min(ys) > 1: return 0.0   # wholly outside the frame (not clipped:
                                                                  # a big object half in view keeps its full size)
    ar = sc.render.resolution_x / max(1, sc.render.resolution_y)
    w = (max(xs) - min(xs)) * (ar if ar > 1 else 1); h = (max(ys) - min(ys)) * (1 / ar if ar < 1 else 1)
    return min(1.0, max(w, h))


def _deforms(ob):
    if ob.data and getattr(ob.data, 'shape_keys', None): return True
    if any(m.type in ('ARMATURE', 'MESH_DEFORM', 'SURFACE_DEFORM', 'HOOK', 'LATTICE', 'CLOTH', 'SOFT_BODY', 'WAVE', 'DISPLACE') for m in ob.modifiers): return True
    if ob.animation_data and ob.animation_data.action: return True
    return False


def measure(sc, per_shot=3):
    obs = [o for o in sc.objects if o.type in RENDERABLE and not o.hide_render]
    big = {o.name: 0.0 for o in obs}; keep_f = sc.frame_current
    for a, b, cam in _shots(sc):
        a = max(a, sc.frame_start); b = min(b, sc.frame_end)
        for f in sorted({a, (a + b) // 2, b} if per_shot >= 3 else {a, b}):
            sc.frame_set(f); c = sc.camera or cam
            for o in obs:
                if big[o.name] < 1.0: big[o.name] = max(big[o.name], _frac(sc, c, o))
    sc.frame_set(keep_f)
    return big


def apply(sc, verbose=True, level=1):
    """level 1 = geometry only; level 2 = + light influence cut-off (lights stop computing where they add < 3 %)"""
    if level >= 2:
        ee = sc.eevee
        if hasattr(ee, 'light_threshold') and ee.light_threshold < .03: ee.light_threshold = .03
    big = measure(sc); H = max(sc.render.resolution_x, sc.render.resolution_y)
    n_sub = n_dec = 0; saved = 0
    for name, s in big.items():
        ob = sc.objects.get(name)
        if ob is None or ob.type != 'MESH': continue
        cap = next((lv for lim, lv in SUB_RULES if s < lim), None)
        for m in ob.modifiers:
            if m.type in ('SUBSURF', 'MULTIRES') and cap is not None:
                attr = 'render_levels'
                cur = getattr(m, attr, 0)
                if cur > cap: setattr(m, attr, cap); n_sub += 1; saved += len(ob.data.polygons) * (4 ** cur - 4 ** cap)
        if s < DEC_MAX_FRAC and not _deforms(ob) and not any(m.type == 'DECIMATE' for m in ob.modifiers):
            px = (s * H) ** 2
            sub = max([getattr(m, 'render_levels', 0) for m in ob.modifiers if m.type in ('SUBSURF', 'MULTIRES')] or [0])
            polys = len(ob.data.polygons) * (4 ** sub)
            target = max(200, DEC_PER_PX * px)
            if polys > DEC_MIN_POLYS and polys > 2 * target:
                d = ob.modifiers.new('TURBO_OPT_DECIMATE', 'DECIMATE'); d.decimate_type = 'COLLAPSE'
                d.ratio = max(0.05, target / polys); d.use_collapse_triangulate = False
                d.show_viewport = False; n_dec += 1; saved += polys * (1 - d.ratio)
    if verbose:
        print('OPTIMIZE L%d: %d objects measured, %d subdivision caps, %d decimated, ~%.1fM render polygons saved'
              % (level, len(big), n_sub, n_dec, saved / 1e6), flush=True)
    return dict(measured=len(big), subdiv=n_sub, decimated=n_dec, saved=saved)
