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


# ---- season-2 sound effects (all synthesized, 0 credits)
def drip():
    y = np.zeros(int(1.2 * SR), np.float32)
    for k, tt in enumerate((0, .38, .81)):
        x = X(.09); f = 1400 + 600 * np.exp(-x * 60); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 45); i = int(tt * SR); y[i:i + len(s)] += s * (.5 - .1 * k)
    return verb(y, .4)
def cold():
    x = X(3.0); return nrm(band(R.standard_normal(len(x)), 150, 900) * np.sin(np.pi * x / 3.0) ** 2, .35)
def lightsout():
    x = X(1.6); th = np.sin(2 * np.pi * 45 * x) * np.exp(-x * 5) + band(R.standard_normal(len(x)), 60, 400) * np.exp(-x * 9) * .8
    buzz = np.sign(np.sin(2 * np.pi * 120 * x)) * np.exp(-x * 25) * .15
    return nrm(th + buzz, .8)
def rain(d=14.0, close=False):
    x = X(d); r = band(R.standard_normal(len(x)), 800 if close else 400, 9000 if close else 4000) * (.8 + .2 * np.sin(2 * np.pi * .13 * x))
    for t in R.uniform(0, d, int(d * 25)): i = int(t * SR); c = band(R.standard_normal(int(.01 * SR)), 2000, 8000) * np.exp(-X(.01) * 400); r[i:i + len(c)] += c[:len(r) - i] * 2
    env = np.minimum(1, x / 1.0) * np.minimum(1, (d - x) / 2.0); return nrm(r * env, .45 if close else .25)
def click(f=3000, d=.04):
    x = X(d); return band(R.standard_normal(len(x)), f * .5, f * 2) * np.exp(-x * 160)
def unlock():
    y = np.zeros(int(.6 * SR), np.float32); a = click(2500); b = click(1800, .06); y[:len(a)] += a; i = int(.28 * SR); y[i:i + len(b)] += b * 1.3; return nrm(y, .6)
def doorshut():
    x = X(1.4); return nrm(np.sin(2 * np.pi * 60 * x) * np.exp(-x * 8) + band(R.standard_normal(len(x)), 80, 1500) * np.exp(-x * 14), .9)
def birds(d=8.0):
    y = np.zeros(int(d * SR), np.float32)
    for t in R.uniform(0, d - .5, 14):
        x = X(R.uniform(.08, .2)); f0 = R.uniform(2500, 4200); s = np.sin(2 * np.pi * np.cumsum(f0 + 900 * np.sin(2 * np.pi * 18 * x)) / SR) * np.sin(np.pi * x / x[-1])
        i = int(t * SR); y[i:i + len(s)] += s * .25
    return lp(y, 6000)
def rattle():
    y = np.zeros(int(.7 * SR), np.float32)
    for k in range(7): c = click(R.uniform(1500, 3500), .05); i = int((k * .07 + R.uniform(0, .03)) * SR); y[i:i + len(c)] += c * (1 - k * .1)
    return nrm(y, .55)
def chime():
    x = X(1.4); return nrm(sum(np.sin(2 * np.pi * f * x) * np.exp(-x * 3) * a for f, a in ((880, 1), (1318.5, .6), (1760, .3))) * np.minimum(1, x * 200), .4)
def static(d=1.6):
    x = X(d); s = band(R.standard_normal(len(x)), 300, 6000) * (.6 + .4 * (R.random(len(x)) > .97)); return nrm(s * np.sin(np.pi * x / d) ** .5, .35)
def tick(n=8):
    y = np.zeros(int((n + .5) * SR * .5), np.float32)
    for k in range(n): c = click(4000, .02); i = int(k * .5 * SR); y[i:i + len(c)] += c
    return nrm(y, .4)
