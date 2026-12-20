# FAST QUALITY GATE: after fast_post.py, every shot is checked against a real full-quality render of one of its
# in-between frames (the hardest kind: AI-made). Shots below MIN_SSIM (default 0.93) are re-rendered the
# normal way (every frame, full size, current look). Cost: one full frame per shot (~3 %).
#   python qc_fast.py <ep.blend> <mode> <frames_dir>        (cull_<mode>.json must exist next to the blend)
import os, sys, json, glob, re, subprocess, time, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run_cull as RC
MIN = float(os.environ.get('MIN_SSIM', .93))
# rain/snow/sparks are random every frame, so no in-between can match the "real" one pixel for pixel. Second chance:
# compare with thin streaks blurred away (gblur sigma 2): objects, faces, textures and motion must still match closely.
MIN_STRUCT = float(os.environ.get('MIN_SSIM_STRUCT', .95))
FLOOR = float(os.environ.get('MIN_SSIM_FLOOR', .88))


def ssim(a, b, blur=0):
    lav = ('[0]gblur=sigma=%g[x];[1]gblur=sigma=%g[y];[x][y]ssim' % (blur, blur)) if blur else 'ssim'
    r = subprocess.run([RC.FF if hasattr(RC, 'FF') else 'ffmpeg', '-v', 'info', '-i', a, '-i', b, '-lavfi', lav, '-f', 'null', '-'], capture_output=True, text=True, creationflags=RC.NOWIN)
    m = re.search(r'All:([\d.]+)', r.stderr); return float(m.group(1)) if m else 0.0


def passes(a, b):
    """(ok, report text)"""
    s = ssim(a, b)
    if s >= MIN: return True, '%.3f' % s
    st = ssim(a, b, 2) if s >= FLOOR else 0.0
    return st >= MIN_STRUCT, '%.3f (bez drobnych czastek %.3f)' % (s, st)


def main():
    blend, mode, fd = os.path.abspath(sys.argv[1]), sys.argv[2], os.path.abspath(sys.argv[3]); d = os.path.dirname(blend)
    C = json.load(open(os.path.join(d, 'cull_%s.json' % mode))); logf = os.path.join(d, 'render_%s.log' % mode)
    stp = {}                                              # (a, b) -> step it was rendered with (1 = nothing to check)
    for j in glob.glob(os.path.join(fd, 'shots_*.json')):
        J = json.load(open(j)); steps = J.get('steps') or [max(1, int(J.get('step', 1)))] * len(J['shots'])
        for s_, st in zip(J['shots'], steps): stp[tuple(s_)] = min(st, stp.get(tuple(s_), 99))
    shots = sorted(stp)

    def probe(x, y):
        """the hardest AI frame of the shot: middle of the key gap nearest the shot centre"""
        st = stp[(x, y)]
        if st <= 1 or y - x < 2: return None
        k0 = x + ((y - x) // 2 // st) * st; k1 = min(k0 + st, y)
        return k0 + (k1 - k0) // 2 if k1 - k0 >= 2 else None
    rep = open(os.path.join(d, 'qc_fast_%s.txt' % mode), 'a'); bad_all = []
    drop = ('STEP', 'RES_SCALE') + (('TURBO_PRESET',) if os.environ.get('FAST_PRESET') else ())   # reference = same look, every frame
    base = {k: v for k, v in os.environ.items() if k not in drop}
    for gi, g in enumerate(C['groups']):
        a, b = g['frames']; gs = [(x, y) for x, y in shots if a <= x <= b]
        test = {(x, y): probe(x, y) for x, y in gs if probe(x, y) is not None}
        if not test: continue
        qd = os.path.join(d, '_qc_%s_%d' % (mode, gi)); shutil.rmtree(qd, ignore_errors=True)
        rc, pk = RC.blender(['-b', blend, '--disable-autoexec', '-P', os.path.join(HERE, 'render_fast.py'), '--', mode],
                            dict(base, CULL_JSON=os.path.join(d, 'cull_%s.json' % mode), CULL_GROUP=str(gi), OUT_DIR=qd, QC_FRAMES=','.join(map(str, test.values()))), logf)
        bad = []
        for (x, y), f in test.items():
            ref = glob.glob(os.path.join(qd, '*%04d.png' % f)); got = glob.glob(os.path.join(fd, '*_%04d.png' % f))
            good, txt = passes(got[0], ref[0]) if ref and got else (False, 'missing')
            rep.write('shot %d-%d frame %d SSIM %s %s\n' % (x, y, f, txt, 'OK' if good else 'RE-RENDER')); rep.flush()
            if not good: bad.append((x, y))
        shutil.rmtree(qd, ignore_errors=True)
        for x, y in bad:                                  # redo these shots the normal way
            for f in range(x, y + 1):
                for p in glob.glob(os.path.join(fd, '*_%04d.png' % f)): os.remove(p)
            RC.blender(['-b', blend, '--disable-autoexec', '-P', os.path.join(HERE, 'render_fast.py'), '--', mode],
                       dict(base, CULL_JSON=os.path.join(d, 'cull_%s.json' % mode), CULL_GROUP=str(gi), OUT_DIR=fd, FRAMES='%d-%d' % (x, y)), logf)
        bad_all += bad
        RC.log('QC group %d: %d shots checked, %d re-rendered at full quality %s' % (gi, len(test), len(bad), bad))
    rep.write('TOTAL re-rendered shots: %d of %d\n' % (len(bad_all), len(shots))); rep.close()


if __name__ == '__main__': main()
