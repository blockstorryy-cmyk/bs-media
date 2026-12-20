# OPT CHECK: proves the invisible optimizer (optimize.py) changes nothing you can see, group by group.
#   python opt_check.py <ep.blend> <mode>          (cull_<mode>.json must exist: run_cull.py ... --analyze-only)
# For each render group: renders the same test frames (the 3 longest shots, mid-shot) with OPT=0 and OPT=1 under the
# normal render settings, compares them (SSIM >= OPT_MIN, default 0.99, on every frame) and times them.
# Writes opt_<mode>.json {"groups": {"0": true, ...}} (render_fast.py uses it via OPT_JSON) and opt_<mode>.txt,
# plus opt_before_after_<mode>.png (left = original, right = optimized) for the first group, for a visual check.
import os, sys, json, glob, re, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run_cull as RC
import qc_fast as QC
MIN = float(os.environ.get('OPT_MIN', .99))


def frame_times(logf, since):
    txt = open(logf, encoding='utf-8', errors='replace').read()[since:]
    return [float(t) for f, t in re.findall(r'QC_FRAME_TIME (\d+) ([\d.]+)', txt)]


def main():
    blend, mode = os.path.abspath(sys.argv[1]), sys.argv[2]; d = os.path.dirname(blend)
    C = json.load(open(os.path.join(d, 'cull_%s.json' % mode))); logf = os.path.join(d, 'opt_check_%s.log' % mode)
    res = {}; rep = open(os.path.join(d, 'opt_%s.txt' % mode), 'w', encoding='utf-8'); pic = None
    base = {k: v for k, v in os.environ.items() if k not in ('STEP', 'RES_SCALE', 'QC_FRAMES', 'FRAMES', 'OPT', 'OPT_JSON')}
    for gi, g in enumerate(C['groups']):
        a, b = g['frames']; L = b - a + 1
        test = sorted({a + int(L * k / 4) for k in (1, 2, 3)})
        out = {}; tm = {}
        for opt in ('0', '1'):
            qd = os.path.join(d, '_optchk_%s_%d_%s' % (mode, gi, opt)); shutil.rmtree(qd, ignore_errors=True)
            open(logf, 'a').close(); since = os.path.getsize(logf)
            RC.blender(['-b', blend, '--disable-autoexec', '-P', os.path.join(HERE, 'render_fast.py'), '--', mode],
                       dict(base, CULL_JSON=os.path.join(d, 'cull_%s.json' % mode), CULL_GROUP=str(gi), OUT_DIR=qd, OPT=opt,
                            QC_FRAMES=','.join(map(str, test))), logf)
            out[opt] = qd; t = frame_times(logf, since); tm[opt] = sum(t[1:]) / max(1, len(t) - 1) if len(t) > 1 else (t[0] if t else 0)
        ss = []
        for f in test:
            p0 = glob.glob(os.path.join(out['0'], '*%04d.png' % f)); p1 = glob.glob(os.path.join(out['1'], '*%04d.png' % f))
            ss.append(QC.ssim(p0[0], p1[0]) if p0 and p1 else 0.0)
            if pic is None and p0 and p1: pic = (p0[0], p1[0])
        ok = bool(ss) and min(ss) >= MIN; res[str(gi)] = ok
        rep.write('group %d frames %d-%d: SSIM min %.4f, %.2f -> %.2f s/frame (%.2fx) -> %s\n' % (
            gi, a, b, min(ss) if ss else 0, tm['0'], tm['1'], tm['0'] / tm['1'] if tm['1'] else 0, 'ON' if ok else 'OFF (difference visible)'))
        rep.flush(); RC.log('OPT group %d: SSIM %s, %.2f -> %.2f s/frame -> %s' % (gi, ['%.4f' % s for s in ss], tm['0'], tm['1'], 'ON' if ok else 'OFF'))
        if pic and not os.path.exists(os.path.join(d, 'opt_before_after_%s.png' % mode)):
            subprocess.run([shutil.which('ffmpeg') or 'ffmpeg', '-v', 'error', '-y', '-i', pic[0], '-i', pic[1], '-filter_complex', 'hstack=2',
                            os.path.join(d, 'opt_before_after_%s.png' % mode)], creationflags=RC.NOWIN)
        for q in out.values(): shutil.rmtree(q, ignore_errors=True)
    json.dump(dict(groups=res, min_ssim=MIN), open(os.path.join(d, 'opt_%s.json' % mode), 'w'))
    rep.close(); RC.log('opt_%s.json: %d of %d groups optimized' % (mode, sum(res.values()), len(res)))


if __name__ == '__main__': main()
