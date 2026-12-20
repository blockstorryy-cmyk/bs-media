# FAST POST: turns a STEP=2 / RES_SCALE render into a full-frame-rate, full-size PNG sequence (same names as a normal
# render, so render_all.ps1 / run_turbo continue unchanged).
#   python fast_post.py <frames_dir> <W>x<H>
# 1) RIFE v4.6 creates every missing in-between frame, shot by shot (never across a cut)
# 2) Real-ESRGAN (general-x4v3, keeps real textures) upscales, then lands on exactly WxH
# Backend (AI_BACKEND): torch (default when tools\aienv exists: CUDA, see INSTALL_AI_CUDA.bat) | ncnn (Vulkan builds,
# crash on the RTX PC with this driver, opt-in only) | none. Every AI frame is validated (garbage/black -> rejected):
# rejected in-betweens -> exit 2 (render them normally), rejected upscale -> Lanczos+CAS. AI_UP=lanczos skips AI upscaling.
import os, sys, json, glob, shutil, subprocess, zipfile, urllib.request, time, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.environ.get('TURBO_TOOLS') or os.path.join(os.path.dirname(os.path.dirname(HERE)), 'tools')
WIN = os.name == 'nt'; NOWIN = 0x08000000 if WIN else 0
URL = {'rife': 'https://github.com/nihui/rife-ncnn-vulkan/releases/download/20221029/rife-ncnn-vulkan-20221029-%s.zip' % ('windows' if WIN else 'ubuntu'),
       'esr': 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-%s.zip' % ('windows' if WIN else 'ubuntu')}
EXE = {'rife': 'rife-ncnn-vulkan', 'esr': 'realesrgan-ncnn-vulkan'}
FF = shutil.which('ffmpeg') or 'ffmpeg'
FP = shutil.which('ffprobe') or (FF[:-6] + 'ffprobe' + FF[-4:] if FF.lower().endswith('ffmpeg.exe') else 'ffprobe')
_py = lambda d: os.path.join(d, 'Scripts' if WIN else 'bin', 'python.exe' if WIN else 'python')
AIPY = os.environ.get('AI_PY') or next((p for p in (_py(os.path.join(TOOLS, 'aienv')), _py(os.path.join(os.path.dirname(TOOLS), 'venv312'))) if os.path.exists(p)), _py(os.path.join(TOOLS, 'aienv')))
AIT = os.path.join(HERE, 'ai_torch.py')
BACKEND = os.environ.get('AI_BACKEND') or ('torch' if os.path.exists(AIPY) else 'none')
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


def torch_job(kind, job):
    """run ai_torch.py in its own CUDA venv; True only if every output passed validation"""
    jf = os.path.join(tempfile.gettempdir(), 'ai_job_%d_%s.json' % (os.getpid(), kind)); json.dump(job, open(jf, 'w'))
    try:
        r = subprocess.run([AIPY, '-I', AIT, kind, jf], capture_output=True, text=True, creationflags=NOWIN)
        for ln in ((r.stdout or '') + (r.stderr or '')).splitlines():
            if '[ai]' in ln or 'Error' in ln or 'Traceback' in ln: print(ln, flush=True)
        if r.returncode != 0: log('AI %s rejected/failed (code %d)' % (kind, r.returncode))
        return r.returncode == 0
    finally:
        os.remove(jf)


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


def rife_ncnn(todo, fp, tmp, outs):
    """opt-in Vulkan path, one call per run of consecutive keys"""
    rife = tool('rife'); runs = []
    for k0, k1, f in todo:
        if runs and runs[-1][-1][1] == k0: runs[-1].append((k0, k1, f))
        else: runs.append([(k0, k1, f)])
    for n, r in enumerate(runs):
        keys = [r[0][0]] + [x[1] for x in r]; ti, to = os.path.join(tmp, 'i%d' % n), os.path.join(tmp, 'o%d' % n); os.makedirs(ti); os.makedirs(to)
        for i, f in enumerate(keys): shutil.copy(fp(f), os.path.join(ti, '%08d.png' % (i + 1)))
        if not run([rife, '-i', ti, '-o', to, '-n', str(2 * len(keys)), '-m', os.path.join(os.path.dirname(rife), 'rife-v4.6'), '-f', '%08d.png', '-g', GPU], soft=True): return False
        for j, (k0, k1, f) in enumerate(r): outs[f] = os.path.join(to, '%08d.png' % (2 * j + 2))   # output 2j+2 = halfway key j..j+1
    return True


def main():
    fd = os.path.abspath(sys.argv[1]); W, H = map(int, sys.argv[2].lower().split('x'))
    done = os.path.join(fd, 'FAST_POST_DONE')
    if os.path.exists(done): log('already post-processed'); return
    pre = 'p_' if glob.glob(os.path.join(fd, 'p_*.png')) and not glob.glob(os.path.join(fd, 'f_*.png')) else 'f_'
    def fp(f): return os.path.join(fd, '%s%04d.png' % (pre, f))
    def ok(f): return os.path.exists(fp(f)) and os.path.getsize(fp(f)) > 0
    shots = {}                                            # (a, b) -> step (smallest seen: a re-render with step 1 wins)
    for j in glob.glob(os.path.join(fd, 'shots_*.json')):
        J = json.load(open(j)); steps = J.get('steps') or [max(1, int(J.get('step', 1)))] * len(J['shots'])
        for s_, st in zip(J['shots'], steps): shots[tuple(s_)] = min(st, shots.get(tuple(s_), 99))
    # ---- 1) in-betweens
    n_new = 0; t0 = time.time(); todo = []                # (key0, key1, frame) for every missing in-between
    for (a, b), st in sorted(shots.items()):
        if all(ok(f) for f in range(a, b + 1)): continue
        keys = sorted(set(range(a, a + (b - a) // st * st + 1, st)) | {b})
        if not all(ok(f) for f in keys): raise SystemExit('shot %d-%d: rendered frames missing, render first' % (a, b))
        for k0, k1 in zip(keys, keys[1:]):
            todo += [(k0, k1, f) for f in range(k0 + 1, k1) if not ok(f)]
    if todo:
        tmp = tempfile.mkdtemp(prefix='rife_', dir=os.path.dirname(fd)); outs = {}
        if BACKEND == 'torch':
            pairs = [[fp(k0), fp(k1), os.path.join(tmp, 'm%04d.png' % f), (f - k0) / (k1 - k0)] for k0, k1, f in todo]
            good = torch_job('rife', {'pairs': pairs})
            outs = {f: p[2] for (k0, k1, f), p in zip(todo, pairs)}
        elif BACKEND == 'ncnn' and any(k1 - k0 > 2 for k0, k1, f in todo):
            good = False; log('ncnn backend only does halfway frames; step > 2 needs the CUDA backend')
        elif BACKEND == 'ncnn':
            good = rife_ncnn(todo, fp, tmp, outs)
        else:
            good = False; log('no AI backend installed (run INSTALL_AI_CUDA.bat)')
        good = good and all(os.path.exists(o) and sane(o, fp(f - 1)) for f, o in list(outs.items())[::max(1, len(outs) // 20)])
        if not good:
            shutil.rmtree(tmp, ignore_errors=True)
            log('in-betweens not usable -> nothing written; render the in-betweens normally (exit 2)')
            sys.exit(2)
        for f, o in outs.items():
            if not ok(f): shutil.move(o, fp(f)); n_new += 1
        shutil.rmtree(tmp, ignore_errors=True)
    for a, b in shots:                                    # 1-frame tail gaps (should not happen): hold previous
        for f in range(a, b + 1):
            if not ok(f) and ok(f - 1): shutil.copy(fp(f - 1), fp(f)); n_new += 1
    log('RIFE: %d in-between frames in %.1f min' % (n_new, (time.time() - t0) / 60))
    # ---- 2) upscale
    frames = sorted(glob.glob(os.path.join(fd, pre + '*.png')))
    w, h = size(frames[0])
    if (w, h) != (W, H):
        t0 = time.time(); s = 2 if max(W / w, H / h) <= 2.05 else (3 if max(W / w, H / h) <= 3.05 else 4)
        up = fd + '_up'; shutil.rmtree(up, ignore_errors=True); os.makedirs(up, exist_ok=True)
        use_ai = os.environ.get('NO_ESRGAN') != '1' and os.environ.get('AI_UP', 'ai') != 'lanczos'
        if use_ai and BACKEND == 'torch':
            good = torch_job('up', {'W': W, 'H': H, 'items': [[f, os.path.join(up, os.path.basename(f))] for f in frames]}); s = 4
        elif use_ai and BACKEND == 'ncnn':
            esr = tool('esr')
            good = run([esr, '-i', fd, '-o', up, '-n', 'realesr-animevideov3-x%d' % s, '-s', str(s), '-m', os.path.join(os.path.dirname(esr), 'models'), '-f', 'png', '-g', GPU], soft=True)
        else:
            good = False
        ups = sorted(glob.glob(os.path.join(up, pre + '*.png')))
        if good and (len(ups) != len(frames) or not all(sane(u, os.path.join(fd, os.path.basename(u))) for u in ups[::max(1, len(ups) // 12)])):
            good = False; log('AI upscale output missing/black -> fallback')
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
