# FAST render: one animation job (Eevee keeps the scene, shaders and textures loaded between frames)
# instead of one render() call per frame (which re-syncs the whole 195 MB scene every frame -> GPU idle 90%).
#   blender -b hr1.blend -P render_fast.py -- full      -> frames\f_####.png, 1440x2560, all frames (resumable)
#   blender -b hr1.blend -P render_fast.py -- preview   -> preview\p_####.png, 720x1280, all frames, 8 samples
import bpy, os, sys
mode = (sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'full')
sc = bpy.context.scene; r = sc.render; here = os.path.dirname(bpy.data.filepath)
full = mode in ('full', 'full1080', 'land1080')
out = os.path.join(here, 'frames_land' if mode == 'land1080' else ('frames' if full else 'preview')); os.makedirs(out, exist_ok=True)
r.resolution_x, r.resolution_y, r.resolution_percentage = (1440, 2560, 100) if mode == 'full' else ((1080, 1920, 100) if mode == 'full1080' else ((1920, 1080, 100) if mode == 'land1080' else (720, 1280, 100)))
sc.eevee.taa_render_samples = 12 if full else 8
r.use_persistent_data = True
try: bpy.context.preferences.system.gl_texture_limit = 'CLAMP_1024'      # 600 library props overflow 8 GB VRAM at 2k -> paging = 5-7 s/frame
except Exception as e: print('texlimit', e)
r.use_overwrite = False; r.use_placeholder = True              # resumable: existing frames are skipped
r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'; r.image_settings.compression = 15
r.filepath = os.path.join(out, ('f_' if full else 'p_') + '####')
sc.frame_step = 1
if mode == 'land1080':           # keep the vertical framing's height (nothing cropped), reveal more of the set left/right
    for cam in bpy.data.cameras: cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 30.0
# cameras: markers already bind cameras, the animation render switches them itself
mk = sorted([m for m in sc.timeline_markers if m.camera], key=lambda m: m.frame)
if mk: sc.camera = mk[0].camera
print('FAST render', mode, sc.frame_start, sc.frame_end, flush=True)
bpy.ops.render.render(animation=True)
print('=== RENDER DONE ===', flush=True)
