# VIRAL v5 sound: transition/callout SFX (own synthesis, zero credits) + a broadcast-style master.
# Reference measurements (12M-like video): -14.2 LUFS integrated, loudness range only 3.8 LU (dense, never drops),
# voice centred and continuous (no silence > 0.3 s in 81 s), music/ambience about 10 dB under the voice,
# a broadband transient on almost every cut, sustained musical swell into the final cliffhanger.
#   from viral import sound as S
#   fx += S.render_events(S.cut_events(shots) + S.callout_events(callouts) + S.twist_events(t_twist), N)
#   st = S.master(voice, music_stereo, fx, amb);  S.export(st, 'audio.flac')
import numpy as np, subprocess, os, tempfile, wave, json

SR = 48000
_rng = np.random.default_rng(7)


def X(d): return np.arange(int(d * SR)) / SR


def _band(x, lo, hi):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); f[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(f, len(x))


def _norm(x, p=.5): m = np.abs(x).max(); return x * (p / m) if m > 0 else x


def _sweep_noise(d, f0, f1, q=.35):
    """noise through a moving band-pass (STFT-free: 24 short crossfaded blocks)"""
    n = int(d * SR); out = np.zeros(n); blk = max(256, n // 24); win = np.hanning(blk * 2)
    for i in range(0, n, blk):
        u = i / max(1, n); fc = f0 * (f1 / f0) ** u; seg = _band(_rng.standard_normal(blk * 2), fc * (1 - q), fc * (1 + q)) * win
        j = max(0, i - blk // 2); k = min(n, j + blk * 2); out[j:k] += seg[:k - j]
    return out


def sfx(name):
    if name == 'whip':      # fast whip-pan: rising then falling air, 0.32 s, peak in the middle (on the cut)
        d = .32; x = X(d); e = np.exp(-((x - d * .55) / (d * .18)) ** 2); return _norm(_sweep_noise(d, 500, 4200) * e, .55)
    if name == 'swish':     # light swish on ordinary cuts
        d = .18; x = X(d); e = np.sin(np.pi * x / d) ** 2; return _norm(_sweep_noise(d, 1800, 5200, .5) * e, .25)
    if name == 'impact':    # cinematic hit: sub thump + noise crack + short tail
        d = 1.2; x = X(d); sub = np.sin(2 * np.pi * (48 + 60 * np.exp(-x * 18)) * x) * np.exp(-x * 4.5)
        crack = _band(_rng.standard_normal(len(x)), 900, 7000) * np.exp(-x * 30); tail = _band(_rng.standard_normal(len(x)), 120, 900) * np.exp(-x * 5) * .3
        return _norm(sub + crack * .6 + tail, .8)
    if name == 'pop':       # sticker pop-in
        d = .14; x = X(d); return _norm(np.sin(2 * np.pi * (900 - 2500 * x) * x) * np.exp(-x * 35) + _band(_rng.standard_normal(len(x)), 2000, 8000) * np.exp(-x * 80) * .3, .35)
    if name == 'ding':      # positive (green) callout
        d = .9; x = X(d); return _norm(sum(np.sin(2 * np.pi * f * x) * np.exp(-x * k) for f, k in ((1568, 4), (2352, 6), (3136, 9))), .35)
    if name == 'riser':     # tension riser, 1.6 s, ends exactly at the twist
        d = 1.6; x = X(d); u = x / d; e = u ** 2.2
        tone = sum(np.sin(2 * np.pi * (f * (1 + 1.5 * u ** 2)) * x) for f in (220, 330.5, 441)) * .25
        return _norm((_sweep_noise(d, 300, 6000, .4) * .7 + tone) * e, .5)
    if name == 'subdrop':   # boom under the reveal
        d = 1.4; x = X(d); return _norm(np.sin(2 * np.pi * (70 * np.exp(-x * 1.6) + 28) * x) * np.exp(-x * 2.2), .8)
    if name == 'heartbeat':
        d = .8; x = X(d); b = lambda t0: np.sin(2 * np.pi * 52 * (x - t0)) * np.exp(-np.maximum(0, x - t0) * 22) * (x >= t0)
        return _norm(b(0) + .7 * b(.22), .6)
    raise KeyError(name)


_CACHE = {}


def get(name):
    if name not in _CACHE: _CACHE[name] = sfx(name).astype(np.float32)
    return _CACHE[name]


def cut_events(shots):
    """a transient on every cut: whip on location change, impact on smash cuts, soft swish elsewhere"""
    ev = []
    for x in shots[1:]:
        fx = x.get('cutfx', 'cut'); t = x['t0']
        if fx == 'whip': ev.append((t - .18, 'whip', .55))
        elif fx == 'smash': ev.append((t - .01, 'impact', .65))
        else: ev.append((t - .06, 'swish', .16))
    return ev


def callout_events(callouts):
    ev = []
    for t0, t1, text, st in callouts:
        ev.append((t0, 'pop', .5))
        if st in ('danger', 'shock'): ev.append((t0, 'impact', .45))
        elif st == 'good': ev.append((t0, 'ding', .4))
    return ev


def twist_events(t):
    """riser into the twist / reveal line + sub drop on it"""
    return [] if t is None else [(t - 1.6, 'riser', .5), (t, 'subdrop', .6)]


def render_events(ev, N):
    out = np.zeros(N + SR * 3, np.float32)
    for t, n, g in sorted(ev):
        s = get(n); i = int(max(0, t) * SR); out[i:i + len(s)] += s[:len(out) - i] * g
    return out[:N]


def _env(x, ms):
    k = max(1, int(SR * ms / 1000)); return np.convolve(np.abs(x), np.ones(k) / k, 'same')


def vo_chain(v):
    """voice: high-pass 85 Hz, presence +3 dB around 3 kHz, 4:1 compression above -18 dBFS, soft limit. Keeps the
    narrator 'in your face' like the reference (constant level, no dips)."""
    v = np.asarray(v, np.float64); v = v - _band(v, 0, 85)
    v = v + _band(v, 2200, 4500) * .41
    e = _env(v, 12) + 1e-6; th = 10 ** (-18 / 20) * np.abs(v).max(); g = np.where(e > th, (th + (e - th) / 4) / e, 1.0)
    v = v * g; v = v / (np.percentile(np.abs(v), 99.9) + 1e-9) * .7
    return np.tanh(v * 1.2) / np.tanh(1.2)


def master(voice, music=None, fx=None, amb=None, music_db=-11.0, duck_db=6.0):
    """voice mono N; music stereo (N,2) or mono; fx/amb mono. Music sits music_db under the voice RMS and ducks a further
    duck_db while words are spoken (sidechain). Returns float stereo (N,2) peak ~ -1 dBFS (loudnorm happens in export)."""
    v = vo_chain(voice); N = len(v); vr = np.sqrt(np.mean(v[np.abs(v) > .02] ** 2)) if np.any(np.abs(v) > .02) else .1
    act = np.clip(_env(v, 60) / (np.percentile(_env(v, 60), 90) + 1e-9), 0, 1)
    L = v.copy(); R = v.copy()
    if music is not None:
        m = np.asarray(music, np.float64)
        if m.ndim == 1: m = np.stack([m, m], 1)
        m = np.pad(m, ((0, max(0, N - len(m))), (0, 0)))[:N]; mr = np.sqrt(np.mean(m ** 2)) + 1e-9
        m = m * (vr / mr) * 10 ** (music_db / 20); duck = 10 ** (-duck_db * act / 20); L += m[:, 0] * duck; R += m[:, 1] * duck
    if fx is not None:
        f = np.pad(np.asarray(fx, np.float64), (0, max(0, N - len(fx))))[:N]; f = np.tanh(f * .9) * (1 - .25 * act); d = int(.008 * SR)
        L += f; R += np.concatenate([np.zeros(d), f[:-d]])   # tiny Haas offset = wide transitions, centred voice
    if amb is not None:
        a = np.pad(np.asarray(amb, np.float64), (0, max(0, N - len(amb))))[:N] * (1 - .4 * act); L += a; R += a * .95
    st = np.stack([L, R], 1); pk = np.abs(st).max()
    return st / pk * .89 if pk > .89 else st


def export(st, path, lufs=-14.0, lra=7.0):
    """loudness-normalise to the platform target (-14 LUFS, TP -1 dBTP) and encode."""
    fd, tmp = tempfile.mkstemp(suffix='.wav'); os.close(fd)
    w = wave.open(tmp, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    codec = ['-c:a', 'flac'] if path.endswith('.flac') else ['-c:a', 'aac', '-b:a', '256k'] if path.endswith(('.m4a', '.aac', '.mp4')) else []
    # two-pass loudnorm: measure, then apply linearly (single pass under-shoots on short/dense mixes)
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', 'loudnorm=I=%g:TP=-1:LRA=%g:print_format=json' % (lufs, lra), '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(e[e.rindex('{'):e.rindex('}') + 1])
    af = 'loudnorm=I=%g:TP=-1:LRA=%g:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true' % (lufs, lra, j['input_i'], j['input_tp'], j['input_lra'], j['input_thresh'], j['target_offset'])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', af, '-ar', str(SR)] + codec + [path], check=True)
    os.remove(tmp); return path
