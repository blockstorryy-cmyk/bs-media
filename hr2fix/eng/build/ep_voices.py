# Kokoro voices for "3:07" parts -> ROOT/<key>/voice.npy, timeline.json, lineNN.npy  (usage: python ep_voices.py h307a [h307b ...])
import json, numpy as np, os, sys
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly
import importlib, os as _os
_m = importlib.import_module(_os.environ.get('EPMOD', 'ep307')); EPS, VO = _m.EPS, _m.VO
K = Kokoro('/tmp/kok/kokoro-v1.0.int8.onnx', '/tmp/kok/voices-v1.0.bin')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SR, FPS = 48000, 24
COLD = 1.2                                   # silent cold-open (scariest image) before the first line
for key in sys.argv[1:]:
    D = os.path.join(ROOT, key); os.makedirs(D, exist_ok=True); t = COLD; tl = []; out = []
    for i, (sp, tag, text, pause) in enumerate(EPS[key]):
        v, s = VO[sp]; import hashlib; cf = '/tmp/vocache/%s.npy' % hashlib.md5(('%s|%s|%s' % (v, s, text)).encode()).hexdigest()
        if os.path.exists(cf): a = np.load(cf)
        else:
            a, sr = K.create(text, voice=v, speed=s, lang='en-us'); a = resample_poly(a, SR, sr).astype(np.float32)
            os.makedirs('/tmp/vocache', exist_ok=True); np.save(cf, a)
        nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 480):nz[-1] + 2400]
        np.save(os.path.join(D, 'line%02d.npy' % i), a)
        d = len(a) / SR; hop = SR // FPS; n = int(np.ceil(len(a) / hop)); xx = np.pad(a, (0, n * hop - len(a)))
        env = np.sqrt((xx.reshape(n, hop) ** 2).mean(1)); env = np.clip(env / (np.percentile(env, 95) + 1e-6), 0, 1.2)
        tl.append(dict(text=text, sp=sp, tag=tag, start=round(t, 3), dur=round(d, 3), real=True, env=[round(float(q), 2) for q in env]))
        out.append((t, a)); t += d + .18 + pause
    END = t + .4; NF = int(END * FPS); buf = np.zeros(int(NF / FPS * SR) + SR, np.float32)
    for t0, w in out: i0 = int(t0 * SR); buf[i0:i0 + len(w)] += w
    np.save(os.path.join(D, 'voice.npy'), buf[:int(NF / FPS * SR)])
    json.dump(dict(key=key, fps=FPS, frames=NF, cold=COLD, lines=tl), open(os.path.join(D, 'timeline.json'), 'w'))
    print(key, 'END %.1f s' % END, len(tl), 'lines')
