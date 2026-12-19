# Film finishing for BLOCK STORY (pure ffmpeg, 0 render cost, no bpy).
#   python turbo/grade.py luts <dir>          -> writes film_<mood>.cube (33^3) for every mood
#   chain(mood, w, h, upscale_from=None)      -> ffmpeg -vf string: Lanczos upscale + CAS sharpen + LUT + deband
#                                                + vignette + fine animated film grain (grain last, after scaling)
# The Blender grade (AgX + bloom + lift/gain) stays; the LUT only adds the "real film" finish: soft highlight roll-off,
# richer midtone contrast, teal shadows / warm highlights, protected skin tones. Strength is deliberately gentle.
import os, sys, math

MOODS = {
    #          contrast, sat, shadow tint (r,g,b), highlight tint, warmth, black lift
    'film':    (1.06, 1.04, (-.012, .004, .018), (.016, .006, -.012), 0.0, .010),
    'day':     (1.05, 1.08, (-.006, .002, .010), (.014, .008, -.008), .010, .008),
    'night':   (1.08, 1.02, (-.018, .004, .030), (.006, .004, -.004), -.010, .012),
    'horror':  (1.10, .90, (-.010, .012, .016), (.004, .006, -.006), -.006, .006),
    'epic':    (1.09, 1.10, (-.020, .006, .026), (.026, .010, -.020), .012, .010),
    'warm':    (1.05, 1.06, (-.004, .000, .006), (.022, .010, -.016), .020, .010),
}


def _curve(x, c):
    # filmic S around 0.45 with a soft shoulder (no hard clip)
    p = .45; y = p + (x - p) * c
    if y > .8: y = .8 + (1 - math.exp(-(y - .8) * 4)) * .2 / (1 - math.exp(-.8))
    return min(max(y, 0.0), 1.0)


def lut(mood, n=33):
    c, sat, sh, hi, warm, lift = MOODS[mood]; out = []
    for b in range(n):
        for g in range(n):
            for r in range(n):
                rgb = [r / (n - 1), g / (n - 1), b / (n - 1)]
                L = .2126 * rgb[0] + .7152 * rgb[1] + .0722 * rgb[2]
                mx, mn = max(rgb), min(rgb)
                skin = 1.0 if (rgb[0] > rgb[1] > rgb[2] and mx - mn > .06 and (rgb[0] - rgb[1]) < .5 * (mx - mn) + .12) else 0.0
                s = sat if not skin else 1 + (sat - 1) * .3
                rgb = [L + (v - L) * s for v in rgb]
                ws, wh = (1 - L) ** 2, L ** 2
                rgb = [v + sh[i] * ws * (1 - .6 * skin) + hi[i] * wh for i, v in enumerate(rgb)]
                rgb[0] += warm * .5; rgb[2] -= warm * .5
                rgb = [lift + (1 - lift) * _curve(v, c) for v in rgb]
                out.append('%.6f %.6f %.6f' % tuple(min(max(v, 0), 1) for v in rgb))
    return 'TITLE "BLOCKSTORY %s"\nLUT_3D_SIZE %d\n' % (mood, n) + '\n'.join(out) + '\n'


def write_luts(d):
    os.makedirs(d, exist_ok=True)
    for m in MOODS: open(os.path.join(d, 'film_%s.cube' % m), 'w').write(lut(m))
    return d


def _esc(p):   # ffmpeg filter-graph path escaping (Windows drive letters!)
    return p.replace('\\', '/').replace(':', '\\:').replace("'", "\\'")


def chain(w, h, mood='film', lut_dir=None, crop=None, upscale=True, grain=4, sharpen=.45, vignette=True, ass=None, fontsdir=None):
    """crop = (cw, ch, x, y) in source pixels (after any render-percentage); output w x h."""
    f = []
    if crop: f.append('crop=%d:%d:%d:%d' % crop)
    if upscale: f.append('scale=%d:%d:flags=lanczos+accurate_rnd+full_chroma_int' % (w, h))
    if sharpen: f.append('cas=%.2f' % sharpen)
    if lut_dir and mood:
        p = os.path.join(lut_dir, 'film_%s.cube' % mood)
        if os.path.exists(p): f.append("lut3d=file='%s':interp=tetrahedral" % _esc(p))
    f.append('deband=1thr=0.012:2thr=0.012:3thr=0.012:range=12:blur=1')
    if vignette: f.append('vignette=angle=PI/5.5:mode=forward')
    if grain: f.append('noise=c0s=%d:c0f=t+u:c1s=0:c2s=0' % grain)
    if ass: f.append("subtitles='%s'" % _esc(ass) + (":fontsdir='%s'" % _esc(fontsdir) if fontsdir else ''))   # captions stay clean
    f.append('format=yuv420p')
    return ','.join(f)


if __name__ == '__main__':
    if sys.argv[1:2] == ['luts']: print(write_luts(sys.argv[2]))
