# FAST render v2 (LOW-MEMORY) - drop-in replacement for F:\BLOCK STORY\_render\render_fast.py (same modes, same outputs).
#   blender -b hr1.blend -P render_fast.py -- full|full1080|land1080|preview      -> frames\f_####.png etc. (resumable)
# Why v2 (2026-12-19): HORROR_V2 scenes (500 images / 686 Mpix) pulled 14-19 GB of RAM before frame 1 on a 16 GB PC.
#  - Blender decodes every 16-bit PNG / TIFF texture (Poly Haven normal/rough maps) into FLOAT buffers = 16 bytes/pixel,
#    so 686 Mpix becomes ~11 GB + mipmaps, and the old "RAM guard" (img.size / img.scale on every image) loaded all of
#    them at full size first, i.e. it caused exactly the overflow it tried to prevent.
#  - v2 never touches pixels inside Blender. It lists the image FILES (no decode), converts each one ONCE with ffmpeg
#    (outside Blender, 6 at a time) to an 8-bit file capped at 1024 px - the size the GPU already used
#    (gl_texture_limit CLAMP_1024), so nothing changes on screen - and points the image at that copy.
#    8-bit + 1024 px: ~4 MB per texture instead of up to 270 MB. Expected RAM ~3-5 GB, VRAM ~3-4 GB.
#  - Cache: F:\BLOCK STORY\_tex_cache (env TEX_CACHE), shared by all episodes, so only the first episode pays (~2-4 min).
#  - HDR/EXR images (world light) are kept as they are; packed images and generated images are untouched.
# Env: TEX_CAP=1024 (px), TAA=12 (samples), TURBO_PRESET=fast100|balanced|... (optional turbo.settings preset)
import bpy, os, sys, hashlib, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.environ.get('TURBO_LOWMEM', r'F:\BLOCK STORY\_turbo\turbo\lowmem')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:                       # watchdog: stop Blender at MEM_LIMIT_GB (default 13 of 16) instead of freezing the whole PC
    import memwatch as MW; MW.start(float(os.environ.get('MEM_LIMIT_GB', 13)), lambda m: print(m, flush=True))
except Exception as e: MW = None; print('memwatch not found (copy memwatch.py next to render_fast.py)', e)

mode = (sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'full')
sc = bpy.context.scene; r = sc.render; here = os.path.dirname(bpy.data.filepath)
full = mode in ('full', 'full1080', 'land1080', 'turbo')   # turbo = TURBO pipeline: resolution from env RES (e.g. 1920x1920)
out = os.environ.get('OUT_DIR') or os.path.join(here, {'land1080': 'frames_land', 'turbo': 'frames_turbo'}.get(mode, 'frames' if full else 'preview')); os.makedirs(out, exist_ok=True)
if os.environ.get('FRAMES'): sc.frame_start, sc.frame_end = map(int, os.environ['FRAMES'].split('-'))   # e.g. FRAMES=1-1 for a memory test
if mode == 'turbo':
    if os.environ.get('RES'): r.resolution_x, r.resolution_y = map(int, os.environ['RES'].lower().split('x'))
    r.resolution_percentage = 100
else: r.resolution_x, r.resolution_y, r.resolution_percentage = (1440, 2560, 100) if mode == 'full' else ((1080, 1920, 100) if mode == 'full1080' else ((1920, 1080, 100) if mode == 'land1080' else (720, 1280, 100)))
sc.eevee.taa_render_samples = int(os.environ.get('TAA', 12)) if full else 8
if os.environ.get('SHADER_WORKERS'):                     # fewer parallel shader compilers = much lower RAM peak at load (same image)
    try:
        _ps = bpy.context.preferences.system; _ps.shader_compilation_method = 'THREAD'; _ps.gpu_shader_workers = int(os.environ['SHADER_WORKERS'])
        print('LOWMEM: shader compile THREAD x%s' % os.environ['SHADER_WORKERS'], flush=True)
    except Exception as _e: print('shader workers skip', _e, flush=True)
