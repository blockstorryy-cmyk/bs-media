# TURBO launcher (plain Python 3, no bpy). Renders one film with N parallel Blender workers, then assembles,
# upscales and finishes it with ffmpeg (NVENC when the GPU has it, x264 otherwise).
#   python turbo\run_turbo.py render "F:\BLOCK STORY\X\ep\ep.blend" [--workers 2] [--preset turbo] [--res 1920x1920]
#          [--quality] [--compat 2560]       (--compat = also write render1440\ in the old render_square layout for studio.py)
#   python turbo\run_turbo.py finish <master.mp4> <out.mp4> --size 1440x2560 [--crop vertical|horizontal|none]
#          [--audio a.flac] [--ass captions.ass] [--mood film]
#   python turbo\run_turbo.py check            (prints blender / ffmpeg / NVENC / turbo.json it will use)
import os, sys, json, glob, time, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import grade as G

CFG_PATH = os.path.join(HERE, 'turbo.json')
CFG = json.load(open(CFG_PATH)) if os.path.exists(CFG_PATH) else {}
LUTS = os.path.join(HERE, 'luts')
FONTS = os.path.join(HERE, 'fonts')
NOWIN = 0x08000000 if os.name == 'nt' else 0      # CREATE_NO_WINDOW


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def blender():
    c = [os.environ.get('BLENDER'), CFG.get('blender'), shutil.which('blender')]
    c += sorted(glob.glob(r'C:\Program Files\Blender Foundation\Blender*\blender.exe'), reverse=True)
    c += sorted(glob.glob(r'C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'))
    for p in c:
        if p and os.path.exists(p): return p
    raise SystemExit('Blender not found: set BLENDER=path\\to\\blender.exe or "blender" in turbo\\turbo.json')


def ffmpeg():
    p = os.environ.get('FFMPEG') or CFG.get('ffmpeg') or shutil.which('ffmpeg')
    if not p: raise SystemExit('ffmpeg not found on PATH')
    return p


_ENC = None
def encoder():
    """('h264_nvenc', args) if the NVIDIA encoder works on this PC, else libx264. Tested once with a real encode."""
    global _ENC
    if _ENC: return _ENC
    want = os.environ.get('TURBO_ENCODER') or CFG.get('encoder', 'auto')
    if want in ('auto', 'nvenc'):
        r = subprocess.run([ffmpeg(), '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=1280x720:d=0.2', '-c:v', 'h264_nvenc', '-f', 'null', '-'],
                           capture_output=True, creationflags=NOWIN)
        if r.returncode == 0:
            _ENC = ('h264_nvenc', ['-c:v', 'h264_nvenc', '-preset', 'p7', '-tune', 'hq', '-rc', 'vbr', '-cq', '17', '-b:v', '0',
                                   '-spatial-aq', '1', '-temporal-aq', '1', '-aq-strength', '8', '-bf', '3', '-b_ref_mode', 'middle',
                                   '-rc-lookahead', '32', '-profile:v', 'high']); return _ENC
    _ENC = ('libx264', ['-c:v', 'libx264', '-preset', 'faster', '-crf', '17', '-tune', 'film']); return _ENC


def run(cmd, **k):
    log('>', ' '.join('"%s"' % c if ' ' in str(c) else str(c) for c in cmd)[:400])
    subprocess.run(cmd, check=True, creationflags=NOWIN, **k)


def ensure_luts():
    if not glob.glob(os.path.join(LUTS, '*.cube')): G.write_luts(LUTS)


