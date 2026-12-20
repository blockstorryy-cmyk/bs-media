# 2-HOUR DAY BUDGET: checks BEFORE rendering whether a whole day (all episodes of a series folder) fits the time limit.
#   python turbo\budget.py "F:\BLOCK STORY\<series>" [--minutes 120] [--auto]
# For every episode: scene weight (render polygons, materials, textures) against the lean budget for this PC
# (RTX 3060 Ti 8 GB / 16 GB RAM), plus 3 real test frames with the day's preset -> seconds per frame.
# Estimate = frames x s/frame x (share rendered with STEP 2 incl. quality-gate re-renders) + RIFE + finish.
# --auto: if the day does not fit, picks per episode the next faster preset that bench.py proved looks the same
# (SSIM >= 0.97 vs reference) and writes it into day.json ("preset" per episode). Never lowers below that bar:
# if it still does not fit, it says which scenes are too heavy and by how much (the fix is a lighter scene).
import os, sys, json, re, time, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run_turbo as RT
import day as DAY

a = sys.argv[1:]
def opt(n, d=None): return a[a.index(n) + 1] if n in a else d
LIMIT = float(opt('--minutes', 120))
# lean scene budget for this PC (Midnight Wheel class scenes render well under 1 s/frame)
BUDGET = dict(polys=1_500_000, materials=120, images=150, tex_mp=120)
STEP_SHARE = float(opt('--step-share', 0.6))     # STEP 2 renders 50 % + ~10 % re-rendered by the quality gate (rain etc.)
RIFE_SPF, FINISH_SPF = 0.12, 0.05                # RTX 3060 Ti, per output frame (both crops)
LADDER = ['reference', 'quality', 'fast100', 'balanced', 'turbo', 'ultra_fast']

STATS = r'''
import bpy, json
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
polys = 0
for inst in dg.object_instances:
    o = inst.object
    if o.type == 'MESH' and not o.hide_render:
        try: polys += len(o.data.polygons)
        except Exception: pass
mats = {s.material.name for o in sc.objects if not o.hide_render for s in getattr(o, 'material_slots', []) if s.material}
imgs = [i for i in bpy.data.images if i.users and i.source in ('FILE', 'TILED')]
mp = sum(i.size[0] * i.size[1] for i in imgs) / 1e6
print('STATS_JSON ' + json.dumps(dict(frames=[sc.frame_start, sc.frame_end], res=[sc.render.resolution_x, sc.render.resolution_y], fps=sc.render.fps,
      polys=polys, materials=len(mats), images=len(imgs), tex_mp=round(mp, 1), objects=len([o for o in sc.objects if not o.hide_render]))))
'''


def blender_json(args, tag):
    r = subprocess.run([RT.blender(), '-b'] + args, capture_output=True, text=True, creationflags=RT.NOWIN)
    m = re.search(tag + r' (.*)', r.stdout or '')
    if not m: raise SystemExit('Blender failed (%s): %s' % (tag, (r.stdout or '')[-1500:] + (r.stderr or '')[-800:]))
    return json.loads(m.group(1))


def stats(blend): return blender_json([blend, '--python-expr', STATS], 'STATS_JSON')


def spf(blend, preset, frames, res=None):
    out = os.path.join(os.path.dirname(blend), '_budget_test'); shutil.rmtree(out, ignore_errors=True)
    args = [blend, '-P', os.path.join(HERE, 'bench_frames.py'), '--', '--preset', preset, '--frames', ','.join(map(str, frames)), '--out', out]
    if res: args += ['--res', res]
    r = blender_json(args, 'BENCH_JSON'); shutil.rmtree(out, ignore_errors=True)
    return sum(r['times']) / len(r['times'])


def main():
    D = DAY.load(); auto = '--auto' in a
    bench = RT.CFG.get('bench', {}).get('presets', {})
    good = [p for p in LADDER if p == 'reference' or bench.get(p, {}).get('ssim', 0) >= .97] or [RT.CFG.get('preset', 'turbo')]
    rows = []; total = 0.0
    for e in D['episodes']:
        S = stats(e['blend']); f0, f1 = S['frames']; n = f1 - f0 + 1
        pre = e.get('preset') or RT.CFG.get('preset', 'turbo')
        test = [f0 + int(n * k / 4) for k in (1, 2, 3)]
        t = spf(e['blend'], pre, [test[0]] + test, e.get('res'))   # first frame = warm-up, bench_frames drops it
        est = n * (t * STEP_SHARE + RIFE_SPF + FINISH_SPF) / 60
        over = {k: S[k] / BUDGET[k] for k in BUDGET if S[k] > BUDGET[k]}
        rows.append(dict(e=e, S=S, n=n, pre=pre, spf=t, est=est, over=over)); total += est
        print('%-14s %5d fr  %6.2f s/fr (%s)  ~%5.1f min   polys %.2fM  mats %d  tex %d (%.0f MP)%s' % (
            e['key'], n, t, pre, est, S['polys'] / 1e6, S['materials'], S['images'], S['tex_mp'],
            ('   TOO HEAVY: ' + ', '.join('%s x%.1f' % kv for kv in over.items())) if over else ''), flush=True)
    print('\nDAY TOTAL ~%.0f min (limit %.0f)  ->  %s' % (total, LIMIT, 'FITS' if total <= LIMIT else 'DOES NOT FIT'), flush=True)
    if total > LIMIT and auto:
        for r in sorted(rows, key=lambda r: -r['est']):                  # heaviest first, one step at a time
            while total > LIMIT and r['pre'] in good and good.index(r['pre']) + 1 < len(good):
                nxt = good[good.index(r['pre']) + 1]; e = r['e']; f0 = r['S']['frames'][0]
                t = spf(e['blend'], nxt, [f0 + int(r['n'] * k / 4) for k in (1, 1, 2, 3)], e.get('res'))
                new = r['n'] * (t * STEP_SHARE + RIFE_SPF + FINISH_SPF) / 60
                print('  %s: %s -> %s  %.1f -> %.1f min' % (e['key'], r['pre'], nxt, r['est'], new), flush=True)
                total += new - r['est']; r.update(pre=nxt, est=new, spf=t)
        p = os.path.join(DAY.SD, 'day.json')
        J = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else dict(episodes=[dict(key=r['e']['key']) for r in rows])
        for je in J['episodes']:
            for r in rows:
                if r['e']['key'] == je['key']: je['preset'] = r['pre']
        json.dump(J, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        print('day.json updated. NEW TOTAL ~%.0f min -> %s' % (total, 'FITS' if total <= LIMIT else 'STILL DOES NOT FIT'), flush=True)
    if total > LIMIT:
        need = total / LIMIT
        print('To fit, the heaviest scenes must render ~%.1fx faster. Biggest wins, in order:' % need)
        print('  1) lighter scenes: <= %.1fM render polygons, <= %d materials, <= %d textures (decimate background props, '
              'instance repeated objects, bake far scenery to cards)' % (BUDGET['polys'] / 1e6, BUDGET['materials'], BUDGET['images']))
        print('  2) volumetrics only where the story needs them (fog/god rays cost the most per frame)')
        print('  3) run bench.py again after the scene changes (it picks the fastest look-identical preset)')
    return 0 if total <= LIMIT else 1


if __name__ == '__main__': sys.exit(main())
