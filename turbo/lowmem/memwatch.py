# Memory watchdog for Blender (Windows private bytes / Linux RSS). Kills Blender BEFORE the PC freezes.
#   import memwatch; memwatch.start(limit_gb=12, log=print, tag='bsi1')
import os, sys, threading, time, ctypes


def private_gb():
    if os.name == 'nt':
        class PMC(ctypes.Structure):
            _fields_ = [('cb', ctypes.c_ulong), ('PageFaultCount', ctypes.c_ulong), ('PeakWorkingSetSize', ctypes.c_size_t),
                        ('WorkingSetSize', ctypes.c_size_t), ('QuotaPeakPagedPoolUsage', ctypes.c_size_t), ('QuotaPagedPoolUsage', ctypes.c_size_t),
                        ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t), ('QuotaNonPagedPoolUsage', ctypes.c_size_t),
                        ('PagefileUsage', ctypes.c_size_t), ('PeakPagefileUsage', ctypes.c_size_t), ('PrivateUsage', ctypes.c_size_t)]
        c = PMC(); c.cb = ctypes.sizeof(PMC); k32 = ctypes.WinDLL('kernel32', use_last_error=True)
        k32.GetCurrentProcess.restype = ctypes.c_void_p                      # 64-bit pseudo handle (default int truncated it -> 0.00 GB)
        fn = getattr(k32, 'K32GetProcessMemoryInfo', None) or ctypes.WinDLL('psapi').GetProcessMemoryInfo
        fn.argtypes = [ctypes.c_void_p, ctypes.POINTER(PMC), ctypes.c_ulong]; fn.restype = ctypes.c_int
        fn(k32.GetCurrentProcess(), ctypes.byref(c), c.cb)
        return c.PrivateUsage / 2 ** 30
    try:
        for l in open('/proc/self/status'):
            if l.startswith('VmRSS'): return int(l.split()[1]) / 2 ** 20
    except Exception: pass
    return 0.0


STATE = {'stage': 'start', 'peak': 0.0}


def stage(name, log=print):
    STATE['stage'] = name; log('MEM %-28s %.2f GB' % (name, private_gb()))


def start(limit_gb=12.0, log=print, every=2.0, on_kill=None):
    def run():
        last = 0
        while True:
            g = private_gb(); STATE['peak'] = max(STATE['peak'], g)
            if g - last > .5: log('MEM   ... %.2f GB during "%s"' % (g, STATE['stage'])); last = g
            if g > limit_gb:
                log('MEM LIMIT %.1f GB passed (%.2f GB) during "%s" -> Blender stopped to protect the PC' % (limit_gb, g, STATE['stage']))
                try:
                    if on_kill: on_kill()
                except Exception: pass
                sys.stdout.flush(); os._exit(3)
            time.sleep(every)
    t = threading.Thread(target=run, daemon=True); t.start(); return t
