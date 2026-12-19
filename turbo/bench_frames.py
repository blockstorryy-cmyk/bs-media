# (used by bench.py) blender -b film.blend -P turbo/bench_frames.py -- --preset turbo --frames 10,200 --out dir
import bpy, os, sys, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import turbo.settings as TS
import turbo.lowmem.texdiet as TD
argv = sys.argv[sys.argv.index('--') + 1:]
def arg(n, d=None): return argv[argv.index(n) + 1] if n in argv else d
sc = bpy.context.scene; pre = arg('--preset'); out = arg('--out'); os.makedirs(out, exist_ok=True)
if arg('--res'): sc.render.resolution_x, sc.render.resolution_y = map(int, arg('--res').split('x'))
TD.run()                                              # 8-bit <=1024 px textures: fits 16 GB RAM / 8 GB VRAM
TS.apply(sc, pre)
im = sc.render.image_settings
try: im.media_type = 'IMAGE'
except Exception: pass
im.file_format = 'PNG'; im.color_depth = '8'; im.compression = 15
fr = [int(x) for x in arg('--frames').split(',')]; times = []
for i, f in enumerate([fr[0]] + fr):                      # first render = warm-up (shader compile, texture upload)
    sc.frame_set(f); sc.render.filepath = os.path.join(out, '%s_f%05d.png' % (pre, f) if i else 'warmup.png')
    t = time.time(); bpy.ops.render.render(write_still=True); times.append(time.time() - t)
print('BENCH_JSON ' + json.dumps(dict(preset=pre, warmup=times[0], times=times[1:], res=[sc.render.resolution_x, sc.render.resolution_y],
                                    pct=sc.render.resolution_percentage)), flush=True)
