# OPT CHECK: proves the invisible optimizer (optimize.py) changes nothing you can see, group by group.
#   python opt_check.py <ep.blend> <mode>          (cull_<mode>.json must exist: run_cull.py ... --analyze-only)
# For each render group: renders the same test frames (3 spread over the group) with OPT=0, then optimizer level 2
# (geometry + light cut-off); if that is not identical (SSIM >= OPT_MIN, default 0.99, every frame) level 1 (geometry
# only); else off. Also measures s/frame and GPU power (nvidia-smi) -> energy per frame before/after.
# Writes opt_<mode>.json {"groups": {"0": 2, ...}} (render_fast.py uses it via OPT_JSON), opt_<mode>.txt and
# opt_before_after_<mode>.png (left = original, right = optimized) for a visual check.
import os, sys, json, glob, re, shutil, subprocess, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run_cull as RC
import qc_fast as QC
MIN = float(os.environ.get('OPT_MIN', .99))
SMI = shutil.which('nvidia-smi')
NOWIN = RC.NOWIN


class Power:
    """samples GPU board power once a second while a render runs"""
    def __init__(self): self.w = []; self.on = True; self.t = threading.Thread(target=self.run, daemon=True); self.t.start()
    def run(self):
        while self.on and SMI:
            try:
                r = subprocess.run([SMI, '--query-gpu=power.draw,utilization.gpu', '--format=csv,noheader,nounits'], capture_output=True, text=True, timeout=5, creationflags=NOWIN)
                p, u = [float(x) for x in r.stdout.strip().splitlines()[0].split(',')]
                if u > 30: self.w.append(p)                  # only while the GPU is really rendering
            except Exception: pass
            time.sleep(1)
    def stop(self): self.on = False; self.t.join(3); return sum(self.w) / len(self.w) if self.w else 0.0


def frame_times(logf, since):
    txt = open(logf, encoding='utf-8', errors='replace').read()[since:]
    return [float(t) for f, t in re.findall(r'QC_FRAME_TIME (\d+) ([\d.]+)', txt)]


def main():
    blend, mode = os.path.abspath(sys.argv[1]), sys.argv[2]; d = os.path.dirname(blend)
    C = json.load(open(os.path.join(d, 'cull_%s.json' % mode))); logf = os.path.join(d, 'opt_check_%s.log' % mode)
    res = {}; rep = open(os.path.join(d, 'opt_%s.txt' % mode), 'w', encoding='utf-8'); pic = None; tot = [0.0, 0.0, 0.0, 0.0]
    base = {k: v for k, v in os.environ.items() if k not in ('STEP', 'RES_SCALE', 'QC_FRAMES', 'FRAMES', 'OPT', 'OPT_JSON', 'OPT_LEVEL')}
    for gi, g in enumerate(C['groups']):
        a, b = g['frames']; L = b - a + 1
        test = sorted({a + int(L * k / 4) for k in (1, 2, 3)})
        def render(level):
            qd = os.path.join(d, '_optchk_%s_%d_%d' % (mode, gi, level)); shutil.rmtree(qd, ignore_errors=True)
            open(logf, 'a').close(); since = os.path.getsize(logf); pw = Power()
            RC.blender(['-b', blend, '--disable-autoexec', '-P', os.path.join(HERE, 'render_fast.py'), '--', mode],
                       dict(base, CULL_JSON=os.path.join(d, 'cull_%s.json' % mode), CULL_GROUP=str(gi), OUT_DIR=qd,
                            OPT='1' if level else '0', OPT_LEVEL=str(level), QC_FRAMES=','.join(map(str, test))), logf)
            w = pw.stop(); t = frame_times(logf, since)
            spf = sum(t[1:]) / (len(t) - 1) if len(t) > 1 else (t[0] if t else 0.0)    # first frame = shader warm-up
            return qd, spf, w
        q0, s0, w0 = render(0); lvl, s1, w1, q1 = 0, s0, w0, None
        for level in (2, 1):
            q, s, w = render(level); ss = []
            for f in test:
                p0 = glob.glob(os.path.join(q0, '*%04d.png' % f)); p1 = glob.glob(os.path.join(q, '*%04d.png' % f))
                ss.append(QC.ssim(p0[0], p1[0]) if p0 and p1 else 0.0)
            RC.log('OPT group %d level %d: SSIM %s, %.2f -> %.2f s/frame' % (gi, level, ['%.4f' % x for x in ss], s0, s))
            if ss and min(ss) >= MIN:
                lvl, s1, w1, q1 = level, s, w, q; smin = min(ss); break
            shutil.rmtree(q, ignore_errors=True)
        res[str(gi)] = lvl
        e0, e1 = w0 * s0 / 3.6, (w1 * s1 / 3.6 if lvl else w0 * s0 / 3.6)         # mWh per frame
        tot[0] += s0 * L; tot[1] += (s1 if lvl else s0) * L; tot[2] += e0 * L; tot[3] += e1 * L
        rep.write('group %d frames %d-%d: %s  %.2f -> %.2f s/frame (%.2fx), GPU %.0f W -> %.0f W, %.1f -> %.1f mWh/frame\n' % (
            gi, a, b, ('level %d ON (SSIM min %.4f)' % (lvl, smin)) if lvl else 'OFF (difference visible)',
            s0, s1 if lvl else s0, s0 / s1 if lvl and s1 else 1.0, w0, w1 if lvl else w0, e0, e1)); rep.flush()
        if q1 and not os.path.exists(os.path.join(d, 'opt_before_after_%s.png' % mode)):
            f = test[len(test) // 2]; p0 = glob.glob(os.path.join(q0, '*%04d.png' % f)); p1 = glob.glob(os.path.join(q1, '*%04d.png' % f))
            if p0 and p1:
                subprocess.run([shutil.which('ffmpeg') or 'ffmpeg', '-v', 'error', '-y', '-i', p0[0], '-i', p1[0], '-filter_complex', 'hstack=2',
                                os.path.join(d, 'opt_before_after_%s.png' % mode)], creationflags=NOWIN)
        for q in (q0, q1):
            if q: shutil.rmtree(q, ignore_errors=True)
    if tot[1]:
        rep.write('TOTAL: render time %.2fx faster, energy %.0f %% of before\n' % (tot[0] / tot[1], 100 * tot[3] / tot[2] if tot[2] else 100))
    json.dump(dict(groups=res, min_ssim=MIN), open(os.path.join(d, 'opt_%s.json' % mode), 'w'))
    rep.close(); RC.log('opt_%s.json: %d of %d groups optimized' % (mode, sum(1 for v in res.values() if v), len(res)))


if __name__ == '__main__': main()
