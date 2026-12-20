# WHERE DOES THE TIME GO: renders the same frames of one group with one feature switched off at a time and reports
# seconds per frame + how different the picture is (SSIM vs normal). Big time + SSIM >= 0.99 = free speed;
# big time + visible difference = the feature that matters, optimize that one carefully.
#   python where_time.py <ep.blend> <mode> [group]          (cull_<mode>.json must exist)  -> profile_<mode>.txt
import os, sys, json, glob, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run_cull as RC
import qc_fast as QC
VARIANTS = [('normal', {}), ('no_volumetrics', {'NO_VOLUME': '1', 'VOL_SAMPLES': '1'}), ('no_raytracing', {'NO_RT': '1'}),
            ('no_shadows', {'NO_SHADOW': '1'}), ('no_motion_blur', {'MBLUR': '0'}), ('no_fast_gi', {'NO_GI': '1'}),
            ('taa_6', {'TAA': '6'}), ('taa_1', {'TAA': '1'}), ('subdiv_max_1', {'SIMPLIFY_SUBDIV': '1', 'SIMPLIFY_CHILD': '1'})]
if os.environ.get('PROFILE_SET') == 'shadows':          # round 2: the shadow / sample cost, looking for lossless cuts
    VARIANTS = [('normal', {}), ('no_jitter', {'NO_JITTER': '1'}), ('shadow_res_.5', {'SHADOW_RES': '0.5'}),
                ('shadow_res_.75', {'SHADOW_RES': '0.75'}), ('light_thr_.02', {'LIGHT_THRESHOLD': '0.02'}),
                ('taa_8', {'TAA': '8'}), ('taa_10', {'TAA': '10'}), ('no_persist', {'NO_PERSIST': '1'}),
                ('subdiv1+no_jitter', {'SIMPLIFY_SUBDIV': '1', 'SIMPLIFY_CHILD': '1', 'NO_JITTER': '1'})]


def main():
    blend, mode = os.path.abspath(sys.argv[1]), sys.argv[2]; gi = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    d = os.path.dirname(blend); C = json.load(open(os.path.join(d, 'cull_%s.json' % mode))); a, b = C['groups'][gi]['frames']
    test = sorted({a + int((b - a + 1) * k / 4) for k in (1, 2, 3)}); logf = os.path.join(d, 'profile_%s.log' % mode)
    base = {k: v for k, v in os.environ.items() if k not in ('STEP', 'RES_SCALE', 'FRAMES', 'OPT', 'OPT_JSON')}
    res = {}; rep = open(os.path.join(d, 'profile_%s%s.txt' % (mode, '_' + os.environ['PROFILE_SET'] if os.environ.get('PROFILE_SET') else '')), 'w', encoding='utf-8')
    rep.write('group %d frames %d-%d, test frames %s\n' % (gi, a, b, test))
    for name, env in VARIANTS:
        qd = os.path.join(d, '_prof_%s' % name); shutil.rmtree(qd, ignore_errors=True)
        open(logf, 'a').close(); since = os.path.getsize(logf)
        rc, pk = RC.blender(['-b', blend, '--disable-autoexec', '-P', os.path.join(HERE, 'render_fast.py'), '--', mode],
                            dict(base, OPT='0', CULL_JSON=os.path.join(d, 'cull_%s.json' % mode), CULL_GROUP=str(gi), OUT_DIR=qd,
                                 QC_FRAMES=','.join(map(str, test)), **env), logf)
        t = [float(x) for x in re.findall(r'QC_FRAME_TIME \d+ ([\d.]+)', open(logf, encoding='utf-8', errors='replace').read()[since:])]
        spf = sum(t[1:]) / (len(t) - 1) if len(t) > 1 else (t[0] if t else 0.0)
        ss = []
        if name != 'normal':
            for f in test:
                p0 = glob.glob(os.path.join(d, '_prof_normal', '*%04d.png' % f)); p1 = glob.glob(os.path.join(qd, '*%04d.png' % f))
                ss.append(QC.ssim(p0[0], p1[0]) if p0 and p1 else 0.0)
        res[name] = spf; n = res.get('normal', spf) or 1
        line = '%-16s %6.2f s/frame  (%+5.0f %% vs normal)  SSIM %s  rc=%s peak %.1f GB' % (
            name, spf, 100 * (spf - n) / n, ('%.4f' % min(ss)) if ss else '-', rc, pk / 2 ** 30)
        rep.write(line + '\n'); rep.flush(); RC.log(line)
    for name, _ in VARIANTS: shutil.rmtree(os.path.join(d, '_prof_%s' % name), ignore_errors=True)
    rep.close()


if __name__ == '__main__': main()
