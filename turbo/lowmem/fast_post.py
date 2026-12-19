# FAST POST: turns a STEP=2 / RES_SCALE render into a full-frame-rate, full-size PNG sequence (same names as a normal
# render, so render_all.ps1 / run_turbo continue unchanged).
#   python fast_post.py <frames_dir> <W>x<H>
# 1) RIFE v4.6 (free, GPU/Vulkan) creates every missing in-between frame, shot by shot (never across a cut)
# 2) Real-ESRGAN animevideov3 (free, GPU/Vulkan) upscales x2 (x3/x4 if needed), Lanczos lands it on exactly WxH
# Tools are downloaded once from their official GitHub releases into <_turbo>\tools\.
import os, sys, json, glob, shutil, subprocess, zipfile, urllib.request, time, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.environ.get('TURBO_TOOLS') or os.path.join(os.path.dirname(os.path.dirname(HERE)), 'tools')
WIN = os.name == 'nt'; NOWIN = 0x08000000 if WIN else 0
URL = {'rife': 'https://github.com/nihui/rife-ncnn-vulkan/releases/download/20221029/rife-ncnn-vulkan-20221029-%s.zip' % ('windows' if WIN else 'ubuntu'),
       'esr': 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-%s.zip' % ('windows' if WIN else 'ubuntu')}
EXE = {'rife': 'rife-ncnn-vulkan', 'esr': 'realesrgan-ncnn-vulkan'}
FF = shutil.which('ffmpeg') or 'ffmpeg'
FP = shutil.which('ffprobe') or (FF[:-6] + 'ffprobe' + FF[-4:] if FF.lower().endswith('ffmpeg.exe') else 'ffprobe')
GPU = os.environ.get('NCNN_GPU', '0')        # -1 = CPU (slow, but immune to driver problems)


def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)


def tool(k):
    d = os.path.join(TOOLS, k); exe = EXE[k] + ('.exe' if WIN else '')
    hit = glob.glob(os.path.join(d, '**', exe), recursive=True)
    if not hit:
        os.makedirs(d, exist_ok=True); z = os.path.join(d, 'dl.zip'); log('downloading', URL[k])
        urllib.request.urlretrieve(URL[k], z); zipfile.ZipFile(z).extractall(d); os.remove(z)
        hit = glob.glob(os.path.join(d, '**', exe), recursive=True)
        if not WIN: os.chmod(hit[0], 0o755)
    return hit[0]


def run(cmd, soft=False):
    r = subprocess.run(cmd, capture_output=True, text=True, creationflags=NOWIN)
    bad = r.returncode != 0 or 'failed -4' in (r.stderr or '') or 'DEVICE_LOST' in (r.stderr or '')
    if bad and soft: log('tool failed:', ' '.join(map(str, cmd[:2])), (r.stderr or '')[-300:].replace('\n', ' ')); return False
    if bad: raise SystemExit('failed: %s\n%s' % (' '.join(cmd[:3]), r.stderr[-1500:]))
    return True


def luma(p):
    """mean brightness 0..255 of a 32x32 thumbnail (black-frame check)"""
    r = subprocess.run([FF, '-v', 'error', '-i', p, '-vf', 'scale=32:32,format=gray', '-f', 'rawvideo', '-'], capture_output=True, creationflags=NOWIN)
    b = r.stdout; return sum(b) / len(b) if b else 0.0


def sane(out, ref):
    """AI output exists, has a size and is not black/blank compared with the frame it came from"""
    if not os.path.exists(out) or os.path.getsize(out) < 1000: return False
    lr = luma(ref); return not (lr > 8 and luma(out) < .35 * lr)


