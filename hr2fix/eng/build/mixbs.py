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


def intensity(d, ev, stabs):
    """scene tension 0..1 over time: calm baseline, rises into every stab, holds around threat sounds, relaxes after"""
    t = np.arange(0, d, .05); I = np.full(len(t), .18)
    for st in stabs: I = np.maximum(I, np.where(t < st, np.clip(1 - (st - t) / 7, 0, 1) ** 1.5, np.clip(1 - (t - st) / 3.5, 0, 1)))
    for tt, n, g in ev:
        if n in ('steps', 'stepswet', 'creak', 'knock', 'lightsout', 'chain', 'keys', 'lockturn', 'breath2', 'crunch', 'tap'): I = np.maximum(I, .62 * np.clip(1 - np.abs(t - tt) / 2.5, 0, 1))
        if n in ('lightson', 'car'): I = np.minimum(I, np.where(np.abs(t - tt - 1.5) < 2.5, .25, 1))
    k = np.ones(20) / 20; I = np.convolve(I, k, 'same')                   # 1 s smoothing so layers glide
    return lambda xs: np.interp(xs, t, I).astype(np.float32)


def sstep(a, b, v): v = np.clip((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v)


def score(N, stabs, silence, ev=()):
    d = N / SR; x = X(d); m = np.zeros(len(x), np.float32); Ix = intensity(d, ev, stabs)(x)
    pad = sum(np.sin(2 * np.pi * f * x + ph) * a for f, a, ph in ((55, .45, 0), (82.4, .25, 1), (110.2, .14, 2), (164.6, .06, .3)))
    m += (pad * (.75 + .25 * np.sin(2 * np.pi * .06 * x)) * np.minimum(1, x / 2.0) * .5).astype(np.float32)
    q = .62; t = 1.2; ph = 0                                             # lullaby phrases with rests; every other phrase drops an octave and detunes
    while t < d - 3:
        for f, b in LULL:
            if t >= d - 2: break
            ff = f * (.5 if ph % 2 else 1) * (1 + .006 * (ph % 3)); s = mbox(ff, 1.4 + .4 * b); i = int(t * SR); m[i:i + len(s)] += s[:len(m) - i] * .22 * float(np.clip(1.15 - 1.5 * Ix[min(i, len(Ix) - 1)], .12, 1))
            t += q * b
        t += 5.5; ph += 1
    saw = sum(((x * f) % 1 * 2 - 1) * a for f, a in ((110, .3), (116.5, .25), (164.8, .2), (174.6, .15))); saw = band(saw, 80, 1400)
    for st in stabs:                                                     # strings + heartbeat rising into every stab
        u = np.clip((x - (st - 6)) / 6, 0, 1) * (x < st); m += (saw * u ** 2 * .32).astype(np.float32)
        for k, tb in enumerate(np.arange(st - 5.5, st - .2, .75 - 0.0)):
            if tb < 0: continue
            g = (k + 1) / 8; e, xx = dec(.25, 22); kk = np.sin(2 * np.pi * 52 * xx) * e * g * .9; i = int(tb * SR); m[i:i + len(kk)] += kk[:len(m) - i]
            i2 = int((tb + .2) * SR); m[i2:i2 + len(kk)] += kk[:len(m) - i2] * .6
    # dynamic layers: a low pulsing ostinato once tension builds, deep hits + rising shimmer at the peaks
    bpm = 96; bt = 60 / bpm / 2; arp = (110, 130.81, 164.81, 130.81, 103.83, 130.81, 155.56, 130.81)
    for j, tb in enumerate(np.arange(.5, d - .5, bt)):
        g = float(sstep(.32, .7, Ix[int(tb * SR)]))
        if g < .02: continue
        e, xx = dec(.22, 14); f = arp[j % 8]; nt = (np.sin(2 * np.pi * f * xx) + .35 * np.sin(2 * np.pi * 2 * f * xx) + .15 * np.sign(np.sin(2 * np.pi * f * xx))) * e * g * .16
        i = int(tb * SR); m[i:i + len(nt)] += nt[:len(m) - i].astype(np.float32)
        if j % 2 == 0:
            gh = float(sstep(.68, .92, Ix[int(tb * SR)]))
            if gh > .02:
                e2, x2 = dec(.5, 9); hit = (np.sin(2 * np.pi * (48 + 30 * np.exp(-x2 * 25)) * x2) * e2 + band(R.standard_normal(len(x2)), 60, 400) * e2 * .3) * gh * (.55 if j % 8 else .85)
                m[i:i + len(hit)] += hit[:len(m) - i].astype(np.float32)
    shim = band(R.standard_normal(len(x)), 3000, 9000) * .05 * sstep(.75, 1, Ix); m += shim.astype(np.float32)
    m *= (.85 + .3 * Ix).astype(np.float32)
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
          creak=lambda: creak(2.2) * .9, steps=M.steps, stab=M.stab, lightsout=M.lightsout, lock=M.unlock, knock=lambda: knock(), doorshut=M.doorshut, chime=M.chime, buzz=M.buzz)


