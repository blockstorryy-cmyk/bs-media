# "3:07" mixer (0 credits): own dark score (drone + dissonant piano + string swells into every stab), music drops out before knocks,
# knocks (far/close), creaks, footsteps, clock-stop, breaths, room tone; the fake-mom and Dad voices are processed (filtered, roomy).
import os, sys, json, numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
from viral import captions as VC, sound as VS
from hr_mix import lp, verb, knock, creak, breath, plink
SR = 48000; FPS = 24; X = VS.X; band = VS._band; nrm = VS._norm; R = np.random.default_rng(37)
ROOT = os.path.abspath(os.path.join(H_, '..', '..'))


def steps(n=4, gap=.55):
    y = np.zeros(int((n * gap + .4) * SR), np.float32)
    for k in range(n):
        x = X(.12); s = band(R.standard_normal(len(x)), 80, 900) * np.exp(-x * 40) + np.sin(2 * np.pi * 70 * x) * np.exp(-x * 30) * .6
        i = int(k * gap * SR); y[i:i + len(s)] += nrm(s, .5 * (1 - .15 * k))
    return y


def clockstop():
    x = X(1.2); t = np.zeros(len(x))
    for k, tt in enumerate((0, .5)): i = int(tt * SR); c = band(R.standard_normal(int(.03 * SR)), 1500, 6000) * np.exp(-X(.03) * 200); t[i:i + len(c)] += c
    hum = np.sin(2 * np.pi * 50 * x) * np.exp(-x * 3) * .3
    return nrm(t + hum, .6)


def stab():
    d = 2.5; s = sum(np.sin(2 * np.pi * f * X(d)) for f in (55, 58.3, 82.4, 87.3)) * np.exp(-X(d) * 1.2) + band(R.standard_normal(int(d * SR)), 60, 3000) * np.exp(-X(d) * 6) * .6
    return nrm(s, .9)


def score(N, stabs, silence):
    d = N / SR; x = X(d)
    drone = sum(np.sin(2 * np.pi * f * x + ph) * a for f, a, ph in ((55, .5, 0), (55.4, .4, 1), (58.27, .22, 2), (110.1, .12, .5)))
    drone *= .7 + .3 * np.sin(2 * np.pi * .07 * x)
    air = band(R.standard_normal(len(x)), 300, 1600) * (.5 + .5 * np.sin(2 * np.pi * .05 * x + 1)) * .12
    m = (drone * .55 + air) * np.minimum(1, x / 1.5)
    for k, t in enumerate(np.arange(.6, d - 1, 2.35)):
        p = plink([880, 932.3, 659.3, 880, 1046.5, 622.3][k % 6]); i = int(t * SR); m[i:i + len(p)] += p[:len(m) - i] * .3
    saw = sum(((x * f) % 1 * 2 - 1) * a for f, a in ((110, .3), (116.5, .25), (164.8, .2), (174.6, .15))); saw = band(saw, 80, 1400)
    for st in stabs:                                                   # 6 s string swell into every stab
        u = np.clip((x - (st - 6)) / 6, 0, 1) * (x < st); m += saw * u ** 2 * .35
    for (a, b) in silence:
        i0, i1 = int(a * SR), int(b * SR); fd = int(.12 * SR); m[i0:i1] *= 0; m[max(0, i0 - fd):i0] *= np.linspace(1, 0, min(fd, i0))
    return verb(m.astype(np.float32), .3)


def voice(D, L, N):
    v = np.zeros(N + SR, np.float32)
    for i, l in enumerate(L):
        a = np.load(os.path.join(D, 'line%02d.npy' % i)).astype(np.float32)
        if l['sp'] == 'MOMX': a = lp(a, 3200) * 1.1; a = a + np.concatenate([np.zeros(int(.03 * SR)), a[:-int(.03 * SR)]]) * .35          # too-smooth, doubled
        if l['sp'] == 'DAD': a = band(a, 250, 3800) * 1.4; a = a + np.concatenate([np.zeros(int(.06 * SR)), a[:-int(.06 * SR)]]) * .4   # muffled, from inside the closet
        if l['sp'] == 'MOM' and l['tag'] == 'tense': a = lp(a, 2600)                                                                   # from down the hall
        i = int(l['start'] * SR); v[i:i + len(a)] += a[:len(v) - i]
    return v[:N]


def mixo(key):
    D = os.path.join(ROOT, key); T = json.load(open(os.path.join(D, 'audio_events.json'))); TL = json.load(open(os.path.join(D, 'timeline.json')))
    N = int(T['frames'] / FPS * SR); L = TL['lines']; ev = T['sfx']
    v = voice(D, L, N)
    kn = [t for t, n, g in ev if n in ('knock', 'knockfar')]
    sil = []
    for t in kn:
        if sil and t - sil[-1][1] < .6: sil[-1] = (sil[-1][0], t + .5)
        else: sil.append((t - .35, t + .5))
    stabs = [t for t, n, g in ev if n == 'stab']
    m = score(N, stabs, sil)
    fx = np.zeros(N + SR * 4, np.float32)
    def add(s, t, g):
        i = int(max(0, t) * SR); fx[i:i + len(s)] += s[:len(fx) - i] * g
    for t, n, g in ev:
        if n == 'knock': add(knock(True), t, g)
        elif n == 'knockfar': add(lp(knock(False), 1400), t, g * .9)
        elif n == 'creak': add(creak(2.2), t, g * .9)
        elif n == 'steps': add(steps(), t, g)
        elif n == 'clockstop': add(clockstop(), t, g)
        elif n == 'stab': add(stab(), t, g)
    for t in np.arange(2.0, N / SR - 1, 3.7): add(breath(1.1), t + R.uniform(-.4, .4), .5)
    fx = fx[:N]; amb = band(R.standard_normal(N), 40, 300) * .03
    words = VC.align(L, v, SR)
    st = VS.master(v, m, fx, amb, music_db=-9.0, duck_db=4.0); fe = int(.6 * SR); st[-fe:] *= np.linspace(1, 0, fe)[:, None]
    VS.export(st, os.path.join(D, 'audio.flac'))
    VC.write_ass(words, [], 1440, 2560, os.path.join(D, 'captions_vertical.ass'), yellow=[], size=74)
    print('mix', key, len(words), 'words', len(ev), 'sfx')


if __name__ == '__main__':
    for k in sys.argv[1:]: mixo(k)
