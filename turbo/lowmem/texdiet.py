# Texture diet (shared by render_turbo.py / bench_frames.py; render_fast.py carries its own copy so it stays one file).
# Converts every external 8/16-bit texture ONCE with ffmpeg (outside Blender) to 8-bit <= TEX_CAP px and points the
# image at the copy. 16-bit PNG/TIFF maps otherwise decode to float (16 B/px): 500 library textures = 19 GB RAM.
#   import turbo.lowmem.texdiet as TD; TD.run()
import bpy, os, sys, hashlib, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor


def run(cap=None, cache=None):
    here = os.path.dirname(bpy.data.filepath)
    CAP = int(cap or os.environ.get('TEX_CAP', 1024))
    CACHE = cache or os.environ.get('TEX_CACHE') or (r'F:\BLOCK STORY\_tex_cache' if os.path.isdir('F:\\') else os.path.join(os.path.dirname(here), '_tex_cache'))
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

    return n
