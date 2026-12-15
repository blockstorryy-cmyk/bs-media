# "The Babysitter Rules" mixer (0 credits). Own score: a detuned music-box lullaby (A minor, 3/4) over a low pad,
# a heartbeat pulse that rises into every stab, string swells, and silence before knocks/taps. Voices processed per role:
# HALEX (the thing at the door) = too-smooth, doubled and muffled through the door; DAD = clean (no closet filter).
import os, sys, json, numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
import mix307 as M
from viral import captions as VC, sound as VS
from hr_mix import lp, verb, knock, creak, breath, plink
SR, FPS, X, band = M.SR, M.FPS, M.X, M.band
ROOT = M.ROOT; R = np.random.default_rng(71)


def env(n, a=.005, r=None):
    e = np.ones(n, np.float32); ia = max(1, int(a * SR)); e[:ia] = np.linspace(0, 1, ia)
    if r: ir = min(n, int(r * SR)); e[-ir:] *= np.linspace(1, 0, ir)
    return e


def dec(d, k):
    x = X(d); return np.exp(-x * k).astype(np.float32), x


def metal(d=.25, base=None):
    e, x = dec(d, 14); f0 = base or R.uniform(3200, 5200)
    return sum(np.sin(2 * np.pi * f0 * m * x) * a for m, a in ((1, .5), (1.47, .35), (2.09, .25), (2.71, .15))) * e


def mbox(f, d=1.6):   # music-box tine: bright attack, slow decay, slight detune wobble
    e, x = dec(d, 2.6); w = 1 + .004 * np.sin(2 * np.pi * 5.5 * x)
    s = sum(np.sin(2 * np.pi * f * m * x * w) * a for m, a in ((1, 1), (2.0, .3), (3.01, .12), (5.4, .06))) * e
    return (s * env(len(s), .002)).astype(np.float32)


def car():
    d = 4.0; x = X(d); s = band(R.standard_normal(len(x)), 30, 420) * .8 + np.sin(2 * np.pi * (46 + 6 * x / d) * x) * .5
    return lp(s * np.sin(np.pi * x / d) ** 1.5, 900).astype(np.float32)


def keys():
    o = np.zeros(int(.9 * SR), np.float32)
    for t in np.sort(R.uniform(0, .6, 9)):
        m = metal(.22); i = int(t * SR); o[i:i + len(m)] += m[:len(o) - i] * R.uniform(.4, .9)
    return o


def lockturn():
    o = np.zeros(int(.5 * SR), np.float32)
    for t, f in ((0, 2200), (.18, 1500), (.26, 2600)):
        c = M.click(f, .035); i = int(t * SR); o[i:i + len(c)] += c[:len(o) - i]
    return o


def chain():
    o = np.zeros(int(1.0 * SR), np.float32)
    for k, t in enumerate(np.linspace(0, .55, 7)):
        m = metal(.18, 2600 + 300 * k); i = int(t * SR); o[i:i + len(m)] += m[:len(o) - i] * .6
    c = M.click(1800, .05); i = int(.62 * SR); o[i:i + len(c)] += c * 1.2
    return o


def tv(d=5.0):
    x = X(d); s = band(R.standard_normal(len(x)), 300, 2800) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 2.7 * x) * np.sin(2 * np.pi * .9 * x)))
    return (lp(s, 2400) * .35 * env(len(x), .3, .6)).astype(np.float32)


def typing(n=9):
    o = np.zeros(int(1.6 * SR), np.float32)
    for t in np.sort(R.uniform(0, 1.3, n)):
        c = M.click(R.uniform(3500, 5000), .015) * .5; i = int(t * SR); o[i:i + len(c)] += c
    return o


def tap():
    e, x = dec(.18, 38); s = (np.sin(2 * np.pi * 1850 * x) * .6 + np.sin(2 * np.pi * 2730 * x) * .3) * e
    s[:int(.004 * SR)] += R.standard_normal(int(.004 * SR)) * .5
    return verb(s.astype(np.float32), .2)


def curtain():
    d = 1.1; x = X(d); return (band(R.standard_normal(len(x)), 900, 6500) * np.sin(np.pi * x / d) ** 2 * .5).astype(np.float32)


