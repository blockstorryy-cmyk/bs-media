# End-to-end smoke test without Blender: shot densify -> captions + stickers -> SFX + master -> burn -> QC.
#   python3 engine/tests/test_pipeline.py <any_own_clip.mp4> <fontsdir> <out.mp4>
import os, sys, json, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from viral import shots as SH, captions as C, sound as S, qc

clip, fonts, out = sys.argv[1:4]; D = 10.0; SR = S.SR; N = int(D * SR)
lines = [dict(start=.1, dur=3.2, text='Every Sunday at noon, something comes down from the clouds.'),
         dict(start=3.4, dur=2.9, text='Store-bought gifts do not count. Three weeks of work!'),
         dict(start=6.4, dur=3.4, text='It stopped in front of me. Accepted. Next Sunday it comes back.')]
# fake voice: a noise burst per word with gaps, so align() has real dips to find
v = np.zeros(N, np.float32); rng = np.random.default_rng(1)
for t0, t1, w in C.align(lines):
    i, j = int((t0 + .02) * SR), int((t1 - .03) * SR); v[i:j] = rng.standard_normal(j - i) * .3 * np.hanning(j - i)
words = C.align(lines, v, SR)
assert all(b[0] >= a[0] for a, b in zip(words, words[1:])), 'word order'
shots = [dict(t0=0, t1=4.0, set='square', tg=None, az=10, d=3, lens=35), dict(t0=4.0, t1=10.0, set='kitchen', pos=(0, 0, 1), to=(1, 0, 1), tg=(0, 5, 1), lens=28)]
dense = SH.densify(shots, [w[0] for w in words]); rep = SH.report(dense); print('shots', rep)
assert rep['longest'] <= 2.05 and rep['whips'] == 1, rep
cos = C.auto_callouts(words, {'noon': ('12:00', 'info'), 'store-bought': 'danger', 'weeks': ('3 WEEKS!', 'gold'), 'accepted': 'good', 'sunday#2': ('NEXT SUNDAY', 'info')})
print('callouts', cos); assert len(cos) >= 4
ass = C.write_ass(words, cos, 720, 1280, '/tmp/vt_caps.ass', yellow={'sunday', 'clouds'})
ev = S.cut_events(dense) + S.callout_events(cos) + S.twist_events(6.4)
fx = S.render_events(ev, N); t = np.arange(N) / SR
music = np.stack([np.sin(2 * np.pi * 220 * t) * .2 + np.sin(2 * np.pi * 330 * t) * .1] * 2, 1)
st = S.master(v, music, fx); S.export(st, '/tmp/vt_mix.m4a')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-t', str(D), '-i', clip, '-i', '/tmp/vt_mix.m4a', '-map', '0:v', '-map', '1:a', '-vf', 'scale=720:1280,subtitles=%s:fontsdir=%s' % ('/tmp/vt_caps.ass', fonts),
                '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-c:a', 'copy', '-shortest', out], check=True)
r = qc.analyse(out); print(json.dumps({k: r[k] for k in ('duration', 'lufs', 'lra', 'true_peak', 'black_inner', 'freeze_max')}))
assert -15.5 < r['lufs'] < -12.5, r['lufs']
print('PIPELINE OK', out)
