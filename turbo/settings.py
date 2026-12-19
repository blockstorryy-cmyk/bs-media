# TURBO v7 render settings for the BLOCK STORY engine (Blender 5.3, Eevee).
#   import turbo.settings as TS; TS.apply(bpy.context.scene, 'turbo')
# Where the old render time went (filmlook + render_square): 2560x2560 square, 12 TAA samples, volumetric froxels at
# tile 2 (16x the default count), 64 volume samples, 3 shadow rays x 12 steps, every one of them paid again on every
# TAA sample, plus a slow x264 pass at the end. The presets below keep the look (AgX grade, bloom, fog shafts,
# soft shadows) and buy it back with: screen-space ray tracing at half resolution + denoise (real reflections, cheap),
# Fast GI, fewer but denoised samples, coarser fog froxels (fog is soft anyway), and a 75 % render that is upscaled
# with Lanczos + contrast-adaptive sharpening (the delivered shorts are 1080x1920 on most phones).
# bench.py measures every preset on the real film against the 'reference' preset (SSIM) and picks the fastest one
# that still looks the same; its choice is written to turbo.json and used by run_turbo.py / RENDER_DAY.
import bpy

PRESETS = {
    #            render %, TAA, vol tile, vol samp, shadow rays, shadow steps, RT res, GI res, motion-blur
    'reference': dict(pct=100, taa=12, vtile='2', vsamp=64, srays=3, ssteps=12, rt='1', gi='1', mblur=True, rt_on=True),
    'quality':   dict(pct=100, taa=10, vtile='4', vsamp=48, srays=2, ssteps=10, rt='2', gi='2', mblur=True, rt_on=True),
    'fast100':   dict(pct=100, taa=8,  vtile='4', vsamp=32, srays=2, ssteps=8,  rt='2', gi='2', mblur=True, rt_on=True),
    'lean100':   dict(pct=100, taa=6,  vtile='8', vsamp=32, srays=1, ssteps=6,  rt='2', gi='2', mblur=True, rt_on=True),
    'balanced':  dict(pct=85,  taa=8,  vtile='4', vsamp=32, srays=2, ssteps=8,  rt='2', gi='2', mblur=True, rt_on=True),
    'turbo':     dict(pct=75,  taa=8,  vtile='4', vsamp=32, srays=2, ssteps=8,  rt='2', gi='2', mblur=True, rt_on=True),
    'ultra_fast':dict(pct=67,  taa=6,  vtile='8', vsamp=24, srays=1, ssteps=6,  rt='2', gi='4', mblur=True, rt_on=True),
    'preview':   dict(pct=40,  taa=3,  vtile='8', vsamp=16, srays=1, ssteps=4,  rt='4', gi='4', mblur=False, rt_on=False),
}


def _set(o, a, v):
    try: setattr(o, a, v); return True
    except Exception as e: print('turbo: skip', a, e); return False


def apply(sc=None, preset='turbo', **over):
    """apply a speed preset on top of whatever look the film already set (grade/compositor untouched)."""
    sc = sc or bpy.context.scene; P = dict(PRESETS[preset]); P.update(over)
    for k in ('vtile', 'rt', 'gi'): P[k] = str(P[k])          # enum values (bench / --set may pass numbers)
    r = sc.render; ee = sc.eevee; rt = ee.ray_tracing_options
    _set(r, 'engine', 'BLENDER_EEVEE')
    _set(r, 'resolution_percentage', int(P['pct']))
    _set(r, 'use_persistent_data', True)            # keep scene + shaders on the GPU between frames / chunks
    _set(r, 'use_motion_blur', bool(P['mblur'])); _set(ee, 'motion_blur_steps', 1)
    _set(r, 'compositor_device', 'GPU'); _set(r, 'compositor_precision', 'AUTO')
    _set(ee, 'taa_render_samples', int(P['taa'])); _set(ee, 'use_taa_reprojection', True)
    # real ray-traced reflections / GI (screen space, half res, spatial+temporal denoise) - cheap on any RTX
    _set(ee, 'use_raytracing', bool(P['rt_on'])); _set(ee, 'ray_tracing_method', 'SCREEN')
    _set(rt, 'resolution_scale', P['rt']); _set(rt, 'use_denoise', True); _set(rt, 'denoise_spatial', True)
    _set(rt, 'denoise_temporal', True); _set(rt, 'denoise_bilateral', True); _set(rt, 'trace_max_roughness', .5)
    _set(rt, 'screen_trace_quality', .25)
    _set(ee, 'use_fast_gi', True); _set(ee, 'fast_gi_method', 'GLOBAL_ILLUMINATION'); _set(ee, 'fast_gi_resolution', P['gi'])
    _set(ee, 'fast_gi_ray_count', 2); _set(ee, 'fast_gi_step_count', 8)
    _set(ee, 'shadow_ray_count', int(P['srays'])); _set(ee, 'shadow_step_count', int(P['ssteps'])); _set(ee, 'shadow_pool_size', '512')
    _set(ee, 'volumetric_tile_size', P['vtile']); _set(ee, 'volumetric_samples', int(P['vsamp']))
    _set(ee, 'volumetric_ray_depth', 8); _set(ee, 'light_threshold', .02)
    _set(r, 'use_simplify', True); _set(r, 'simplify_subdivision_render', 2)
    try:                                            # compile Eevee shaders in parallel subprocesses (start-up 3-5x faster)
        sy = bpy.context.preferences.system; _set(sy, 'shader_compilation_method', 'SUBPROCESS'); _set(sy, 'gpu_shader_workers', 4)
    except Exception as e: print('turbo: shader workers', e)
    print('turbo: preset %s applied %s' % (preset, P), flush=True)
    return P