r.use_persistent_data = os.environ.get('NO_PERSIST') != '1'   # persistent = faster frames, but keeps a 2nd copy of the scene in RAM
try: bpy.context.preferences.system.gl_texture_limit = 'CLAMP_1024'
except Exception as e: print('texlimit', e)
r.use_overwrite = False; r.use_placeholder = True
r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'; r.image_settings.compression = 15
r.filepath = os.path.join(out, ('f_' if full else 'p_') + '####')
sc.frame_step = 1
if mode == 'land1080':
    for cam in bpy.data.cameras: cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 30.0
mk = sorted([m for m in sc.timeline_markers if m.camera], key=lambda m: m.frame)
if mk: sc.camera = mk[0].camera
if os.environ.get('CULL_JSON'):                          # shot culling: hide everything this group's cameras never see
    import json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import cull; cull.apply(sc, json.load(open(os.environ['CULL_JSON']))['groups'][int(os.environ['CULL_GROUP'])])
    if os.environ.get('FRAMES'): sc.frame_start, sc.frame_end = map(int, os.environ['FRAMES'].split('-'))   # FRAMES wins over the group range
    if mk: sc.camera = [m.camera for m in mk if m.frame <= sc.frame_start][-1] if any(m.frame <= sc.frame_start for m in mk) else mk[0].camera

# invisible optimizer (optimize.py): only for groups opt_check.py proved look identical (OPT_JSON), or OPT=1 forced
_opt = os.environ.get('OPT') == '1'
if os.environ.get('OPT') != '0' and not _opt and os.environ.get('OPT_JSON') and os.path.exists(os.environ['OPT_JSON']):
    import json as _oj; _opt = _oj.load(open(os.environ['OPT_JSON'])).get('groups', {}).get(os.environ.get('CULL_GROUP', '0'))
    _opt = 1 if _opt is True else int(_opt or 0)
elif _opt: _opt = int(os.environ.get('OPT_LEVEL', 1))
if _opt:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import optimize; optimize.apply(sc, level=_opt)

# ------------------------------------------------------------------ material dedup: identical node trees -> one material (one shader)
def _mat_sig(m):
    if not m.use_nodes or not m.node_tree: return None
    nt = m.node_tree; parts = []
    for n in sorted(nt.nodes, key=lambda n: n.name):
        vals = []
        for i in n.inputs:
            if not i.is_linked and hasattr(i, 'default_value'):
                v = i.default_value
                try: v = tuple(round(x, 4) for x in v)
                except TypeError: v = round(v, 4) if isinstance(v, float) else v
                vals.append((i.identifier, v))
        extra = (getattr(getattr(n, 'image', None), 'filepath', None), getattr(n, 'operation', None), getattr(n, 'blend_type', None),
                 getattr(n, 'data_type', None), getattr(getattr(n, 'node_tree', None), 'name', None), getattr(n, 'uv_map', None),
                 getattr(n, 'interpolation', None), getattr(n, 'projection', None))
        parts.append((n.bl_idname, n.name, tuple(vals), extra))
    links = sorted((l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier) for l in nt.links)
    return hash((tuple(parts), tuple(links), m.blend_method if hasattr(m, 'blend_method') else '', tuple(m.diffuse_color)))
if os.environ.get('MAT_DEDUP', '1') == '1':
    seen = {}; remap = {}; n_used = len([m for m in bpy.data.materials if m.users])
    for m in bpy.data.materials:
        try: sg = _mat_sig(m)
        except Exception: sg = None
        if sg is None: continue
        if sg in seen: remap[m] = seen[sg]
        else: seen[sg] = m
    nd = 0
    for ob in sc.objects:
        for sl in getattr(ob, 'material_slots', []):
            if sl.material in remap:
                try: sl.material = remap[sl.material]; nd += 1
                except Exception: pass
    print('MATERIAL DEDUP: %d materials -> %d unique (%d slots remapped)' % (n_used, len(seen), nd), flush=True)

# ------------------------------------------------------------------ texture diet (no pixel is decoded in Blender)
CAP = int(os.environ.get('TEX_CAP', 1024))              # textures on big surfaces (walls, floors, terrain, characters' clothes)
CAP_SMALL = int(os.environ.get('TEX_CAP_SMALL', 512))   # textures used only by small props (< 1.5 m): never fill the frame at 1080p
BIG = float(os.environ.get('TEX_BIG_M', 1.5))
CACHE = os.environ.get('TEX_CACHE') or (r'F:\BLOCK STORY\_tex_cache' if os.path.isdir('F:\\') else os.path.join(os.path.dirname(here), '_tex_cache'))
FF = shutil.which('ffmpeg') or 'ffmpeg'
KEEP = ('.exr', '.hdr')
NOWIN = 0x08000000 if os.name == 'nt' else 0