def mixo(key):
    D = os.path.join(ROOT, key); T = json.load(open(os.path.join(D, 'audio_events.json'))); TL = json.load(open(os.path.join(D, 'timeline.json')))
    N = int(T['frames'] / FPS * SR); L = TL['lines']; ev = T['sfx']
    v = voice(D, L, N)
    kn = [t for t, n, g in ev if n in ('tap', 'keys', 'chimes')]
    sil = []
    for t in kn:
        if sil and t - sil[-1][1] < .6: sil[-1] = (sil[-1][0], t + .5)
        else: sil.append((t - .35, t + .5))
    m = score(N, [t for t, n, g in ev if n == 'stab'], sil, ev)
    fx = np.zeros(N + SR * 8, np.float32)
    for t, n, g in ev:
        if n not in FX: print('MISSING SFX', n); continue
        s = FX[n](); s = s.mean(1) if getattr(s, 'ndim', 1) == 2 else s
        i = int(max(0, t) * SR); n_ = min(len(s), len(fx) - i); fx[i:i + n_] += s[:n_] * g
    for t in np.arange(2.0, N / SR - 1, 4.1): s = breath(1.1); i = int((t + R.uniform(-.4, .4)) * SR); fx[i:i + len(s)] += s[:len(fx) - i] * .4
    fx = fx[:N]; amb = band(R.standard_normal(N), 40, 300) * .03
    words = VC.align(L, v, SR)
    st = VS.master(v, m, fx, amb, music_db=-8.0, duck_db=7.0); fe = int(.6 * SR); st[-fe:] *= np.linspace(1, 0, fe)[:, None]
    VS.export(st, os.path.join(D, 'audio.flac'))
    VC.write_ass(words, [], 1440, 2560, os.path.join(D, 'captions_vertical.ass'), yellow=[], size=74)
    if key.startswith('bsi'):                                               # giant title card over the last line of the hook
        t0 = L[-1]['start']; t1 = T['frames'] / FPS; pn = key[-1]
        def ts(v): return '%d:%02d:%05.2f' % (v // 3600, v % 3600 // 60, v % 60)
        for fn, W, H, fs in (('captions_vertical.ass', 1440, 2560, 150), ('captions_horizontal.ass', 1920, 1080, 110)):
            pass
    VC.write_ass(words, [], 1920, 1080, os.path.join(D, 'captions_horizontal.ass'), yellow=[], size=64)
    if key.startswith('bsi'):
        for fn, fs in (('captions_vertical.ass', 150), ('captions_horizontal.ass', 110)):
            f = os.path.join(D, fn); a = open(f, encoding='utf-8').read()
            def _sec(v): h, m_, x_ = v.split(':'); return int(h) * 3600 + int(m_) * 60 + float(x_)
            a = '\n'.join(l_ for l_ in a.split('\n') if not (l_.startswith('Dialogue: 0,') and _sec(l_.split(',')[1]) >= t0 - .05)) + '\n'
            a = a.replace('[Events]', 'Style: BSTitle,Impact,%d,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,2,0,1,9,4,5,60,60,60,1\n\n[Events]' % fs, 1) if 'BSTitle' not in a else a
            a += 'Dialogue: 1,%s,%s,BSTitle,,0,0,0,,{\\fad(150,300)\\c&H2020E0&}THE BABYSITTER RULES\\N{\\c&HFFFFFF&\\fs%d}PART %s\n' % (ts(t0), ts(t1), int(fs * 1.25), pn)
            open(f, 'w', encoding='utf-8').write(a)
    print('mix', key, len(words), 'words', len(ev), 'sfx')


if __name__ == '__main__':
    for k in sys.argv[1:]: mixo(k)
