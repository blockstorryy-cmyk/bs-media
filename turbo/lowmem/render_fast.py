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
full = mode in ('full', 'full1080', 'land1080')
out = os.path.join(here, 'frames_land' if mode == 'land1080' else ('frames' if full else 'preview')); os.makedirs(out, exist_ok=True)
r.resolution_x, r.resolution_y, r.resolution_percentage = (1440, 2560, 100) if mode == 'full' else ((1080, 1920, 100) if mode == 'full1080' else ((1920, 1080, 100) if mode == 'land1080' else (720, 1280, 100)))
sc.eevee.taa_render_samples = int(os.environ.get('TAA', 12)) if full else 8
r.use_persistent_data = True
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

# ------------------------------------------------------------------ texture diet (no pixel is decoded in Blender)
CAP = int(os.environ.get('TEX_CAP', 1024))
CACHE = os.environ.get('TEX_CACHE') or (r'F:\BLOCK STORY\_tex_cache' if os.path.isdir('F:\\') else os.path.join(os.path.dirname(here), '_tex_cache'))
FF = shutil.which('ffmpeg') or 'ffmpeg'
KEEP = ('.exr', '.hdr')
NOWIN = 0x08000000 if os.name == 'nt' else 0


def diet_path(src):
    st = os.stat(src); key = hashlib.md5(('%s|%d|%d|%d' % (os.path.normcase(src), st.st_size, int(st.st_mtime), CAP)).encode()).hexdigest()[:16]
    ext = '.jpg' if src.lower().endswith(('.jpg', '.jpeg')) else '.png'
    return os.path.join(CACHE, '%s_%s%s' % (os.path.splitext(os.path.basename(src))[0][:40], key, ext))


def convert(job):
    src, dst = job
    if os.path.exists(dst) and os.path.getsize(dst) > 0: return 'cached'
    sc_ = "scale='if(gte(iw,ih),min(iw,%d),-2)':'if(gte(iw,ih),-2,min(ih,%d))':flags=lanczos" % (CAP, CAP)
    enc = ['-q:v', '2', '-pix_fmt', 'yuvj444p'] if dst.endswith('.jpg') else ['-pix_fmt', 'rgba', '-compression_level', '3']
    tmp = dst + '.tmp' + os.path.splitext(dst)[1]
    p = subprocess.run([FF, '-v', 'error', '-y', '-i', src, '-vf', sc_, '-frames:v', '1'] + enc + [tmp], capture_output=True, text=True, creationflags=NOWIN)
    if p.returncode != 0 or not os.path.exists(tmp): return 'FAIL ' + p.stderr[-200:]
    os.replace(tmp, dst); return 'new'


t0 = time.time(); os.makedirs(CACHE, exist_ok=True); jobs = {}; imgs = []
for img in bpy.data.images:
    if img.source != 'FILE' or img.packed_file is not None or not img.filepath: continue
    src = os.path.normpath(bpy.path.abspath(img.filepath, library=img.library))
    if src.lower().endswith(KEEP) or not os.path.exists(src) or src.startswith(os.path.normpath(CACHE)): continue
    dst = diet_path(src); jobs[src] = dst; imgs.append((img, dst))
res = list(ThreadPoolExecutor(6).map(convert, jobs.items()))
fails = {s for (s, d), x in zip(jobs.items(), res) if x.startswith('FAIL')}
n = 0
for img, dst in imgs:
    if os.path.exists(dst) and dst not in {jobs[s] for s in fails}:
        try:
            if img.library is None: img.filepath = dst
            else: img.filepath_raw = dst                           # linked image: change only the load path
            n += 1
        except Exception as e: print('diet: keep', img.name, e)
print('TEXTURE DIET: %d images -> 8-bit <=%d px (%d converted now, %d cached, %d failed kept original) in %.0f s; cache %s'
      % (n, CAP, res.count('new'), res.count('cached'), len(fails), time.time() - t0, CACHE), flush=True)

if os.environ.get('TURBO_PRESET'):
    sys.path.insert(0, os.environ.get('TURBO_HOME', r'F:\BLOCK STORY\_turbo'))
    import turbo.settings as TS; TS.apply(sc, os.environ['TURBO_PRESET'], pct=100)
    sc.render.resolution_percentage = 100
if os.environ.get('SIMPLIFY_SUBDIV'):   # cap subdivision render levels / hair children (memory)
    r.use_simplify = True; r.simplify_subdivision_render = int(os.environ['SIMPLIFY_SUBDIV']); r.simplify_child_particles_render = float(os.environ.get('SIMPLIFY_CHILD', .5))
    print('SIMPLIFY render subdiv <=', r.simplify_subdivision_render, flush=True)
if MW: MW.stage('render', lambda m: print(m, flush=True))
print('FAST render v2', mode, sc.frame_start, sc.frame_end, flush=True)
bpy.ops.render.render(animation=True)
print('=== RENDER DONE ===', flush=True)
