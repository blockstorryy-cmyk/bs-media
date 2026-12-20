# OPTIMIZE ALL: one run over every episode scene -> invisible optimizer checked and switched on where it is identical.
#   python optimize_all.py ["F:\BLOCK STORY"] ["E:\BLOCK STORY\HORROR_V2_dl\HORROR_V2"] [--mode full1080]
# Finds every <folder>\<ep>\<ep>.blend, skips episodes already checked (opt_<mode>.json), runs the shot analysis and
# opt_check.py, then writes <_turbo>\OPT_REPORT.txt (speed + energy per episode) and copies every before/after
# picture to <_turbo>\opt_pictures\. Waits while another Blender render is running (never fights over the GPU).
import os, sys, glob, json, shutil, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); TURBO = os.path.dirname(os.path.dirname(HERE))
a = sys.argv[1:]; MODE = a[a.index('--mode') + 1] if '--mode' in a else 'full1080'
roots = [x for x in a if not x.startswith('--') and x != MODE] or [r'F:\BLOCK STORY', r'E:\BLOCK STORY\HORROR_V2_dl\HORROR_V2']
NOWIN = 0x08000000 if os.name == 'nt' else 0
def log(*x): print(time.strftime('%H:%M:%S'), *x, flush=True)


def busy():
    if os.name != 'nt': return False
    try:
        out = subprocess.run(['powershell', '-NoProfile', '-Command', 'Get-CimInstance Win32_Process | Select-Object -ExpandProperty CommandLine'],
                             capture_output=True, text=True, timeout=60, creationflags=NOWIN).stdout.lower()
    except Exception: return False
    return any('blender' in l and ' -b ' in l and 'opt_check' not in l and 'get-ciminstance' not in l for l in out.splitlines())


eps = []
for r in roots:
    for b in glob.glob(os.path.join(r, '**', '*.blend'), recursive=True):
        n = os.path.splitext(os.path.basename(b))[0]
        if os.path.basename(os.path.dirname(b)) == n and '_turbo' not in b and not b.endswith('.blend1'): eps.append(b)
log('%d episode scenes found' % len(eps))
pics = os.path.join(TURBO, 'opt_pictures'); os.makedirs(pics, exist_ok=True)
for b in eps:
    d = os.path.dirname(b); k = os.path.basename(d)
    if os.path.exists(os.path.join(d, 'opt_%s.json' % MODE)): continue
    while busy(): log('GPU busy with a render - waiting 5 min'); time.sleep(300)
    log('==', k)
    subprocess.run([sys.executable, os.path.join(HERE, 'run_cull.py'), b, MODE, '--analyze-only'], creationflags=NOWIN)
    subprocess.run([sys.executable, os.path.join(HERE, 'opt_check.py'), b, MODE], creationflags=NOWIN)
    p = os.path.join(d, 'opt_before_after_%s.png' % MODE)
    if os.path.exists(p): shutil.copy(p, os.path.join(pics, '%s_%s.png' % (k, MODE)))
with open(os.path.join(TURBO, 'OPT_REPORT.txt'), 'w', encoding='utf-8') as R:
    for b in eps:
        t = os.path.join(os.path.dirname(b), 'opt_%s.txt' % MODE)
        if os.path.exists(t): R.write('=== %s\n%s\n' % (os.path.basename(os.path.dirname(b)), open(t, encoding='utf-8').read()))
log('report: %s, pictures: %s' % (os.path.join(TURBO, 'OPT_REPORT.txt'), pics))