def hum(d=6.0):
    mel = [(392, .5), (440, .5), (494, 1.0), (440, .5), (392, .5), (330, 1.0), (392, .5), (440, .5), (392, 1.5)]
    y = []; 
    for f, l in mel:
        x = X(l); vib = 1 + .006 * np.sin(2 * np.pi * 5.2 * x); ph = 2 * np.pi * np.cumsum(f * vib) / SR
        s = sum(np.sin(ph * h) * a for h, a in ((1, 1), (2, .45), (3, .25), (4, .1))) * np.minimum(1, x / .05) * np.minimum(1, (l - x) / .06); y.append(s)
    y = lp(np.concatenate(y).astype(np.float32), 900); return verb(nrm(y, .4), .3)
def tape():
    x = X(.55); return nrm(band(R.standard_normal(len(x)), 1200, 7000) * (np.abs(np.sin(2 * np.pi * 34 * x)) ** 3) * np.sin(np.pi * x / .55), .45)
def buzz(d=2.4):
    x = X(d); on = ((x % .8) < .45).astype(float); return nrm((np.sin(2 * np.pi * 150 * x) + .5 * np.sign(np.sin(2 * np.pi * 75 * x))) * on, .35)
def laugh(D, who):
    p = os.path.join(D, 'sfx_laugh_%s.npy' % who)
    if not os.path.exists(p): return np.zeros(10, np.float32)
    a = np.load(p).astype(np.float32); a = band(a, 250, 3800) * 1.3; return verb(a + np.concatenate([np.zeros(int(.06 * SR)), a[:-int(.06 * SR)]]) * .4, .35)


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
        s = s.mean(1) if getattr(s, 'ndim', 1) == 2 else s
        i = int(max(0, t) * SR); n_ = min(len(s), len(fx) - i)
        if n_ > 0: fx[i:i + n_] += s[:n_] * g
    for t, n, g in ev:
        if n == 'knock': add(knock(True), t, g)
        elif n == 'knockfar': add(lp(knock(False), 1400), t, g * .9)
        elif n == 'creak': add(creak(2.2), t, g * .9)
        elif n == 'steps': add(steps(), t, g)
        elif n == 'clockstop': add(clockstop(), t, g)
        elif n == 'stab': add(stab(), t, g)
        elif n == 'drip': add(drip(), t, g)
        elif n == 'cold': add(cold(), t, g)
        elif n == 'lightsout': add(lightsout(), t, g)
        elif n == 'rain': add(rain(14.0), t, g)
        elif n == 'rainin': add(rain(min(16.0, N / SR - t), True), t, g)
        elif n == 'unlock': add(unlock(), t, g)
        elif n == 'lock': add(unlock(), t, g)
        elif n == 'doorshut': add(doorshut(), t, g)
        elif n == 'birds': add(birds(), t, g)
        elif n == 'rattle': add(rattle(), t, g)
        elif n == 'chime': add(chime(), t, g)
        elif n == 'static': add(static(), t, g)
        elif n == 'tick': add(tick(), t, g)
        elif n == 'hum': add(hum(), t, g * .8)
        elif n == 'tape': add(tape(), t, g)
        elif n == 'buzz': add(buzz(), t, g)
        elif n.startswith('laugh_'): add(laugh(D, n[6:]), t, g)
    for t in np.arange(2.0, N / SR - 1, 3.7): add(breath(1.1), t + R.uniform(-.4, .4), .5)
    fx = fx[:N]; amb = band(R.standard_normal(N), 40, 300) * .03
    words = VC.align(L, v, SR)
    st = VS.master(v, m, fx, amb, music_db=-9.0, duck_db=4.0); fe = int(.6 * SR); st[-fe:] *= np.linspace(1, 0, fe)[:, None]
    VS.export(st, os.path.join(D, 'audio.flac'))
    VC.write_ass(words, [], 1440, 2560, os.path.join(D, 'captions_vertical.ass'), yellow=[], size=74)
    VC.write_ass(words, [], 1920, 1080, os.path.join(D, 'captions_horizontal.ass'), yellow=[], size=64)
    print('mix', key, len(words), 'words', len(ev), 'sfx')


if __name__ == '__main__':
    for k in sys.argv[1:]: mixo(k)