def diet_path(src, cap):
    st = os.stat(src); key = hashlib.md5(('%s|%d|%d|%d' % (os.path.normcase(src), st.st_size, int(st.st_mtime), cap)).encode()).hexdigest()[:16]
    ext = '.jpg' if src.lower().endswith(('.jpg', '.jpeg')) else '.png'
    return os.path.join(CACHE, '%s_%s%s' % (os.path.splitext(os.path.basename(src))[0][:40], key, ext))


def convert(job):
    src, (dst, CAP) = job
    if os.path.exists(dst) and os.path.getsize(dst) > 0: return 'cached'
    sc_ = "scale='if(gte(iw,ih),min(iw,%d),-2)':'if(gte(iw,ih),-2,min(ih,%d))':flags=lanczos" % (CAP, CAP)
    enc = ['-q:v', '2', '-pix_fmt', 'yuvj444p'] if dst.endswith('.jpg') else ['-pix_fmt', 'rgba', '-compression_level', '3']
    tmp = dst + '.tmp' + os.path.splitext(dst)[1]
    p = subprocess.run([FF, '-v', 'error', '-y', '-i', src, '-vf', sc_, '-frames:v', '1'] + enc + [tmp], capture_output=True, text=True, creationflags=NOWIN)
    if p.returncode != 0 or not os.path.exists(tmp): return 'FAIL ' + p.stderr[-200:]
    os.replace(tmp, dst); return 'new'


t0 = time.time(); os.makedirs(CACHE, exist_ok=True); jobs = {}; imgs = []
# biggest object size each image is used on (materials -> objects; node groups count as used everywhere -> big)
mat_size = {}
for ob in sc.objects:
    if ob.hide_render: continue
    d = max(ob.dimensions) if hasattr(ob, 'dimensions') else 0
    for sl in getattr(ob, 'material_slots', []):
        if sl.material: mat_size[sl.material] = max(mat_size.get(sl.material, 0), d)
# screen-aware cap: a texture never needs more pixels than its object ever covers on screen (x TEX_SCREEN_X for UV
# atlases / close-ups). A book cover that stays 20 px tall gets 128 px instead of 512 - the same picture, a fraction
# of the RAM. Measured through the shot cameras of this group's frames (optimize.measure).
mat_px = {}
if os.environ.get('TEX_SCREEN', '1') != '0':
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import optimize as _OP
        _H = max(r.resolution_x, r.resolution_y); _X = float(os.environ.get('TEX_SCREEN_X', 4))
        for _n, _fr in _OP.measure(sc).items():
            _o = sc.objects.get(_n)
            for sl in getattr(_o, 'material_slots', []):
                if sl.material: mat_px[sl.material] = max(mat_px.get(sl.material, 0), _fr * _H * _X)
    except Exception as _e: print('TEX_SCREEN skipped:', _e, flush=True); mat_px = {}
img_px = {}
for m, px in mat_px.items():
    if m.use_nodes:
        for nd in m.node_tree.nodes:
            im = getattr(nd, 'image', None)
            if im is not None: img_px[im.name] = max(img_px.get(im.name, 0), px)
            if nd.bl_idname == 'ShaderNodeGroup' and nd.node_tree:
                for n2 in nd.node_tree.nodes:
                    if getattr(n2, 'image', None) is not None: img_px[n2.image.name] = 1e9
img_size = {}
for m, d in mat_size.items():
    if m.use_nodes:
        for nd in m.node_tree.nodes:
            im = getattr(nd, 'image', None)
            if im is not None: img_size[im.name] = max(img_size.get(im.name, 0), d)
            if nd.bl_idname == 'ShaderNodeGroup' and nd.node_tree:
                for n2 in nd.node_tree.nodes:
                    if getattr(n2, 'image', None) is not None: img_size[n2.image.name] = 99
