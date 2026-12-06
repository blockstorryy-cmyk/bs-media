#!/usr/bin/env python3
# VIRAL v5 QC gate for finished (or preview) videos. Nothing ships unless this says PASS.
#   python3 qc.py final.mp4 [--sheet sheet.png] [--json out.json] [--short | --long]
# Measures with ffmpeg only: cuts (scene change), shot lengths, black frames, frozen frames, silences, loudness, LRA,
# voice-vs-bed balance (mid/side). Thresholds come from the 12M-like reference (see STYLE_GUIDE.md, part 9).
import sys, re, json, subprocess, statistics as stt

GATES = dict(
    median_shot=(None, 1.8),     # s  (reference 1.30)
    longest_shot=(None, 4.0),    # s  (reference 3.7)
    lufs=(-15.5, -12.5),         # integrated (reference -14.2)
    lra=(None, 8.0),             # LU (reference 3.8)
    true_peak=(None, -0.5),      # dBTP
    silence_max=(None, 0.8),     # s of silence below -40 dB anywhere except the last second
    freeze_max=(None, 0.6),      # s of identical frames (a stuck animation / missing render chunk)
    black_inner=(None, 0.0),     # s of black frames that are not the very first/last 0.15 s
    dark_shots=(None, 1),        # shots whose average luma < 0.15 (reference: 1 of 55, a deliberate blackout)
    median_luma=(0.30, None),    # reference 0.45 - bright, readable, even at night
)


def run(cmd): return subprocess.run(cmd, capture_output=True, text=True).stderr


def probe(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=width,height,r_frame_rate', '-of', 'json', p], capture_output=True, text=True).stdout
    j = json.loads(o); v = [s for s in j['streams'] if 'width' in s][0]; a, b = v['r_frame_rate'].split('/')
    return float(j['format']['duration']), v['width'], v['height'], float(a) / float(b)


def cuts(p, th=.3):
    e = run(['ffmpeg', '-i', p, '-vf', "select='gt(scene,%s)',metadata=print" % th, '-an', '-f', 'null', '-'])
    return [float(x) for x in re.findall(r'pts_time:([0-9.]+)', e)]


def analyse(p):
    dur, w, h, fps = probe(p); c = cuts(p); edges = [0.0] + c + [dur]; sh = [b - a for a, b in zip(edges, edges[1:]) if b - a > .05]
    e = run(['ffmpeg', '-i', p, '-vf', 'blackdetect=d=0.04:pix_th=0.06,freezedetect=n=0.002:d=0.5', '-af', 'ebur128=peak=true,silencedetect=n=-40dB:d=0.4', '-f', 'null', '-'])
    blacks = [(float(a), float(b)) for a, b in re.findall(r'black_start:([0-9.]+) black_end:([0-9.]+)', e)]
    inner = sum(b - a for a, b in blacks if a > .15 and b < dur - .15)
    fr = [float(x) for x in re.findall(r'freeze_duration: ([0-9.]+)', e)]
    sil = [(float(a), float(b)) for a, b in zip(re.findall(r'silence_start: ([0-9.]+)', e), re.findall(r'silence_end: ([0-9.]+)', e))]
    sil_in = [b - a for a, b in sil if a < dur - 1.0]
    I = re.findall(r'I:\s+(-?[0-9.]+) LUFS', e); LRA = re.findall(r'LRA:\s+([0-9.]+) LU', e); TP = re.findall(r'Peak:\s+(-?[0-9.inf]+) dBFS', e)
    side = run(['ffmpeg', '-i', p, '-af', 'pan=mono|c0=0.5*c0-0.5*c1,volumedetect', '-f', 'null', '-']); mid = run(['ffmpeg', '-i', p, '-af', 'pan=mono|c0=0.5*c0+0.5*c1,volumedetect', '-f', 'null', '-'])
    mv = lambda s: float((re.findall(r'mean_volume: (-?[0-9.]+) dB', s) or ['nan'])[-1])
    r = dict(file=p, duration=round(dur, 2), size='%dx%d' % (w, h), fps=round(fps, 2), cuts=len(c),
             median_shot=round(stt.median(sh), 2) if sh else dur, mean_shot=round(stt.mean(sh), 2) if sh else dur, longest_shot=round(max(sh), 2) if sh else dur,
             shots_over_3s=sum(1 for s in sh if s > 3), black_inner=round(inner, 2), freeze_max=round(max(fr), 2) if fr else 0.0,
             silence_max=round(max(sil_in), 2) if sil_in else 0.0, lufs=float(I[-1]) if I else None, lra=float(LRA[-1]) if LRA else None,
             true_peak=max(float(x) for x in TP) if TP else None, mid_minus_side_db=round(mv(mid) - mv(side), 1))
    r['cut_times'] = [round(x, 2) for x in c]
    ed = [0.0] + c + [dur]; mids = [(a + b) / 2 for a, b in zip(ed, ed[1:])]; lum = []
    for m in mids:
        o = run(['ffmpeg', '-ss', '%.2f' % m, '-i', p, '-frames:v', '1', '-vf', 'scale=64:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG', '-f', 'null', '-'])
        y = re.findall(r'YAVG=([0-9.]+)', o); lum.append(round(float(y[0]) / 255, 3) if y else None)
    r['shot_luma'] = lum; r['dark_shots'] = sum(1 for v in lum if v is not None and v < .15); ok = sorted(v for v in lum if v is not None); r['median_luma'] = ok[len(ok) // 2] if ok else None
    return r


def gate(r, long=False):
    g = dict(GATES)
    if long: g['median_shot'] = (None, 2.2); g['longest_shot'] = (None, 5.0)
    fails = []
    for k, (lo, hi) in g.items():
        v = r.get(k)
        if v is None: continue
        if (lo is not None and v < lo) or (hi is not None and v > hi): fails.append('%s=%s (allowed %s..%s)' % (k, v, lo, hi))
    return fails


def sheet(p, out, r, cols=8):
    """one still from the middle of every shot, numbered, for a frame-by-frame look at framing/glitches"""
    ed = [0.0] + r['cut_times'] + [r['duration']]; mids = [(a + b) / 2 for a, b in zip(ed, ed[1:])]
    sel = '+'.join("eq(n\\,%d)" % int(m * r['fps']) for m in mids)
    rows = (len(mids) + cols - 1) // cols
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-vf', "select='%s',scale=220:-2,drawtext=text='%%{n}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=%dx%d" % (sel, cols, rows), '-frames:v', '1', '-vsync', 'vfr', out])
    return out


if __name__ == '__main__':
    a = sys.argv[1:]; p = a[0]; r = analyse(p); f = gate(r, '--long' in a); r['fails'] = f; r['verdict'] = 'PASS' if not f else 'FAIL'
    if '--sheet' in a: sheet(p, a[a.index('--sheet') + 1], r)
    if '--json' in a: json.dump(r, open(a[a.index('--json') + 1], 'w'), indent=1)
    print(json.dumps({k: v for k, v in r.items() if k not in ('cut_times', 'shot_luma')}, indent=1))
    sys.exit(0 if not f else 1)
