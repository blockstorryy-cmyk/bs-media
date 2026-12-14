# EMPTINESS QC – blocks a render when a shot has big empty / flat areas (the "pusty pokój" problem).
# Usage (inside Blender, after the film .blend is open):  blender -b film.blend -P qc_empty.py -- OUTDIR [max_flat=0.28]
# For every camera marker it renders the middle frame of the shot small (Eevee, 4 samples, 480x854), splits it into a 12x21 grid
# and counts tiles that are FLAT (almost no texture/edges and no objects). Writes qc_empty.json + contact sheet PNGs, exit code 3 if any shot fails.
import bpy, sys, os, json
import numpy as np
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.path.dirname(bpy.data.filepath), 'qc')
MAXF = float(argv[1]) if len(argv) > 1 else .28
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
try: sc.eevee.taa_render_samples = 8
except Exception: pass
r.image_settings.file_format = 'PNG'
mk = sorted([m for m in sc.timeline_markers if m.camera], key=lambda m: m.frame)
ends = [m.frame for m in mk[1:]] + [sc.frame_end]
rep = []; bad = 0
for i, m in enumerate(mk):
    f = (m.frame + ends[i]) // 2; sc.frame_set(f); sc.camera = m.camera
    p = os.path.join(OUT, 'qc_%02d_f%04d.png' % (i, f)); r.filepath = p; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p); a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)[:, :, :3]; bpy.data.images.remove(im)
    lum = (a * [.2126, .7152, .0722]).sum(2); lum = lum / max(1e-4, np.percentile(lum, 99))      # exposure-normalised, so dark horror shots are judged fairly
    gx = np.abs(np.diff(lum, axis=1))[:-1, :]; gy = np.abs(np.diff(lum, axis=0))[:, :-1]; g = gx + gy
    H, W = g.shape; ty, tx = 21, 12; flat = 0; tiles = 0
    for yy in range(ty):
        for xx in range(tx):
            t = g[yy * H // ty:(yy + 1) * H // ty, xx * W // tx:(xx + 1) * W // tx]; tl = lum[yy * H // ty:(yy + 1) * H // ty, xx * W // tx:(xx + 1) * W // tx]
            tiles += 1
            if (t > .035).mean() < .04 and tl.std() < .05 and tl.mean() > .03: flat += 1      # pure black (deliberate shadow) does not count as empty
    fr = flat / tiles; ok = fr <= MAXF; bad += (not ok)
    rep.append(dict(shot=i, frame=f, camera=m.camera.name, flat=round(fr, 3), ok=ok)); print('QC shot %d f%d flat %.0f%% %s' % (i, f, fr * 100, 'OK' if ok else 'EMPTY -> dress more'))
json.dump(rep, open(os.path.join(OUT, 'qc_empty.json'), 'w'), indent=1)
print('QC EMPTY: %d/%d shots fail (max flat %.0f%%)' % (bad, len(rep), MAXF * 100))
if bad: sys.exit(3)