for img in bpy.data.images:
    if img.source != 'FILE' or img.packed_file is not None or not img.filepath: continue
    src = os.path.normpath(bpy.path.abspath(img.filepath, library=img.library))
    if src.lower().endswith(KEEP) or not os.path.exists(src) or src.startswith(os.path.normpath(CACHE)): continue
    cap = CAP if img_size.get(img.name, 99) >= BIG else CAP_SMALL
    if mat_px and img.name in img_px:                      # never bigger than the screen can show, never under 128 px
        p2 = 128
        while p2 < img_px[img.name] and p2 < cap: p2 *= 2
        cap = min(cap, p2)
    if src in jobs and jobs[src][1] >= cap: pass
    else: jobs[src] = (diet_path(src, cap), cap)
    imgs.append((img, src))
res = list(ThreadPoolExecutor(6).map(convert, jobs.items()))
fails = {s for (s, d), x in zip(jobs.items(), res) if x.startswith('FAIL')}
faildst = {jobs[s][0] for s in fails}
n = 0
for img, src in imgs:                                     # every user of a file gets its biggest needed version
    dst = jobs[src][0]
    if os.path.exists(dst) and dst not in faildst:
        try:
            if img.library is None: img.filepath = dst
            else: img.filepath_raw = dst                           # linked image: change only the load path
            n += 1
        except Exception as e: print('diet: keep', img.name, e)
print('TEXTURE SCREEN CAP: %d images sized to their on-screen size (%d at <=256 px)' % (sum(1 for v in img_px.values() if v < 1e9), sum(1 for d, c in jobs.values() if c <= 256)), flush=True)
print('TEXTURE DIET: %d images -> 8-bit, %d at <=%d px (big surfaces), %d at <=%d px (small props); %d converted now, %d cached, %d failed kept original; %.0f s; cache %s'
      % (n, sum(1 for d, c in jobs.values() if c == CAP), CAP, sum(1 for d, c in jobs.values() if c != CAP), CAP_SMALL, res.count('new'), res.count('cached'), len(fails), time.time() - t0, CACHE), flush=True)

