# TURBO worker: blender -b <film>.blend -P turbo/render_turbo.py -- --out <dir> [--preset turbo] [--chunk 96]
#        [--frames a-b] [--quality] [--set k=v ...]
# Several workers can run on the same film at once: each claims the next free chunk with an atomic lock file, so
# 2 Blenders keep the GPU busy while the other one does its CPU work (scene update, animation, video write).
# Resumable: finished chunks (chunk_XXXXX.mp4 + .ok) are never rendered again. Crash = rerun the same command.
import bpy, os, sys, glob, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import turbo.settings as TS
import turbo.lowmem.texdiet as TD

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(n, d):
    return type(d)(argv[argv.index(n) + 1]) if n in argv else d
OUT = os.path.abspath(arg('--out', os.path.join(os.path.dirname(bpy.data.filepath), 'turbo_render')))
PRESET = arg('--preset', 'turbo'); CHUNK = arg('--chunk', 96); FR = arg('--frames', ''); WID = arg('--worker', 'w%d' % os.getpid())
over = {}
for i, a in enumerate(argv):
    if a == '--set':
        k, v = argv[i + 1].split('=', 1)
        over[k] = v if not v.replace('.', '').isdigit() else (float(v) if '.' in v else int(v))
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
if '--quality' in argv:                               # opt-in world/texture/animation upgrade (new series only)
    from turbo.quality import upgrade_all
    upgrade_all(sc)
TD.run()                                              # 8-bit <=1024 px textures: fits 16 GB RAM / 8 GB VRAM
P = TS.apply(sc, PRESET, **over)
im = sc.render.image_settings
try: im.media_type = 'VIDEO'
except Exception: pass
im.file_format = 'FFMPEG'; ff = sc.render.ffmpeg
ff.format = 'MPEG4'; ff.codec = 'H264'; ff.constant_rate_factor = 'PERC_LOSSLESS'; ff.ffmpeg_preset = 'REALTIME'; ff.audio_codec = 'NONE'
F0, F1 = (map(int, FR.split('-')) if FR else (sc.frame_start, sc.frame_end)); F0, F1 = int(F0), int(F1)
chunks = [(a, min(F1, a + CHUNK - 1)) for a in range(F0, F1 + 1, CHUNK)]
json.dump(dict(chunks=chunks, preset=PRESET, settings=P, res=[sc.render.resolution_x, sc.render.resolution_y], fps=sc.render.fps),
          open(os.path.join(OUT, 'plan.json'), 'w'))
t0 = time.time(); done = 0
for a, b in chunks:
    base = os.path.join(OUT, 'chunk_%05d' % a)
    if os.path.exists(base + '.ok'): continue
    try: fd = os.open(base + '.lock', os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, WID.encode()); os.close(fd)
    except FileExistsError:
        if time.time() - os.path.getmtime(base + '.lock') < 3 * 3600: continue      # another worker owns it
        os.remove(base + '.lock'); continue                                         # stale lock from a crash: next run takes it
    tmp = os.path.join(OUT, 'tmp_%s_' % WID)
    for f in glob.glob(tmp + '*'): os.remove(f)
    sc.frame_start, sc.frame_end = a, b; sc.render.filepath = tmp
    bpy.ops.render.render(animation=True)
    got = sorted(glob.glob(tmp + '*'), key=os.path.getmtime)
    if not got: raise SystemExit('turbo: no file for chunk %d' % a)
    os.replace(got[-1], base + '.mp4'); open(base + '.ok', 'w').write('%d-%d' % (a, b)); os.remove(base + '.lock')
    done += b - a + 1; spf = (time.time() - t0) / done
    print('=== [%s] chunk %d-%d  %.2f s/frame (this worker) ===' % (WID, a, b, spf), flush=True)
print('=== TURBO WORKER DONE ===', flush=True)
