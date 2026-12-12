# VANISHED - morning start (one step, no questions)
# Run from F:\BLOCK STORY\VANISHED :   python tools\morning_start.py
# 1) joins every <ep>.blend.partN / audio.flac.partN set, checks size + SHA-256 (and the shared tex\\ textures) against MANIFEST.json
# 2) starts a small background waiter: if FRAMED / ONE LAST RUN (or any other STUDIO run) is still rendering, it waits for it to finish,
#    then starts STUDIO for the 8 VANISHED episodes. The long film is made by the pipeline "post" step after all 8.
import os, sys, json, hashlib, subprocess, datetime, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDIO = os.path.join(os.path.dirname(ROOT), '_pipeline')
DAY = datetime.date.today().isoformat()
LOG = os.path.join(STUDIO, 'logs', 'vanished_morning_%s.log' % DAY)
os.makedirs(os.path.dirname(LOG), exist_ok=True)
FLAGS = 0x00000008 | 0x00000200 if os.name == 'nt' else 0   # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP


def log(*a):
    s = '%s  %s' % (datetime.datetime.now().strftime('%H:%M:%S'), ' '.join(str(x) for x in a)); print(s, flush=True)
    open(LOG, 'a', encoding='utf-8').write(s + '\n')


def studio_busy():
    """True if another studio.py / blender render is running (FRAMED / ONE LAST RUN etc.)"""
    if os.name != 'nt': return False
    try:
        out = subprocess.run(['powershell', '-NoProfile', '-Command', "Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne %d } | Select-Object -ExpandProperty CommandLine" % os.getpid()],
                             capture_output=True, text=True, timeout=60).stdout.lower()
    except Exception as e:
        log('process check failed:', e); return False
    return any(('studio.py' in l and 'vanished' not in l) or ('blender' in l and ' -b ' in l and 'vanished' not in l) for l in out.splitlines() if 'get-ciminstance' not in l)


def waiter():
    eps = json.load(open(os.path.join(ROOT, 'pipeline.json')))['episodes']
    n = 0
    while studio_busy():
        if n % 6 == 0: log('waiting: another STUDIO render is still running (checking every 5 min)')
        n += 1; time.sleep(300)
    todo = [ep for ep in eps if not any(f.endswith('_VERTICAL_1440p.mp4') for f in os.listdir(os.path.join(ROOT, ep, 'final')))]
    if not todo: log('all VANISHED finals already exist'); return
    jobs = ','.join('VANISHED/' + ep for ep in todo)
    out = open(os.path.join(STUDIO, 'logs', 'vanished_studio_%s.log' % DAY), 'a')
    subprocess.Popen([sys.executable, 'studio.py', 'run', '--jobs', jobs], cwd=STUDIO, stdout=out, stderr=subprocess.STDOUT, creationflags=FLAGS)
    log('STUDIO started:', jobs)


def main():
    man = json.load(open(os.path.join(ROOT, 'MANIFEST.json')))
    eps = json.load(open(os.path.join(ROOT, 'pipeline.json')))['episodes']
    bad = []
    for key, want in man.items():
        ep, base = key.split('/'); d = os.path.join(ROOT, ep); dst = os.path.join(d, base)
        if ep != '.': os.makedirs(os.path.join(d, 'final'), exist_ok=True)
        parts = [os.path.join(d, '%s.part%d' % (base, i)) for i in range(want['parts'])]
        if want['parts'] and all(os.path.exists(p) for p in parts):
            h = hashlib.sha256(); tmp = dst + '.joining'
            with open(tmp, 'wb') as o:
                for p in parts: b = open(p, 'rb').read(); o.write(b); h.update(b)
            if os.path.getsize(tmp) == want['size'] and h.hexdigest() == want['sha256']:
                os.replace(tmp, dst); [os.remove(p) for p in parts]; log('joined + verified', key, want['size']); continue
            os.remove(tmp); log('CHECK FAILED', key, '(parts damaged - copy the folder again)'); bad.append(ep); continue
        if os.path.exists(dst) and os.path.getsize(dst) == want['size'] and hashlib.sha256(open(dst, 'rb').read()).hexdigest() == want['sha256']:
            log('ok', key); continue
        if key == './assets.tar' and all(os.path.exists(os.path.join(ROOT, f)) for f in want['files']): log('ok (textures + audio already unpacked)'); continue
        log('MISSING or DAMAGED', key, '(copy the folder again)'); bad.append(ep)
    tarp = os.path.join(ROOT, 'assets.tar'); want = man.get('./assets.tar')
    if want and os.path.exists(tarp) and './assets.tar' not in [b for b in bad]:
        import tarfile
        with tarfile.open(tarp) as tf: tf.extractall(ROOT)
        wrong = [f for f, h in want['files'].items() if not os.path.exists(os.path.join(ROOT, f)) or hashlib.sha256(open(os.path.join(ROOT, f), 'rb').read()).hexdigest() != h]
        if wrong: log('CHECK FAILED after unpacking:', wrong[:5]); bad.append('assets')
        else: os.remove(tarp); log('unpacked + verified', len(want['files']), 'files (textures + audio)')
    elif want and not all(os.path.exists(os.path.join(ROOT, f)) for f in want['files']): bad.append('assets')
    if bad:
        log('!!! NOT STARTED, problem with:', sorted(set(bad)))
        if sys.stdin and sys.stdin.isatty(): input('Press Enter...')
        return
    log('all VANISHED files ready (8 episodes + shared textures)')
    mark = os.path.join(ROOT, 'STARTED.txt')
    if os.path.exists(mark) and '--force' not in sys.argv:
        log('already started earlier (' + open(mark).read().strip() + ') - nothing to do. Use --force to start again.'); return
    open(mark, 'w').write(datetime.datetime.now().isoformat(timespec='minutes'))
    out = open(os.path.join(STUDIO, 'logs', 'vanished_waiter_%s.log' % DAY), 'a')
    subprocess.Popen([sys.executable, os.path.abspath(__file__), '--wait'], cwd=ROOT, stdout=out, stderr=subprocess.STDOUT, creationflags=FLAGS)
    log('background waiter started: VANISHED render begins automatically as soon as FRAMED / ONE LAST RUN finishes (log: _pipeline\\logs\\vanished_morning_%s.log)' % DAY)


if __name__ == '__main__':
    waiter() if '--wait' in sys.argv else main()