def squelch():
    d = .22; x = X(d); return (band(R.standard_normal(len(x)), 350, 1300) * np.exp(-x * 18) * .9).astype(np.float32)


def stepswet(n=4, gap=.7):
    o = np.zeros(int((n * gap + .6) * SR), np.float32)
    for k in range(n):
        s = lp(M.steps(1), 700)[:int(.4 * SR)] * .9; q = squelch(); i = int((k * gap + R.uniform(-.04, .04)) * SR + .02 * SR)
        o[i:i + len(s)] += s[:len(o) - i]; o[i + 1200:i + 1200 + len(q)] += q[:max(0, len(o) - i - 1200)]
    return o


def breath2():
    b = lp(breath(1.8), 1400) * 1.2; d = len(b) / SR; x = X(d)
    return (b + band(R.standard_normal(len(x)), 500, 2200) * .08 * np.sin(np.pi * x / d)).astype(np.float32)


def beep():
    o = np.zeros(int(.5 * SR), np.float32)
    for t, f in ((0, 1250), (.2, 1250)):
        d = .12; x = X(d); s = np.sign(np.sin(2 * np.pi * f * x)) * .25 * env(len(x), .003, .02); i = int(t * SR); o[i:i + len(s)] += s
    return lp(o, 5000)


def crunch():
    d = .7; x = X(d); s = R.standard_normal(len(x)) * (R.random(len(x)) < .08) * 1.0
    s = band(s, 600, 7000) * np.exp(-x * 4) + band(R.standard_normal(len(x)), 80, 400) * np.exp(-x * 9) * .6
    return s.astype(np.float32)


def chimes(n=12, gap=.6):
    o = np.zeros(int((n * gap + 3) * SR), np.float32)
    for k in range(n):
        e, x = dec(2.6, 1.6); s = sum(np.sin(2 * np.pi * f * x) * a for f, a in ((392, .6), (784.6, .25), (1180, .12), (196, .3))) * e
        i = int(k * gap * SR); o[i:i + len(s)] += s.astype(np.float32)
    return verb(o * .55, .45)


def whoosh():
    d = .9; x = X(d); s = band(R.standard_normal(len(x)), 300, 3000) * np.sin(np.pi * x / d) ** 3
    return lp(s, 2500).astype(np.float32)


def lightson():
    c = M.click(2000, .03); h = M.hum(1.6); h = (h.mean(1) if h.ndim == 2 else h) * .4; o = np.zeros(len(h) + len(c), np.float32); o[:len(c)] += c * 1.3; o[len(c):] += h; return o


LULL = [(440, 1), (523.25, 1), (659.25, 1), (587.33, 1), (523.25, 1), (493.88, 1), (440, 1), (329.63, 1), (440, 1), (415.3, 3),
        (440, 1), (523.25, 1), (659.25, 1), (698.46, 1), (659.25, 1), (587.33, 1), (523.25, 1), (493.88, 1), (415.3, 1), (440, 3)]


def score(N, stabs, silence):
    d = N / SR; x = X(d); m = np.zeros(len(x), np.float32)
    pad = sum(np.sin(2 * np.pi * f * x + ph) * a for f, a, ph in ((55, .45, 0), (82.4, .25, 1), (110.2, .14, 2), (164.6, .06, .3)))
    m += (pad * (.75 + .25 * np.sin(2 * np.pi * .06 * x)) * np.minimum(1, x / 2.0) * .5).astype(np.float32)
    q = .62; t = 1.2; ph = 0                                             # lullaby phrases with rests; every other phrase drops an octave and detunes
    while t < d - 3:
        for f, b in LULL:
            if t >= d - 2: break
            ff = f * (.5 if ph % 2 else 1) * (1 + .006 * (ph % 3)); s = mbox(ff, 1.4 + .4 * b); i = int(t * SR); m[i:i + len(s)] += s[:len(m) - i] * .22
            t += q * b
        t += 5.5; ph += 1
    saw = sum(((x * f) % 1 * 2 - 1) * a for f, a in ((110, .3), (116.5, .25), (164.8, .2), (174.6, .15))); saw = band(saw, 80, 1400)
    for st in stabs:                                                     # strings + heartbeat rising into every stab
        u = np.clip((x - (st - 6)) / 6, 0, 1) * (x < st); m += (saw * u ** 2 * .32).astype(np.float32)
        for k, tb in enumerate(np.arange(st - 5.5, st - .2, .75 - 0.0)):
            if tb < 0: continue
            g = (k + 1) / 8; e, xx = dec(.25, 22); kk = np.sin(2 * np.pi * 52 * xx) * e * g * .9; i = int(tb * SR); m[i:i + len(kk)] += kk[:len(m) - i]
            i2 = int((tb + .2) * SR); m[i2:i2 + len(kk)] += kk[:len(m) - i2] * .6
    for (a, b) in silence:
        i0, i1 = int(a * SR), int(b * SR); fd = int(.12 * SR); m[i0:i1] *= 0; m[max(0, i0 - fd):i0] *= np.linspace(1, 0, min(fd, i0))
    return verb(m.astype(np.float32), .3)


