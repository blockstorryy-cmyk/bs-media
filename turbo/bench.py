# TURBO auto-tune: run ONCE per PC (and again after a big engine change). ~15-25 min, GPU must be free.
#   python turbo\bench.py "F:\BLOCK STORY\<series>\<ep>\<ep>.blend" [--res 1920x1920] [--min-ssim 0.975]
# 1) renders the same 5 frames with every preset, measures warm s/frame
# 2) upscales the reduced-resolution presets back to full size exactly like the real finish, compares each frame to
#    'reference' (old settings) with SSIM -> the fastest preset that still looks the same wins
# 3) tests 1 vs 2 (vs 3) Blender workers in parallel and keeps the count with the best throughput
# 4) writes turbo\turbo.json (used by run_turbo.py / RENDER_DAY.bat) and prints the time a full day will take
import os, sys, json, time, subprocess, shutil, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run_turbo as RT

a = sys.argv[1:]
def opt(n, d=None): return a[a.index(n) + 1] if n in a else d
BLEND = os.path.abspath(a[0]); RES = opt('--res'); MIN = float(opt('--min-ssim', .97)); OUT = os.path.join(os.path.dirname(BLEND), '_turbo_bench')
PRESETS = ['reference', 'quality', 'fast100', 'balanced', 'turbo', 'ultra_fast']
os.makedirs(OUT, exist_ok=True)


def frames_of_blend():
    r = subprocess.run([RT.blender(), '-b', BLEND, '--python-expr', 'import bpy; s=bpy.context.scene; print("FR", s.frame_start, s.frame_end, s.render.resolution_x, s.render.resolution_y)'],
                       capture_output=True, text=True, creationflags=RT.NOWIN)
    m = re.search(r'FR (\d+) (\d+) (\d+) (\d+)', r.stdout); f0, f1, w, h = map(int, m.groups()); return f0, f1, w, h


def bench(preset, frames, tag='', extra=()):
    cmd = [RT.blender(), '-b', BLEND, '-P', os.path.join(HERE, 'bench_frames.py'), '--', '--preset', preset, '--frames', ','.join(map(str, frames)), '--out', os.path.join(OUT, tag or 'single')]
    if RES: cmd += ['--res', RES]
    return subprocess.Popen(cmd + list(extra), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, creationflags=RT.NOWIN)


def result(p):
    out = p.communicate()[0]; m = re.search(r'BENCH_JSON (.*)', out)
    if not m: open(os.path.join(OUT, 'fail.log'), 'a').write(out[-5000:]); raise SystemExit('bench render failed, see ' + OUT + '\\fail.log')
    return json.loads(m.group(1))


def ssim(a_png, b_png, w, h, up):
    fa = '[0:v]scale=%d:%d:flags=lanczos,cas=0.45[a]' % (w, h) if up else '[0:v]null[a]'     # same path as the real finish
    r = subprocess.run([RT.ffmpeg(), '-v', 'info', '-i', a_png, '-i', b_png, '-filter_complex',
                        fa + ';[1:v]scale=%d:%d[b];[a][b]ssim' % (w, h), '-f', 'null', '-'],
                       capture_output=True, text=True, creationflags=RT.NOWIN)
    m = re.search(r'All:([\d.]+)', r.stderr); return float(m.group(1)) if m else 0.0


f0, f1, W, H = frames_of_blend()
if RES: W, H = map(int, RES.split('x'))
n = f1 - f0 + 1; FR = [f0 + int(n * k / 6) for k in range(1, 6)]
print('film %s: frames %d-%d, %dx%d, bench frames %s' % (os.path.basename(BLEND), f0, f1, W, H, FR), flush=True)
R = {}
for p in PRESETS:
    r = result(bench(p, FR)); r['spf'] = sum(r['times']) / len(r['times']); R[p] = r
    print('  %-10s %.2f s/frame (warm-up %.0f s)' % (p, r['spf'], r['warmup']), flush=True)
for p in PRESETS:
    s = [ssim(os.path.join(OUT, 'single', '%s_f%05d.png' % (p, f)), os.path.join(OUT, 'single', 'reference_f%05d.png' % f), W, H, R[p]['pct'] < 100) for f in FR]
    R[p]['ssim'] = min(s); print('  %-10s SSIM vs reference: min %.4f' % (p, min(s)), flush=True)
ok = [p for p in PRESETS if R[p]['ssim'] >= MIN or p == 'reference']
best = min(ok, key=lambda p: R[p]['spf'])
print('=> preset: %s (%.2f s/frame, %.1fx faster than reference, SSIM %.4f)' % (best, R[best]['spf'], R['reference']['spf'] / R[best]['spf'], R[best]['ssim']), flush=True)
# parallel workers: same frames split over k Blenders at once
thr = {1: R[best]['spf']}
for k in ((2, 3) if '--try-parallel' in a else ()):     # only on PCs with RAM to spare (32 GB+): 2 Blenders = 2x RAM
    t = time.time(); ps = [bench(best, FR, 'par%d_%d' % (k, i)) for i in range(k)]
    rs = [result(p) for p in ps]
    thr[k] = max(sum(r['times']) for r in rs) / (len(FR) * k)        # wall time of the steady part per frame
    print('  %d workers: %.2f s/frame effective' % (k, thr[k]), flush=True)
    if thr[k] > thr[k - 1] * .93: break                                 # no real gain (GPU already full or out of VRAM)
workers = min(thr, key=thr.get)
spf = thr[workers]
cfg = RT.CFG; cfg.update(dict(preset=best, workers=workers, blender=RT.blender(), ffmpeg=RT.ffmpeg(), encoder=RT.encoder()[0], chunk=96,
                              bench=dict(when=time.strftime('%Y-%m-%d %H:%M'), blend=BLEND, res=[W, H],
                                         presets={p: dict(spf=round(R[p]['spf'], 3), ssim=round(R[p]['ssim'], 4)) for p in PRESETS},
                                         workers={str(k): round(v, 3) for k, v in thr.items()})))
json.dump(cfg, open(RT.CFG_PATH, 'w'), indent=1)
day = 4 * 120 * 24
print('\n=== turbo.json written: preset %s, %d worker(s), encoder %s ===' % (best, workers, cfg['encoder']))
print('    one day (4 x 2 min, %d frames): ~%.0f min of rendering  (old settings: ~%.0f min)' % (day, day * spf / 60, day * R['reference']['spf'] / 60))
shutil.rmtree(OUT, ignore_errors=True)
