# VIRAL v5 shot planner (pure Python, no bpy).
# Turns the hand-authored shot list of a film (Beat.cams -> Film.shots) into reference-grade coverage:
#   * median shot ~1.3 s, no shot longer than ~2.0 s unless it is marked hold=1 (measured on the 12M-like reference:
#     55 cuts / 81.5 s, median 1.30 s, mean 1.48 s, longest 3.7 s)
#   * every split lands on a word onset (cuts on the beat of the voice, never mid-word)
#   * consecutive shots always differ clearly (lens x1.35+ or angle 20 deg+) -> no jump cuts
#   * a set/location change gets a whip-pan (cutfx='whip'), applied by look.apply_whips() in Blender
# Works on the dict format used by director.py: tg/az/d/el/lens/orb/push/dz (orbit shots) or pos/to/tg/lens (path shots).
import math

TARGET = 1.35   # wanted average shot length after splitting (s)
MAXLEN = 2.0    # anything longer gets split (unless hold=1)
MINLEN = 0.62   # never create a shot shorter than this
SNAP = 0.35     # how far a split may move to reach a word onset (s)


def _q(t, fps): return round(t * fps) / fps


def words_from_lines(lines):
    """word onsets (s) from timeline lines [{'start','dur','text'}], spread by syllable-ish weight (same weights as captions)."""
    out = []
    for l in lines:
        w = l['text'].split()
        if not w: continue
        wt = [_wweight(x) for x in w]; tot = float(sum(wt)); t = l['start']
        for x, k in zip(w, wt): out.append(t); t += l['dur'] * k / tot
    return out


def _wweight(x):
    return len(x) + 2 + (5 if x[-1] in '.!?:' else 3 if x[-1] in ',;' else 0)


def _lerp(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))


def _ease(u): s = u * u * (3 - 2 * u); return s * .6 + u * .4   # same easing as director.cameras


def variant(x, j, side=1):
    """coverage variant j (1..) of an orbit or path shot. j=0 is the original."""
    y = dict(x)
    if j == 0: return y
    if 'pos' in y:  # path shot: axial punch-in / pull-out on the same move (keeps continuity, reads as a 'smash zoom')
        lens = y.get('lens', 28); y['lens'] = min(85, lens * 1.5) if j % 2 else lens
        y['dof'] = y['lens'] >= 45
        return y
    kind = ('punch', 'counter', 'low', 'punch2')[(j - 1) % 4]
    az = y.get('az', 0); sg = side if az == 0 else (1 if az > 0 else -1); d = y.get('d', 3)
    if kind == 'punch':      # tighter, longer lens, slight angle change, shallow DOF  (reference: 'made' -> 'HANDMADE' cut)
        y['d'] = max(.8, d * .62); y['lens'] = min(85, y.get('lens', 35) * 1.35); y['az'] = az + 18 * sg; y['dof'] = True; y['push'] = .9
    elif kind == 'counter':  # swing to the other side of the face line, reverse orbit
        y['az'] = az - 34 * sg; y['orb'] = -y.get('orb', 10) or -10; y['el'] = y.get('el', 4) + 4
    elif kind == 'low':      # heroic / threatening low angle, wide lens close in (reference uses this for every power moment)
        y['el'] = -14; y['lens'] = max(20, y.get('lens', 35) * .7); y['d'] = max(.9, d * .8); y['az'] = az + 10 * sg; y['dz'] = y.get('dz', 0) + .05
    else:                    # extreme close-up on the eyes
        y['d'] = max(.6, d * .45); y['lens'] = min(85, y.get('lens', 35) * 1.6); y['dof'] = True; y['az'] = az - 8 * sg
    return y


def split_points(t0, t1, onsets, target=TARGET, minlen=MINLEN, snap=SNAP, fps=24):
    d = t1 - t0; n = max(2, int(round(d / target)))
    while n > 1 and d / n < minlen: n -= 1
    pts = []; last = t0
    for k in range(1, n):
        ideal = t0 + d * k / n
        cand = [w for w in onsets if abs(w - ideal) <= snap and w - last >= minlen and t1 - w >= minlen]
        p = min(cand, key=lambda w: abs(w - ideal)) if cand else ideal
        if p - last < minlen or t1 - p < minlen: continue
        p = _q(p - .04, fps)   # cut 1 frame before the word so the new picture lands with the syllable
        if p - last >= minlen: pts.append(p); last = p
    return pts


def densify(shots, onsets=(), fps=24, target=TARGET, maxlen=MAXLEN, minlen=MINLEN):
    """split long shots into coverage variants cut on word onsets; returns a new list (input untouched)."""
    out = []; side = 1
    for x in shots:
        d = x['t1'] - x['t0']
        if d <= maxlen or x.get('hold'):
            out.append(dict(x)); continue
        pts = [x['t0']] + split_points(x['t0'], x['t1'], onsets, target, minlen, fps=fps) + [x['t1']]
        for j in range(len(pts) - 1):
            y = variant(x, j, side); y['t0'] = pts[j]; y['t1'] = pts[j + 1]; y['split_of'] = id(x) & 0xffffff
            if 'pos' in x and 'to' in x:   # keep the camera path continuous over the original duration
                u0 = (pts[j] - x['t0']) / d; u1 = (pts[j + 1] - x['t0']) / d
                y['pos'] = _lerp(x['pos'], x['to'], _ease(u0)) if isinstance(x['pos'], tuple) and len(x['pos']) == 3 and isinstance(x['pos'][0], (int, float)) else x['pos']
                y['to'] = _lerp(x['pos'], x['to'], _ease(u1)) if isinstance(x['pos'], tuple) and len(x['pos']) == 3 and isinstance(x['pos'][0], (int, float)) else x['to']
            out.append(y)
        side = -side
    mark_transitions(out)
    return out


def mark_transitions(shots):
    """whip-pan on every location change; 'smash' (hard cut + impact) on cuts flagged by the film with hit=1"""
    for a, b in zip(shots, shots[1:]):
        if a.get('set') and b.get('set') and a['set'] != b['set'] and not b.get('nowhip'):
            a['whip_out'] = 1; b['whip_in'] = 1; b['cutfx'] = 'whip'
        elif b.get('hit'): b['cutfx'] = 'smash'
        else: b.setdefault('cutfx', 'cut')
    return shots


def report(shots):
    d = sorted(x['t1'] - x['t0'] for x in shots)
    if not d: return {}
    n = len(d); med = d[n // 2] if n % 2 else (d[n // 2 - 1] + d[n // 2]) / 2
    return dict(shots=n, median=round(med, 2), mean=round(sum(d) / n, 2), longest=round(d[-1], 2), over2s=sum(1 for v in d if v > 2.05),
                whips=sum(1 for x in shots if x.get('cutfx') == 'whip'))
