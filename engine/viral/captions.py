# VIRAL v5 captions: one-word pop captions locked to the real voice + kinetic "sticker" callouts.
# Reference (12M likes): one word at a time, white heavy rounded font, thick dark outline, lower-middle of the frame
# (~69 % of the height), each word pops in (small -> overshoot -> settle). On top of that ~1 big coloured callout every
# 3-5 s for the words that carry the story: "12:00", "TRIBUTE", "STORE-BOUGHT", "3 WEEKS!", "ACCEPTED", "CRUNCH",
# "TAKE ME INSTEAD!", "NEXT SUNDAY" - tilted, extruded 3D look, coloured by meaning (red = danger, green = ok ...).
#   from viral import captions as C
#   words = C.align(lines, voice, sr)                       # [(t0, t1, word)] snapped to the audio
#   cos = C.auto_callouts(words, {'tribute': 'danger', 'accepted': ('ACCEPTED', 'good')}) + manual list
#   C.write_ass(words, cos, 1440, 2560, 'captions_vertical.ass', yellow={'pip', 'keeper'})
import numpy as np

FONT = 'Inter ExtraBold'
STY = {  # fill, outline, extrude/shadow (ASS colours are &HAABBGGRR)
    'danger': ('#ff3b30', '#ffffff', '#7a0f0a'),
    'good':   ('#34d84a', '#ffffff', '#0d5a1a'),
    'info':   ('#ffffff', '#1d3d8f', '#0b1a44'),
    'gold':   ('#ffd23a', '#ffffff', '#8a5a00'),
    'sfx':    ('#fff4dc', '#5a3510', '#2a1505'),
    'shock':  ('#ffffff', '#e0183a', '#5a0010'),
}


def _c(hexs, a=0):
    h = hexs.lstrip('#'); r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16); return '&H%02X%02X%02X%02X' % (a, b, g, r)