# ------------------------------------------------------------------ tiny-prop proxy (PROXY_PX, e.g. 24)
# Props that NEVER get bigger than PROXY_PX on screen in this group (a book on a far shelf, a watch on a dresser)
# keep their exact mesh and place but share ONE material whose colour/roughness come from per-object values baked
# from their own textures (average colour). Hundreds of materials + textures become one -> the RAM peak of sets
# with ~300 Poly Haven props drops, the picture stays the same at that size.
if os.environ.get('PROXY_PX') and mat_px is not None:
    try:
        LIM = float(os.environ['PROXY_PX']); _H = max(r.resolution_x, r.resolution_y)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import optimize as _OP
        _big = _OP.measure(sc)
        pm = bpy.data.materials.get('TURBO_PROXY') or bpy.data.materials.new('TURBO_PROXY'); pm.use_nodes = True
        nt = pm.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        if 'bs_col' not in nt.nodes:
            a1 = nt.nodes.new('ShaderNodeAttribute'); a1.name = 'bs_col'; a1.attribute_type = 'OBJECT'; a1.attribute_name = 'bs_proxy_col'
            a2 = nt.nodes.new('ShaderNodeAttribute'); a2.name = 'bs_rough'; a2.attribute_type = 'OBJECT'; a2.attribute_name = 'bs_proxy_rough'
            nt.links.new(a1.outputs['Color'], bs.inputs['Base Color']); nt.links.new(a2.outputs['Fac'], bs.inputs['Roughness'])
        _avg = {}
        def _avgcol(path):
            if path in _avg: return _avg[path]
            pr = subprocess.run([FF, '-v', 'error', '-i', path, '-vf', 'scale=1:1:flags=area,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True, creationflags=NOWIN)
            c = tuple((b / 255.0) ** 2.2 for b in pr.stdout[:3]) if len(pr.stdout) >= 3 else None; _avg[path] = c; return c
        def _base(m):
            if not (m and m.use_nodes): return (0.5, 0.5, 0.5), 0.6
            b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            col = tuple(b.inputs['Base Color'].default_value[:3]) if b else (0.5, 0.5, 0.5); rough = b.inputs['Roughness'].default_value if b else 0.6
            src = b.inputs['Base Color'].links[0].from_node if b and b.inputs['Base Color'].is_linked else None
            img = getattr(src, 'image', None) or next((n.image for n in m.node_tree.nodes if getattr(n, 'image', None)), None)
            if img is not None:
                pth = bpy.path.abspath(img.filepath_raw or img.filepath, library=img.library)
                if os.path.exists(pth): col = _avgcol(pth) or col
            return col, rough
        n_px = 0
        for ob in sc.objects:
            if ob.type != 'MESH' or ob.hide_render or _big.get(ob.name, 1.0) * _H >= LIM or not ob.material_slots: continue
            if any(m.type in ('ARMATURE',) for m in ob.modifiers): continue        # characters never
            mats = [sl.material for sl in ob.material_slots if sl.material]
            if not mats or any(getattr(m, 'surface_render_method', 'DITHERED') == 'BLENDED' for m in mats): continue   # glass etc. keep theirs
            col, rough = _base(mats[0])
            ob['bs_proxy_col'] = (col[0], col[1], col[2], 1.0); ob['bs_proxy_rough'] = float(rough)
            for sl in ob.material_slots: sl.link = 'OBJECT'; sl.material = pm
            n_px += 1
        used = {sl.material for o in sc.objects if not o.hide_render for sl in getattr(o, 'material_slots', []) if sl.material}
        print('PROXY: %d tiny props (< %g px on screen) share 1 material -> %d materials left in this group' % (n_px, LIM, len(used)), flush=True)
    except Exception as _e: print('PROXY skipped:', _e, flush=True)

# ------------------------------------------------------------------ Eevee memory (GPU buffers; NVIDIA's OpenGL driver mirrors them in RAM)
ee = sc.eevee
def _s(o, a, v):
    try: setattr(o, a, v)
    except Exception as e: print('lowmem skip', a, e)
VT = os.environ.get('VOL_TILE', '4')                    # filmlook uses tile 2 = 16x the froxels of the default 8; 4 keeps the shafts
if int(getattr(ee, 'volumetric_tile_size', '8')) < int(VT): _s(ee, 'volumetric_tile_size', VT)
_s(ee, 'volumetric_samples', min(ee.volumetric_samples, int(os.environ.get('VOL_SAMPLES', 48))))
_s(ee, 'shadow_pool_size', os.environ.get('SHADOW_POOL', '512'))
try:
    rt = ee.ray_tracing_options
    if rt.resolution_scale == '1': _s(rt, 'resolution_scale', '2')
except Exception: pass
_s(ee, 'gi_irradiance_pool_size', os.environ.get('IRR_POOL', '16'))
_s(ee, 'gi_cubemap_resolution', os.environ.get('CUBEMAP', '256'))
print('LOWMEM eevee: vol tile %s samples %d, shadow pool %s, rt %s' % (ee.volumetric_tile_size, ee.volumetric_samples, ee.shadow_pool_size, getattr(getattr(ee, 'ray_tracing_options', None), 'resolution_scale', '-')), flush=True)

if os.environ.get('TURBO_PRESET'):
    sys.path.insert(0, os.environ.get('TURBO_HOME', r'F:\BLOCK STORY\_turbo'))
    import turbo.settings as TS; TS.apply(sc, os.environ['TURBO_PRESET'], pct=100)
    sc.render.resolution_percentage = 100
# memory experiments / switches (MEMTEST2 measures each): MBLUR=0 (motion blur keeps prev+next geometry = up to 3x mesh
# memory), NO_VOLUME=1 (world fog off), NO_RT=1 (ray tracing buffers off), SHADOW_POOL=256
if os.environ.get('MBLUR') == '0': r.use_motion_blur = False; print('LOWMEM: motion blur off', flush=True)
if os.environ.get('NO_RT') == '1': _s(ee, 'use_raytracing', False); print('LOWMEM: ray tracing off', flush=True)
if os.environ.get('NO_VOLUME') == '1' and sc.world and sc.world.use_nodes:
    for l in list(sc.world.node_tree.links):
        if l.to_socket.name == 'Volume': sc.world.node_tree.links.remove(l)
    print('LOWMEM: world volume off', flush=True)
if os.environ.get('NO_SHADOW') == '1':
    for l in bpy.data.lights: _s(l, 'use_shadow', False)
    print('PROFILE: shadows off', flush=True)
if os.environ.get('NO_JITTER') == '1':                  # soft-shadow jitter re-renders every shadow map on every TAA sample
    for l in bpy.data.lights: _s(l, 'use_shadow_jitter', False)
    print('PROFILE: shadow jitter off', flush=True)
if os.environ.get('SHADOW_RES'):                         # scene shadow resolution scale (1 = full)
    _s(ee, 'shadow_resolution_scale', float(os.environ['SHADOW_RES'])); print('PROFILE: shadow resolution', os.environ['SHADOW_RES'], flush=True)
if os.environ.get('LIGHT_THRESHOLD'): _s(ee, 'light_threshold', float(os.environ['LIGHT_THRESHOLD']))
if os.environ.get('NO_GI') == '1': _s(ee, 'fast_gi_method', 'AMBIENT_OCCLUSION_ONLY'); _s(ee, 'use_fast_gi', False); print('PROFILE: fast GI off', flush=True)
if os.environ.get('SIMPLIFY_SUBDIV'):   # cap subdivision render levels / hair children (memory)
    r.use_simplify = True; r.simplify_subdivision_render = int(os.environ['SIMPLIFY_SUBDIV']); r.simplify_child_particles_render = float(os.environ.get('SIMPLIFY_CHILD', .5))
    print('SIMPLIFY render subdiv <=', r.simplify_subdivision_render, flush=True)
if MW: MW.stage('render', lambda m: print(m, flush=True))
print('FAST render v2', mode, sc.frame_start, sc.frame_end, flush=True)
# FAST mode: RES_SCALE=0.5 renders at half size (Real-ESRGAN brings it back to full size in fast_post.py),
# STEP=2 renders every other frame of every shot (+ each shot's last frame); RIFE fills the gaps, never across a cut.
SCALE = float(os.environ.get('RES_SCALE', 1)); _st = os.environ.get('STEP', '1'); STEP = 2 if _st == 'auto' else int(_st)
if SCALE < 1: r.resolution_percentage = max(10, int(round(100 * SCALE)))
mk2 = sorted([m for m in sc.timeline_markers if m.camera], key=lambda m: m.frame)
F0, F1 = sc.frame_start, sc.frame_end
cuts = sorted({F0} | {m.frame for m in mk2 if F0 < m.frame <= F1})
shots_ = [(a, (cuts[i + 1] - 1) if i + 1 < len(cuts) else F1) for i, a in enumerate(cuts)]
import json as _j
if _st == 'auto' and not os.environ.get('QC_FRAMES'):   # adaptive: calm shots every 3rd/4th frame, fast ones every frame
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import motion
        steps_ = motion.shot_steps(sc, shots_)
    except Exception as _e:
        print('MOTION failed (%s) -> step 2 everywhere' % _e, flush=True); steps_ = [2] * len(shots_)
    sc.frame_start, sc.frame_end = F0, F1
else:
    steps_ = [STEP] * len(shots_)
_j.dump(dict(shots=shots_, steps=steps_, step=max(steps_ or [1]), scale=SCALE, size=[r.resolution_x, r.resolution_y]),
        open(os.path.join(out, 'shots_%d_%d.json' % (F0, F1)), 'w'))
if os.environ.get('QC_FRAMES'):                          # quality-gate reference stills at full size, full settings
    for f in [int(x) for x in os.environ['QC_FRAMES'].split(',') if x]:
        sc.frame_start = sc.frame_end = f; sc.frame_step = 1; _t = time.time(); bpy.ops.render.render(animation=True)
        print('QC_FRAME_TIME %d %.3f' % (f, time.time() - _t), flush=True)
    sc.frame_start, sc.frame_end = F0, F1
elif max(steps_ or [1]) <= 1:
    bpy.ops.render.render(animation=True)
else:
    for (a, b), st in zip(shots_, steps_):
        k = (b - a) // st
        sc.frame_start, sc.frame_end, sc.frame_step = a, a + k * st, st
        bpy.ops.render.render(animation=True)
        if a + k * st != b:
            sc.frame_start = sc.frame_end = b; sc.frame_step = 1; bpy.ops.render.render(animation=True)
    sc.frame_start, sc.frame_end, sc.frame_step = F0, F1, 1
print('=== RENDER DONE ===', flush=True)
