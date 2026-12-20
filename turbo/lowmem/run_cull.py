# RENDER WITH SHOT CULLING (plain Python, run on the PC): one Blender per group of shots, each loading only what its
# cameras see, watched from outside (killed at MEM_LIMIT_GB). Frames land in the same frames\ folder as render_fast.
#   python run_cull.py <ep.blend> full1080|land1080|full|preview [--analyze-only]
# 1) analyze (once per blend+mode, ~1-3 min): cull.py writes cull_<mode>.json next to the blend
# 2) every group whose frames are not all on disk -> blender -b ep.blend -P render_fast.py -- <mode>  with
#    CULL_JSON / CULL_GROUP set. Resumable at frame level (render_fast skips existing frames).
import os, sys, json, time, subprocess, glob, ctypes
HERE = os.path.dirname(os.path.abspath(__file__))
BL = os.environ.get('BLENDER') or (sorted(glob.glob(r'C:\Program Files\Blender Foundation\Blender 5*\blender.exe')) or ['blender'])[-1]
LIMIT = float(os.environ.get('MEM_LIMIT_GB', 13)) * 2 ** 30
NOWIN = 0x08000000 if os.name == 'nt' else 0


def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)


def private_bytes(pid):
    if os.name != 'nt':
        try: return int(open('/proc/%d/status' % pid).read().split('VmRSS:')[1].split()[0]) * 1024
        except Exception: return 0
    class PMC(ctypes.Structure):
        _fields_ = [('cb', ctypes.c_ulong), ('a', ctypes.c_ulong)] + [(n, ctypes.c_size_t) for n in ('b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'PrivateUsage')]
    k = ctypes.WinDLL('kernel32'); k.OpenProcess.restype = ctypes.c_void_p; k.OpenProcess.argtypes = [ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
    fn = k.K32GetProcessMemoryInfo; fn.argtypes = [ctypes.c_void_p, ctypes.POINTER(PMC), ctypes.c_ulong]
    h = k.OpenProcess(0x1000 | 0x0010, 0, pid)            # QUERY_LIMITED_INFORMATION | VM_READ
    if not h: return 0
    c = PMC(); c.cb = ctypes.sizeof(PMC); fn(h, ctypes.byref(c), c.cb); k.CloseHandle(ctypes.c_void_p(h)); return c.PrivateUsage


def blender(args, env, logf):
    if os.environ.get('GPU_BACKEND'): args = ['--gpu-backend', os.environ['GPU_BACKEND']] + args
    p = subprocess.Popen([BL] + args, env=env, stdout=open(logf, 'a'), stderr=subprocess.STDOUT, creationflags=NOWIN)
    peak = 0
    while p.poll() is None:
        time.sleep(1); peak = max(peak, private_bytes(p.pid))
        if peak > LIMIT: p.kill(); p.wait(); return 'KILLED', peak
    return p.returncode, peak


MODE_EXPR = {   # same camera/resolution setup render_fast applies, so the analysis sees the real framing
    'full': 'import bpy; s=bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1440, 2560, 100',
    'full1080': 'import bpy; s=bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, 100',
    'land1080': 'import bpy; s=bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1080, 100\nfor c in bpy.data.cameras: c.sensor_fit = "VERTICAL"; c.sensor_height = 30.0',
    'turbo': 'import bpy, os; s=bpy.context.scene; r=os.environ.get("RES"); s.render.resolution_percentage = 100\nif r: s.render.resolution_x, s.render.resolution_y = map(int, r.lower().split("x"))',
    'preview': 'import bpy; s=bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 720, 1280, 100',
}


def main():
    blend, mode = os.path.abspath(sys.argv[1]), sys.argv[2]; d = os.path.dirname(blend)
    cj = os.path.join(d, 'cull_%s.json' % mode); logf = os.path.join(d, 'render_%s.log' % mode)
    env = dict(os.environ)
    if not os.path.exists(cj):
        log('analyze shots', os.path.basename(blend), mode)
        rc, pk = blender(['-b', blend, '--disable-autoexec', '--python-expr', MODE_EXPR[mode], '-P', os.path.join(HERE, 'cull.py'), '--', cj], env, logf)
        log('analyze done rc=%s peak %.1f GB' % (rc, pk / 2 ** 30))
        if not os.path.exists(cj): raise SystemExit('cull analysis failed, see ' + logf)
    C = json.load(open(cj)); log('%d objects / %d materials in the scene -> %d groups' % (C['objects'], C['materials'], len(C['groups'])))
    if '--analyze-only' in sys.argv:
        for i, g in enumerate(C['groups']): log('  group %d frames %d-%d shots %d objects %d materials %d' % (i, g['frames'][0], g['frames'][1], g['shots'], g['objects'], g['materials']))
        return
    out = os.path.join(d, {'land1080': 'frames_land', 'turbo': 'frames_turbo'}.get(mode, 'frames' if mode in ('full', 'full1080') else 'preview')); pre = 'p_' if mode == 'preview' else 'f_'
    fails = 0
    for i, g in enumerate(C['groups']):
        a, b = g['frames']
        def ok(f): p = os.path.join(out, '%s%04d.png' % (pre, f)); return os.path.exists(p) and os.path.getsize(p) > 0
        if all(ok(f) for f in range(a, b + 1)): continue
        sj = os.path.join(out, 'shots_%d_%d.json' % (a, b))
        if os.path.exists(sj) and os.environ.get('STEP', '1') != '1':   # STEP>1 render: done when every key frame exists
            J = json.load(open(sj))                       # (STEP=1 = fill the in-betweens for real -> needs every frame)
            steps = J.get('steps') or [max(1, int(J.get('step', 1)))] * len(J['shots'])
            if all(ok(f) for (x, y), st in zip(J['shots'], steps) for f in list(range(x, x + (y - x) // st * st + 1, st)) + [y]): continue
        for f in range(a, b + 1):                         # drop 0-byte placeholders from a killed run
            p = os.path.join(out, '%s%04d.png' % (pre, f))
            if os.path.exists(p) and os.path.getsize(p) == 0: os.remove(p)
        # memory ladder: a group that dies (killed at the limit / memwatch exit 3) is retried lighter on RAM. Step 1 is
        # visually identical (subdivision capped at 1: SSIM 0.9996 on bsa), step 2 also drops persistent data (slower frames).
        L1 = {'SIMPLIFY_SUBDIV': '1', 'SIMPLIFY_CHILD': '1', 'NO_PERSIST': '1', 'NO_JITTER': '1', 'SHADER_WORKERS': '1', 'OPT': '0'}   # all SSIM >= .9996
        L2 = dict(L1, SHADOW_POOL='256', SHADOW_RES='0.75')                                       # SSIM .998
        # rung 3: props that stay tiny on screen share one material (PROXY_PX) + their geometry is decimated (OPT=1);
        # nothing disappears, big/near objects and characters untouched
        L3 = dict(L2, PROXY_PX=os.environ.get('PROXY_PX', '40'), OPT='1', OPT_LEVEL='1'); L3.pop('NO_PERSIST')
        for lad, extra in enumerate(({}, L1, L2, L3)):
            e = dict(env, CULL_JSON=cj, CULL_GROUP=str(i), **extra); t = time.time()
            rc, pk = blender(['-b', blend, '--disable-autoexec', '-P', os.path.join(HERE, 'render_fast.py'), '--', mode], e, logf)
            log('group %d/%d frames %d-%d (%d obj, %d mat)%s: rc=%s peak %.1f GB, %.1f min' % (i + 1, len(C['groups']), a, b, g['objects'], g['materials'],
                ' [memory step %d]' % lad if lad else '', rc, pk / 2 ** 30, (time.time() - t) / 60))
            if rc == 0: break
            for f in range(a, b + 1):                     # placeholders of the killed run
                p = os.path.join(out, '%s%04d.png' % (pre, f))
                if os.path.exists(p) and os.path.getsize(p) == 0: os.remove(p)
        if rc != 0: fails += 1
    log('DONE, %d group(s) failed' % fails); sys.exit(1 if fails else 0)


if __name__ == '__main__': main()