# ---------------------------------------------------------------- render
def render(blend, out=None, workers=None, preset=None, res=None, quality=False, frames=None, extra=()):
    blend = os.path.abspath(blend); out = out or os.path.join(os.path.dirname(blend), 'turbo_render')
    workers = int(workers or CFG.get('workers', 1)); preset = preset or CFG.get('preset', 'turbo')
    os.makedirs(out, exist_ok=True)
    if os.path.exists(os.path.join(out, 'master.mp4')): log('already rendered:', out); return out
    if CFG.get('cull', True) and not quality and not frames:      # 16 GB PCs: shot-culled render (one set per Blender)
        return render_cull(blend, out, preset, res)
    args = ['--out', out, '--preset', preset, '--chunk', str(CFG.get('chunk', 96))]
    if quality: args.append('--quality')
    if frames: args += ['--frames', frames]
    for k, v in CFG.get('overrides', {}).get(preset, {}).items(): args += ['--set', '%s=%s' % (k, v)]
    args += list(extra)
    pre = ['--python-expr', 'import bpy; s=bpy.context.scene; s.render.resolution_x, s.render.resolution_y = %s' % tuple(map(int, res.lower().split('x')))] if res else []
    for attempt in range(3):                                    # a crashed worker just leaves its chunk for the next round
        t0 = time.time(); procs = []
        for i in range(workers):
            lf = open(os.path.join(out, 'worker%d.log' % i), 'a')
            cmd = [blender(), '-b', blend, '--factory-startup'] if CFG.get('factory_startup') else [blender(), '-b', blend]
            cmd += pre + ['-P', os.path.join(HERE, 'render_turbo.py'), '--', '--worker', 'w%d' % i] + args
            procs.append(subprocess.Popen(cmd, stdout=lf, stderr=subprocess.STDOUT, creationflags=NOWIN))
            time.sleep(CFG.get('stagger_s', 25))               # let the first one load textures before the next starts
        for p in procs: p.wait()
        plan = json.load(open(os.path.join(out, 'plan.json')))
        miss = [a for a, b in plan['chunks'] if not os.path.exists(os.path.join(out, 'chunk_%05d.ok' % a))]
        n = sum(b - a + 1 for a, b in plan['chunks'])
        log('render pass %d: %d frames in %.1f min (%.2f s/frame), missing chunks: %s' % (attempt + 1, n, (time.time() - t0) / 60, (time.time() - t0) / n, miss))
        if not miss: break
        for a in miss:
            lk = os.path.join(out, 'chunk_%05d.lock' % a)
            if os.path.exists(lk): os.remove(lk)
    else:
        raise SystemExit('render failed 3x, see worker*.log in ' + out)
    lst = os.path.join(out, 'list.txt')
    open(lst, 'w').write(''.join("file 'chunk_%05d.mp4'\n" % a for a, b in plan['chunks']))
    run([ffmpeg(), '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(out, 'master.tmp.mp4')])
    os.replace(os.path.join(out, 'master.tmp.mp4'), os.path.join(out, 'master.mp4'))
    for f in glob.glob(os.path.join(out, 'chunk_*')): os.remove(f)
    return out


def render_cull(blend, out, preset, res=None):
    """lowmem path: run_cull.py renders PNG frames group by group (each Blender only loads what its shots see,
    killed at MEM_LIMIT_GB instead of freezing the PC), then the frames become a near-lossless master.mp4"""
    env = dict(os.environ, TURBO_PRESET=preset, TURBO_HOME=os.path.dirname(HERE))
    if res: env['RES'] = res
    step = str(os.environ.get('STEP') or CFG.get('step', 'auto'))  # auto = per shot by motion (1-4), RIFE (CUDA) makes the rest
    env['STEP'] = step; env.pop('RES_SCALE', None)              # keys always at full size: no quality loss
    t0 = time.time(); LM = os.path.join(HERE, 'lowmem')
    def cull(e):
        r = subprocess.run([sys.executable, os.path.join(LM, 'run_cull.py'), blend, 'turbo'], env=e, creationflags=NOWIN)
        if r.returncode != 0: raise SystemExit('render failed (see render_turbo.log / run_cull output next to the blend); rerun to resume')
    if CFG.get('optimize', True) and os.environ.get('OPTIMIZE') != '0':   # invisible optimizer, only where proven identical
        oj = os.path.join(os.path.dirname(blend), 'opt_turbo.json')
        if not os.path.exists(oj):
            subprocess.run([sys.executable, os.path.join(LM, 'run_cull.py'), blend, 'turbo', '--analyze-only'], env=env, creationflags=NOWIN)
            subprocess.run([sys.executable, os.path.join(LM, 'opt_check.py'), blend, 'turbo'], env=env, creationflags=NOWIN)
        if os.path.exists(oj): env['OPT_JSON'] = oj
    cull(env)
    fr = os.path.join(os.path.dirname(blend), 'frames_turbo')
    if step != '1':
        import importlib.util
        sp = importlib.util.spec_from_file_location('fast_post', os.path.join(LM, 'fast_post.py')); FP = importlib.util.module_from_spec(sp); sp.loader.exec_module(FP)
        w, h = FP.size(sorted(glob.glob(os.path.join(fr, 'f_*.png')))[0]); wh = '%dx%d' % (w, h)
        post = lambda: subprocess.run([sys.executable, os.path.join(LM, 'fast_post.py'), fr, wh], env=env, creationflags=NOWIN).returncode
        rc = post()
        if rc == 2:                                                  # AI not installed / rejected -> render the in-betweens for real
            log('in-betweens rendered normally (AI not usable)'); cull(dict(env, STEP='1')); rc = post()
        if rc != 0: raise SystemExit('fast_post failed (%d)' % rc)
        subprocess.run([sys.executable, os.path.join(LM, 'qc_fast.py'), blend, 'turbo', fr], env=env, creationflags=NOWIN)
        log('quality gate report: %s' % os.path.join(os.path.dirname(blend), 'qc_fast_turbo.txt'))
    n = len(glob.glob(os.path.join(fr, 'f_*.png'))); log('cull render: %d frames in %.1f min' % (n, (time.time() - t0) / 60))
    os.makedirs(out, exist_ok=True)
    first = min(int(os.path.basename(p)[2:-4]) for p in glob.glob(os.path.join(fr, 'f_*.png')))
    run([ffmpeg(), '-v', 'error', '-y', '-framerate', str(CFG.get('fps', 24)), '-start_number', str(first), '-i', os.path.join(fr, 'f_%04d.png'),
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv420p', os.path.join(out, 'master.tmp.mp4')])
    os.replace(os.path.join(out, 'master.tmp.mp4'), os.path.join(out, 'master.mp4'))
    shutil.rmtree(fr, ignore_errors=True); return out


def compat_square(out, size=2560):
    """old studio.py layout next to the blend: render1440\\chunk_0000.mp4 + list.txt + ALL_DONE, upscaled to size^2"""
    d = os.path.join(os.path.dirname(out), 'render1440'); os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, 'chunk_0000.mp4')
    if not os.path.exists(os.path.join(d, 'ALL_DONE')):
        name, enc = encoder(); enc = [a if a != '17' else '12' for a in enc]          # near-lossless intermediate
        run([ffmpeg(), '-v', 'error', '-y', '-i', os.path.join(out, 'master.mp4'), '-vf', G.chain(size, size, mood=None, grain=0, vignette=False, sharpen=.35) .replace(',deband=1thr=0.012:2thr=0.012:3thr=0.012:range=12:blur=1', ''),
             *enc, dst + '.tmp.mp4'])
        os.replace(dst + '.tmp.mp4', dst)
        open(os.path.join(d, 'list.txt'), 'w').write("file 'chunk_0000.mp4'\n"); open(os.path.join(d, 'ALL_DONE'), 'w').write('ok (turbo)')
    return d


# ---------------------------------------------------------------- finish
def probe_size(p):
    r = subprocess.run([ffmpeg().replace('ffmpeg', 'ffprobe'), '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p],
                       capture_output=True, text=True, creationflags=NOWIN)
    w, h = r.stdout.strip().split(',')[:2]; return int(w), int(h)


def finish(master, out_mp4, size='1440x2560', crop='auto', audio=None, ass=None, mood='film', grain=4, t_in=None, t_out=None):
    ensure_luts(); W, H = map(int, size.lower().split('x')); sw, sh = probe_size(master)
    cr = None
    if crop == 'auto': crop = 'none' if abs(sw / sh - W / H) < .01 else ('vertical' if H > W else 'horizontal')
    if crop == 'vertical': cw = int(round(sh * W / H / 2)) * 2; cr = (cw, sh, (sw - cw) // 2, 0)
    elif crop == 'horizontal': ch = int(round(sw * H / W / 2)) * 2; cr = (sw, ch, 0, (sh - ch) // 2)
    vf = G.chain(W, H, mood=mood, lut_dir=LUTS, crop=cr, grain=grain, ass=ass, fontsdir=FONTS if os.path.isdir(FONTS) else None)
    name, enc = encoder()
    cmd = [ffmpeg(), '-v', 'error', '-y']
    if t_in is not None: cmd += ['-ss', '%.3f' % t_in]
    if t_out is not None: cmd += ['-to', '%.3f' % t_out]
    cmd += ['-i', master]
    if audio:
        if t_in is not None: cmd += ['-ss', '%.3f' % t_in]
        if t_out is not None: cmd += ['-to', '%.3f' % t_out]
        cmd += ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-shortest']
    cmd += ['-vf', vf, *enc, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out_mp4 + '.tmp.mp4']
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    t0 = time.time(); run(cmd); os.replace(out_mp4 + '.tmp.mp4', out_mp4)
    log('finished %s (%s, %.1f min)' % (out_mp4, name, (time.time() - t0) / 60)); return out_mp4


def check():
    print('blender :', blender()); print('ffmpeg  :', ffmpeg()); print('encoder :', encoder()[0])
    print('turbo.json:', json.dumps(CFG, indent=1) if CFG else '(none yet - run bench.py once)')


if __name__ == '__main__':
    a = sys.argv[1:]
    def opt(n, d=None):
        return a[a.index(n) + 1] if n in a else d
    if not a or a[0] == 'check': check()
    elif a[0] == 'render':
        out = render(a[1], opt('--out'), opt('--workers'), opt('--preset'), opt('--res'), '--quality' in a, opt('--frames'))
        if '--compat' in a: compat_square(out, int(opt('--compat', 2560)))
    elif a[0] == 'finish':
        finish(a[1], a[2], opt('--size', '1440x2560'), opt('--crop', 'auto'), opt('--audio'), opt('--ass'), opt('--mood', 'film'), int(opt('--grain', 4)))
    else: print(__doc__ if __doc__ else open(__file__).read().split('\nimport')[0])
