# VANISHED long film (STUDIO post step): joins the 8 horizontal finals, cutting the part 2-4 recap hooks
# and every closing "Part N?" teaser (cuts from CUTS.json), then makes the _upload 1080p copy (< 380 MB).
import json, os, subprocess, shutil
SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.dirname(SD); UP = os.path.join(ROOT, '_upload')
FF = shutil.which('ffmpeg') or 'ffmpeg'
ORDER = ['v1_the_empty_seat', 'v2_nobody_saw_her', 'v3_the_red_door', 'v4_the_fake_conductor', 'v5_the_roof', 'v6_the_sleeper_car', 'v7_the_trap', 'v8_the_last_stop']
OUT = os.path.join(SD, 'VANISHED_CALY_FILM_1440p.mp4'); UPC = os.path.join(UP, 'VANISHED_CALY_FILM_1080.mp4')
C = json.load(open(os.path.join(SD, 'CUTS.json')))
H = [os.path.join(SD, k, 'final', k + '_HORIZONTAL_1440p.mp4') for k in ORDER]
if not all(map(os.path.exists, H)): print('long film: waiting for all horizontal finals'); raise SystemExit(0)
if not os.path.exists(OUT):
    ins, fl = [], []
    for i, (k, h) in enumerate(zip(ORDER, H)):
        a, b = C[k]['film_in'], C[k]['film_out']; ins += ['-i', h]
        fl.append('[%d:v]trim=%.3f:%.3f,setpts=PTS-STARTPTS[v%d];[%d:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.08,afade=t=out:st=%.3f:d=0.25[a%d]' % (i, a, b, i, i, a, b, b - a - .25, i))
    fc = ';'.join(fl) + ';' + ''.join('[v%d][a%d]' % (i, i) for i in range(len(ORDER))) + 'concat=n=%d:v=1:a=1[v][a]' % len(ORDER)
    subprocess.run([FF, '-v', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT + '.tmp.mp4'], check=True)
    os.replace(OUT + '.tmp.mp4', OUT)
if not os.path.exists(UPC):
    os.makedirs(UP, exist_ok=True); d = sum(C[k]['film_out'] - C[k]['film_in'] for k in ORDER); v = int(max(800, min(3000, 380 * 8192 / d - 200)))
    subprocess.run([FF, '-v', 'error', '-y', '-i', OUT, '-vf', 'scale=1920:1080', '-c:v', 'libx264', '-preset', 'medium', '-b:v', '%dk' % v, '-maxrate', '%dk' % int(v * 1.3), '-bufsize', '%dk' % (v * 2), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', UPC[:-4] + '.tmp.mp4'], check=True)
    os.replace(UPC[:-4] + '.tmp.mp4', UPC)
print('long film ok')