def voice(D, L, N):
    v = np.zeros(N + SR, np.float32)
    for i, l in enumerate(L):
        a = np.load(os.path.join(D, 'line%02d.npy' % i)).astype(np.float32)
        if l['sp'] == 'HALEX': a = band(lp(a, 3000), 220, 3000) * 1.35; a = a + np.concatenate([np.zeros(int(.03 * SR)), a[:-int(.03 * SR)]]) * .4   # too smooth, doubled, through the door
        i = int(l['start'] * SR); v[i:i + len(a)] += a[:len(v) - i]
    return v[:N]


FX = dict(car=car, keys=keys, lockturn=lockturn, chain=chain, tv=tv, type=typing, tap=tap, curtain=curtain, stepswet=stepswet, breath2=breath2,
          beep=beep, crunch=crunch, chimes=chimes, whoosh=whoosh, lightson=lightson, click=lambda: M.click(2600, .03) * 1.2,
          creak=lambda: creak(2.2) * .9, steps=M.steps, stab=M.stab, lightsout=M.lightsout, lock=M.unlock, doorshut=M.doorshut, chime=M.chime, buzz=M.buzz)


def mixo(key):
    D = os.path.join(ROOT, key); T = json.load(open(os.path.join(D, 'audio_events.json'))); TL = json.load(open(os.path.join(D, 'timeline.json')))
    N = int(T['frames'] / FPS * SR); L = TL['lines']; ev = T['sfx']
    v = voice(D, L, N)
    kn = [t for t, n, g in ev if n in ('tap', 'keys', 'chimes')]
    sil = []
    for t in kn:
        if sil and t - sil[-1][1] < .6: sil[-1] = (sil[-1][0], t + .5)
        else: sil.append((t - .35, t + .5))
    m = score(N, [t for t, n, g in ev if n == 'stab'], sil)
    fx = np.zeros(N + SR * 8, np.float32)
    for t, n, g in ev:
        if n not in FX: print('MISSING SFX', n); continue
        s = FX[n](); s = s.mean(1) if getattr(s, 'ndim', 1) == 2 else s
        i = int(max(0, t) * SR); n_ = min(len(s), len(fx) - i); fx[i:i + n_] += s[:n_] * g
    for t in np.arange(2.0, N / SR - 1, 4.1): s = breath(1.1); i = int((t + R.uniform(-.4, .4)) * SR); fx[i:i + len(s)] += s[:len(fx) - i] * .4
    fx = fx[:N]; amb = band(R.standard_normal(N), 40, 300) * .03
    words = VC.align(L, v, SR)
    st = VS.master(v, m, fx, amb, music_db=-9.0, duck_db=4.0); fe = int(.6 * SR); st[-fe:] *= np.linspace(1, 0, fe)[:, None]
    VS.export(st, os.path.join(D, 'audio.flac'))
    VC.write_ass(words, [], 1440, 2560, os.path.join(D, 'captions_vertical.ass'), yellow=[], size=74)
    VC.write_ass(words, [], 1920, 1080, os.path.join(D, 'captions_horizontal.ass'), yellow=[], size=64)
    print('mix', key, len(words), 'words', len(ev), 'sfx')


if __name__ == '__main__':
    for k in sys.argv[1:]: mixo(k)
