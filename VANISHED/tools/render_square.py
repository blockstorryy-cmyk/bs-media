# 2560x2560 (1440p) Eevee render in resumable chunks:  blender -b <film>.blend -P render_square.py
import bpy, os, sys, glob, time
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(n, d): return type(d)(argv[argv.index(n) + 1]) if n in argv else d
CHUNK = arg('--chunk', 120); FA = arg('--from', 0); FB = arg('--to', 0)
sc = bpy.context.scene; sc.render.resolution_x = sc.render.resolution_y = 2560; sc.render.resolution_percentage = 100
sc.render.use_persistent_data = True; sc.eevee.taa_render_samples = 12
sc.render.image_settings.media_type = 'VIDEO'; sc.render.image_settings.file_format = 'FFMPEG'
sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'; sc.render.ffmpeg.constant_rate_factor = 'PERC_LOSSLESS'; sc.render.ffmpeg.ffmpeg_preset = 'REALTIME'; sc.render.ffmpeg.audio_codec = 'NONE'
here = os.path.dirname(bpy.data.filepath); rd = os.path.join(here, 'render1440' if not FB else 'render_test'); os.makedirs(rd, exist_ok=True)
for f in glob.glob(os.path.join(rd, 'tmp_*')): os.remove(f)
F0, F1 = (FA, FB) if FB else (sc.frame_start, sc.frame_end); ch = [(a, min(F1, a + CHUNK - 1)) for a in range(F0, F1 + 1, CHUNK)]; t0 = time.time(); done = 0
for i, (a, b) in enumerate(ch):
    out = os.path.join(rd, 'chunk_%04d.mp4' % a)
    if os.path.exists(out) and os.path.getsize(out) > 1000 and not FB: continue
    sc.frame_start, sc.frame_end = a, b; sc.render.filepath = os.path.join(rd, 'tmp_'); bpy.ops.render.render(animation=True)
    tmp = sorted(glob.glob(os.path.join(rd, 'tmp_*')), key=os.path.getmtime)
    if not tmp: raise SystemExit('no file for chunk %d' % a)
    os.replace(tmp[-1], out); done += b - a + 1; s = (time.time() - t0) / done; left = sum(y - x + 1 for x, y in ch[i + 1:])
    print('=== chunk %d/%d  %.2f s/frame  ~%d min left for this film ===' % (i + 1, len(ch), s, left * s / 60), flush=True)
if not FB:
    open(os.path.join(rd, 'list.txt'), 'w').write(''.join("file 'chunk_%04d.mp4'\n" % a for a, b in ch)); open(os.path.join(rd, 'ALL_DONE'), 'w').write('ok')
print('=== RENDER DONE ===')
