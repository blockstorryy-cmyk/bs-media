# ElevenLabs narration (multilingual v2) -> ROOT/<key>/voice.npy, timeline.json, lineNN.npy  (same format as ep_voices.py)
# the takes are generated once (one take per line) and cached as ELCACHE/<md5(voice_id|text)>.mp3; this script only assembles them
import json, numpy as np, os, sys, hashlib, subprocess, importlib
_m = importlib.import_module(os.environ.get('EPMOD', 'epbs')); EPS, VOEL = _m.EPS, _m.VOEL
ELCACHE = os.environ.get('ELCACHE', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'elvo'))
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SR, FPS = 48000, 24
COLD = float(os.environ.get('COLD', 1.2))


def load(vid, text):
    f = os.path.join(ELCACHE, hashlib.md5(('%s|%s' % (vid, text)).encode()).hexdigest() + '.mp3')
    if not os.path.exists(f): raise SystemExit('MISSING TAKE %s %r' % (vid, text))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


for key in sys.argv[1:]:
    D = os.path.join(ROOT, key); os.makedirs(D, exist_ok=True); t = COLD if not key.startswith('bsi') else .25; tl = []; out = []
    for i, (sp, tag, text, pause) in enumerate(EPS[key]):
        a = load(VOEL[sp], text)
        nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 480):nz[-1] + 2400]
        a = a / (np.percentile(np.abs(a), 99.5) + 1e-6) * .55                       # level-match takes
        np.save(os.path.join(D, 'line%02d.npy' % i), a.astype(np.float32))
        d = len(a) / SR; hop = SR // FPS; n = int(np.ceil(len(a) / hop)); xx = np.pad(a, (0, n * hop - len(a)))
        env = np.sqrt((xx.reshape(n, hop) ** 2).mean(1)); env = np.clip(env / (np.percentile(env, 95) + 1e-6), 0, 1.2)
        tl.append(dict(text=text, sp=sp, tag=tag, start=round(t, 3), dur=round(d, 3), real=True, env=[round(float(q), 2) for q in env]))
        out.append((t, a)); t += d + .14 + pause
    END = t + .4; NF = int(END * FPS); buf = np.zeros(int(NF / FPS * SR) + SR, np.float32)
    for t0, w in out: i0 = int(t0 * SR); buf[i0:i0 + len(w)] += w
    np.save(os.path.join(D, 'voice.npy'), buf[:int(NF / FPS * SR)])
    json.dump(dict(key=key, fps=FPS, frames=NF, cold=COLD, lines=tl), open(os.path.join(D, 'timeline.json'), 'w'))
    print(key, 'END %.1f s' % END, len(tl), 'lines')