def ts(x): x = max(0.0, x); cs = int(round(x * 100)); return '%d:%02d:%02d.%02d' % (cs // 360000, cs // 6000 % 60, cs // 100 % 60, cs % 100)


def _wweight(x): return len(x) + 2 + (5 if x[-1] in '.!?:' else 3 if x[-1] in ',;' else 0)


def align(lines, voice=None, sr=48000, search=.09):
    """word timings [(t0, t1, word)]. Proportional split inside each line, then every boundary is snapped to the nearest
    energy dip of the voice within +-search s (the gap between words), so the pop lands on the syllable."""
    env = None
    if voice is not None and len(voice):
        v = np.abs(np.asarray(voice, np.float32)); hop = int(sr * .01); n = len(v) // hop
        env = v[:n * hop].reshape(n, hop).mean(1); env = np.convolve(env, np.ones(3) / 3, 'same')
    out = []
    for l in lines:
        w = l['text'].split()
        if not w: continue
        wt = [_wweight(x) for x in w]; tot = float(sum(wt)); b = [l['start']]
        for k in wt: b.append(b[-1] + l['dur'] * k / tot)
        if env is not None:
            for i in range(1, len(b) - 1):
                c = int(b[i] * 100); r = int(search * 100); lo, hi = max(0, c - r), min(len(env), c + r + 1)
                if hi - lo > 2:
                    j = lo + int(np.argmin(env[lo:hi])); t = j / 100.0
                    if b[i - 1] + .06 < t < b[i + 1] - .06: b[i] = t
        for i, x in enumerate(w): out.append((b[i], b[i + 1], x))
    return out


def key(word): return word.lower().strip(".,!?:;\"'()").replace("'s", '').replace('’s', '')


def auto_callouts(words, rules, min_gap=1.6, dur=1.15):
    """rules: {'keyword': style} or {'keyword': (TEXT, style)}; 'keyword#2' = only its 2nd occurrence.
    One callout per hit, spaced >= min_gap s."""
    out = []; last = -9; seen = {}
    for t0, t1, w in words:
        k = key(w); seen[k] = seen.get(k, 0) + 1
        r = rules.get('%s#%d' % (k, seen[k]), rules.get(k))
        if r is None or t0 - last < min_gap: continue
        txt, st = (r if isinstance(r, tuple) else (w.upper().strip('.,:;'), r))
        out.append((t0, t0 + dur, txt, st)); last = t0
    return out


def _sticker(t0, t1, text, style, W, H, k):
    fill, ol, ex = STY.get(style, STY['info']); v = H > W
    base = int(H * .058) if v else int(H * .10)
    size = max(int(base * .55), int(base * min(1.0, 11.0 / max(1, len(text)))))   # long phrases shrink to stay inside the frame
    x = W // 2 + (((k * 37) % 5) - 2) * int(W * .035); y = int(H * (.24 if v else .2)) + ((k * 53) % 3 - 1) * int(H * .02)
    rot = (-7, 5, -4, 8, -9, 3)[k % 6]; bord = max(6, size // 9); dur = int((t1 - t0) * 1000)
    pop = r'\fscx20\fscy20\t(0,90,\fscx118\fscy118)\t(90,170,\fscx96\fscy96)\t(170,230,\fscx100\fscy100)'
    out_ = r'\t(%d,%d,\fscx112\fscy112\alpha&HFF&)' % (dur - 120, dur)
    wob = r'\t(230,%d,\frz%d)' % (dur - 120, rot + (2 if k % 2 else -2))
    if style == 'sfx': pop = r'\fscx240\fscy40\t(0,80,\fscx90\fscy125)\t(80,160,\fscx100\fscy100)'
    if style == 'shock': pop += r'\t(230,260,\frz%d)\t(260,290,\frz%d)\t(290,320,\frz%d)' % (rot + 4, rot - 4, rot)
    L = []
    depth = max(3, size // 22)
    for d in range(depth, 0, -1):   # extrusion: stacked copies down-right in the dark colour = 3D block letters
        L.append('Dialogue: %d,%s,%s,Sticker,,0,0,0,,{\\an5\\pos(%d,%d)\\frz%d\\fs%d\\bord%d\\shad0\\1c%s\\3c%s%s%s%s}%s' % (
            10 + depth - d, ts(t0), ts(t1), x + d * 2, y + d * 3, rot, size, bord, _c(ex), _c(ex), pop, wob, out_, text))
    L.append('Dialogue: %d,%s,%s,Sticker,,0,0,0,,{\\an5\\pos(%d,%d)\\frz%d\\fs%d\\bord%d\\shad0\\1c%s\\3c%s%s%s%s}%s' % (
        20 + depth, ts(t0), ts(t1), x, y, rot, size, bord, _c(fill), _c(ol), pop, wob, out_, text))
    return L


def write_ass(words, callouts, W, H, fn, yellow=(), size=None):
    v = H > W; size = size or (int(H * .052) if v else int(H * .085)); mv = int(H * (.31 if v else .10)); ol = max(5, size // 9)
    pop = r'{\fscx55\fscy55\t(0,60,\fscx112\fscy112)\t(60,120,\fscx100\fscy100)}'
    with open(fn, 'w', encoding='utf-8') as fh:
        fh.write('[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n' % (W, H))
        fh.write('Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n')
        for nm, col in (('Cap', '#ffffff'), ('CapY', '#ffe14a')):
            fh.write('Style: %s,%s,%d,%s,%s,&H00101010,&H78000000,-1,0,0,0,100,100,0,0,1,%d,%d,2,80,80,%d,1\n' % (nm, FONT, size, _c(col), _c(col), ol, max(3, size // 26), mv))
        fh.write('Style: Sticker,%s,%d,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,8,0,5,40,40,40,1\n' % (FONT, size))
        fh.write('\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
        ys = {key(y) for y in yellow}
        for i, (t0, t1, w) in enumerate(words):
            if i + 1 < len(words) and words[i + 1][0] - t0 < .9: t1 = words[i + 1][0]   # no flicker gaps inside a sentence
            t1 = max(t1, t0 + .12)
            txt = w.strip('.,:;!?\"').lower()   # reference style: lowercase, no punctuation
            fh.write('Dialogue: 0,%s,%s,%s,,0,0,0,,%s%s\n' % (ts(t0), ts(t1), 'CapY' if key(w) in ys else 'Cap', pop, txt))
        for k, (t0, t1, text, st) in enumerate(sorted(callouts)):
            for line in _sticker(t0, t1, text, st, W, H, k): fh.write(line + '\n')
    return fn
