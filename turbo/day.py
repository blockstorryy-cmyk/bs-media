# RENDER DAY - one click for a whole series day: renders every episode with TURBO, finishes the vertical shorts
# (captions + audio + film grade, 1440x2560) and the horizontal long film (parts joined, recap/teaser cuts), cleans up.
#   python turbo\day.py "F:\BLOCK STORY\MIDNIGHT WHEEL" [--only ep1,ep2] [--no-long] [--shutdown] [--quality] [--now]
# Series folder: day.json (see DAY_JSON_EXAMPLE in README) or the classic package layout
#   pipeline.json {"episodes": [...]}, <ep>\<ep>.blend, <ep>\audio.flac, <ep>\captions_vertical/horizontal.ass, CUTS.json
# Safe to rerun at any time: every finished step is skipped, an interrupted render continues from its last chunk.
import os, sys, json, time, glob, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run_turbo as RT

a = sys.argv[1:]
def opt(n, d=None): return a[a.index(n) + 1] if n in a else d
SD = os.path.abspath(a[0]); NAME = os.path.basename(SD.rstrip('\\/'))
LOGD = os.path.join(SD, '_logs'); os.makedirs(LOGD, exist_ok=True)
LOG = open(os.path.join(LOGD, 'render_day_%s.log' % time.strftime('%Y-%m-%d')), 'a', encoding='utf-8')


def log(*x):
    s = '%s  %s' % (time.strftime('%H:%M:%S'), ' '.join(map(str, x))); print(s, flush=True); LOG.write(s + '\n'); LOG.flush()


def load():
    p = os.path.join(SD, 'day.json')
    if os.path.exists(p): D = json.load(open(p, encoding='utf-8'))
    else:
        eps = json.load(open(os.path.join(SD, 'pipeline.json')))['episodes']
        D = dict(episodes=[dict(key=e) for e in eps])
    cuts = json.load(open(os.path.join(SD, 'CUTS.json'))) if os.path.exists(os.path.join(SD, 'CUTS.json')) else {}
    for e in D['episodes']:
        k = e['key']; d = os.path.join(SD, k)
        e.setdefault('blend', os.path.join(k, k + '.blend')); e.setdefault('audio', os.path.join(k, 'audio.flac'))
        e.setdefault('ass_v', os.path.join(k, 'captions_vertical.ass')); e.setdefault('ass_h', os.path.join(k, 'captions_horizontal.ass'))
        for f in ('blend', 'audio', 'ass_v', 'ass_h', 'blend_h'):
            if e.get(f) and not os.path.isabs(e[f]): e[f] = os.path.join(SD, e[f])
        c = cuts.get(k, {}); e.setdefault('film_in', c.get('film_in')); e.setdefault('film_out', c.get('film_out'))
        e.setdefault('mood', D.get('mood', 'film'))
    D.setdefault('vertical', '1440x2560'); D.setdefault('horizontal', '2560x1440'); D.setdefault('out', os.path.join(SD, 'FINAL'))
    D.setdefault('long_name', NAME.replace(' ', '_') + '_FULL_16x9.mp4')
    return D


def gpu_busy():
    """another Blender render (other thread / old studio.py) still running -> wait, never fight over the GPU"""
    if os.name != 'nt' or '--now' in a: return False
    try:
        out = subprocess.run(['powershell', '-NoProfile', '-Command', 'Get-CimInstance Win32_Process | Select-Object -ExpandProperty CommandLine'],
                             capture_output=True, text=True, timeout=60, creationflags=RT.NOWIN).stdout.lower()
    except Exception: return False
    me = SD.lower()
    return any(('blender' in l and ' -b ' in l and me not in l) or ('studio.py' in l) for l in out.splitlines() if 'get-ciminstance' not in l)


def have(p): return p and os.path.exists(p) and os.path.getsize(p) > 10000


def main():
    D = load(); OUT = D['out']; os.makedirs(OUT, exist_ok=True)
    eps = [e for e in D['episodes'] if not opt('--only') or e['key'] in opt('--only').split(',')]
    n = 0
    while gpu_busy():
        if n % 6 == 0: log('GPU busy with another render - waiting (checks every 5 min)')
        n += 1; time.sleep(300)
    T0 = time.time(); log('=== RENDER DAY %s: %d episodes, preset %s, %s worker(s), encoder %s ===' % (NAME, len(eps), RT.CFG.get('preset', 'turbo'), RT.CFG.get('workers', 1), RT.encoder()[0]))
    for e in eps:
        k = e['key']; fv = os.path.join(OUT, k + '.mp4'); seg = os.path.join(OUT, '_long_parts', k + '_16x9.mp4')
        need_v = not have(fv); need_h = not ('--no-long' in a) and not have(seg) and not have(os.path.join(OUT, D['long_name']))
        if not (need_v or need_h): log(k, 'done already'); continue
        t = time.time()
        rv = RT.render(e['blend'], os.path.join(os.path.dirname(e['blend']), 'turbo_render'), quality='--quality' in a, res=e.get('res'), preset=e.get('preset'))
        rh = RT.render(e['blend_h'], os.path.join(os.path.dirname(e['blend_h']), 'turbo_render_h'), quality='--quality' in a, res=e.get('res_h'), preset=e.get('preset')) if (need_h and e.get('blend_h')) else rv
        log(k, 'rendered in %.1f min' % ((time.time() - t) / 60))
        au = e['audio'] if have(e['audio']) else None
        if need_v:
            RT.finish(os.path.join(rv, 'master.mp4'), fv, D['vertical'], 'auto', au, e['ass_v'] if os.path.exists(e['ass_v']) else None, e['mood'])
        if need_h:
            os.makedirs(os.path.dirname(seg), exist_ok=True)
            RT.finish(os.path.join(rh, 'master.mp4'), seg, D['horizontal'], 'auto', au, e['ass_h'] if os.path.exists(e['ass_h']) else None, e['mood'],
                      t_in=e.get('film_in'), t_out=e.get('film_out'))
        log(k, 'finished: %s' % fv)
    if '--no-long' not in a and not opt('--only'):
        L = os.path.join(OUT, D['long_name']); parts = [os.path.join(OUT, '_long_parts', e['key'] + '_16x9.mp4') for e in D['episodes']]
        if not have(L) and all(map(have, parts)):
            lst = os.path.join(OUT, '_long_parts', 'list.txt'); open(lst, 'w').write(''.join("file '%s'\n" % os.path.basename(p) for p in parts))
            RT.run([RT.ffmpeg(), '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', L + '.tmp.mp4'])
            os.replace(L + '.tmp.mp4', L); log('long film:', L)
        if have(L): shutil.rmtree(os.path.join(OUT, '_long_parts'), ignore_errors=True)
    # disk hygiene: lossless masters go once every final of that episode exists
    for e in D['episodes']:
        if have(os.path.join(OUT, e['key'] + '.mp4')) and ('--no-long' in a or have(os.path.join(OUT, D['long_name']))):
            for d in ('turbo_render', 'turbo_render_h'):
                for b in (e.get('blend'), e.get('blend_h')):
                    if b: shutil.rmtree(os.path.join(os.path.dirname(b), d), ignore_errors=True)
    log('=== RENDER DAY done in %.1f min -> %s ===' % ((time.time() - T0) / 60, OUT))
    if '--shutdown' in a and os.name == 'nt': subprocess.run(['shutdown', '/s', '/t', '120'])


if __name__ == '__main__':
    try: main()
    except SystemExit as x:
        log('STOPPED:', x); raise
    except Exception as x:
        import traceback; log('ERROR:', x); LOG.write(traceback.format_exc()); raise