def size(p):
    r = subprocess.run([FP, '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True, creationflags=NOWIN)
    return tuple(map(int, r.stdout.strip().split(',')[:2]))


def main():
    fd = os.path.abspath(sys.argv[1]); W, H = map(int, sys.argv[2].lower().split('x'))
    done = os.path.join(fd, 'FAST_POST_DONE')
    if os.path.exists(done): log('already post-processed'); return
    pre = 'p_' if glob.glob(os.path.join(fd, 'p_*.png')) and not glob.glob(os.path.join(fd, 'f_*.png')) else 'f_'
    def fp(f): return os.path.join(fd, '%s%04d.png' % (pre, f))
    def ok(f): return os.path.exists(fp(f)) and os.path.getsize(fp(f)) > 0
    shots = []
    for j in glob.glob(os.path.join(fd, 'shots_*.json')): shots += [tuple(s) for s in json.load(open(j))['shots']]
    shots = sorted(set(shots))
    # ---- 1) in-betweens
    rife = None; n_new = 0; t0 = time.time()
    for a, b in shots:
        miss = [f for f in range(a, b + 1) if not ok(f)]
        if not miss: continue
        k = (b - a) // 2; keys = [a + 2 * j for j in range(k + 1)]
        if not all(ok(f) for f in keys): raise SystemExit('shot %d-%d: rendered frames missing, render first' % (a, b))
        rife = rife or tool('rife'); tmp = tempfile.mkdtemp(prefix='rife_'); ti, to = os.path.join(tmp, 'i'), os.path.join(tmp, 'o'); os.makedirs(ti); os.makedirs(to)
        for i, f in enumerate(keys): shutil.copy(fp(f), os.path.join(ti, '%08d.png' % (i + 1)))
        if len(keys) >= 2:
            good = run([rife, '-i', ti, '-o', to, '-n', str(2 * len(keys)), '-m', os.path.join(os.path.dirname(rife), 'rife-v4.6'), '-f', '%08d.png', '-g', GPU], soft=True)
            outs = [os.path.join(to, '%08d.png' % (2 * j + 2)) for j in range(len(keys) - 1)]
            if not good or not all(sane(o, fp(keys[j])) for j, o in enumerate(outs)):
                shutil.rmtree(tmp, ignore_errors=True)
                log('RIFE unusable on this PC/driver (failed or black frames) -> nothing written; render the in-betweens normally (exit 2)')
                sys.exit(2)
            for j, o in enumerate(outs):                  # output 2j+2 = halfway between key j and key j+1
                f = keys[j] + 1
                if not ok(f): shutil.move(o, fp(f)); n_new += 1
        for f in range(a, b + 1):                         # 1-frame gaps RIFE could not cover (should not happen): hold previous
            if not ok(f) and ok(f - 1): shutil.copy(fp(f - 1), fp(f)); n_new += 1
        shutil.rmtree(tmp, ignore_errors=True)
    log('RIFE: %d in-between frames in %.1f min' % (n_new, (time.time() - t0) / 60))
    # ---- 2) upscale
    frames = sorted(glob.glob(os.path.join(fd, pre + '*.png')))
    w, h = size(frames[0])
    if (w, h) != (W, H):
        t0 = time.time(); s = 2 if max(W / w, H / h) <= 2.05 else (3 if max(W / w, H / h) <= 3.05 else 4)
        esr = tool('esr'); up = fd + '_up'; os.makedirs(up, exist_ok=True)
        good = os.environ.get('NO_ESRGAN') != '1' and run([esr, '-i', fd, '-o', up, '-n', 'realesr-animevideov3-x%d' % s, '-s', str(s), '-m', os.path.join(os.path.dirname(esr), 'models'), '-f', 'png', '-g', GPU], soft=True)
        ups = sorted(glob.glob(os.path.join(up, pre + '*.png')))
        if good and (len(ups) != len(frames) or not all(sane(u, os.path.join(fd, os.path.basename(u))) for u in ups[::max(1, len(ups) // 12)])):
            good = False; log('Real-ESRGAN output missing/black -> fallback')
        if not good:                                      # fallback: Lanczos + contrast-adaptive sharpening (no AI, never black)
            shutil.rmtree(up, ignore_errors=True); os.makedirs(up)
            first = int(os.path.basename(frames[0])[len(pre):-4])
            run([FF, '-v', 'error', '-y', '-start_number', str(first), '-i', os.path.join(fd, pre + '%04d.png'), '-vf', 'scale=%d:%d:flags=lanczos,cas=0.5' % (W, H),
                 '-start_number', str(first), os.path.join(up, pre + '%04d.png')])
            s = 0; log('upscaled with Lanczos+CAS fallback')
        if size(glob.glob(os.path.join(up, pre + '*.png'))[0]) != (W, H):
            first = int(os.path.basename(frames[0])[len(pre):-4])
            run([FF, '-v', 'error', '-y', '-start_number', str(first), '-i', os.path.join(up, pre + '%04d.png'), '-vf', 'scale=%d:%d:flags=lanczos' % (W, H),
                 '-start_number', str(first), os.path.join(up, 'L' + pre + '%04d.png')])
            for f in glob.glob(os.path.join(up, 'L' + pre + '*.png')): os.replace(f, os.path.join(up, os.path.basename(f)[1:]))
        for f in glob.glob(os.path.join(up, pre + '*.png')): os.replace(f, os.path.join(fd, os.path.basename(f)))
        shutil.rmtree(up, ignore_errors=True)
        log('upscale (x%d, 0 = Lanczos fallback): %d frames %dx%d -> %dx%d in %.1f min' % (s, len(frames), w, h, W, H, (time.time() - t0) / 60))
    open(done, 'w').write('%dx%d' % (W, H))


if __name__ == '__main__': main()
