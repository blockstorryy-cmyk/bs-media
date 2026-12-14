# FILM look for BLOCK STORY (horror / drama): live-action grade instead of the toy-like VIRAL v5 look.
#   import viral.filmlook as FL; FL.enable(fog=.018)   (after VI.enable)
# - no whip-pans, longer takes (moody, not spammy)
# - AgX + gentle desaturation, teal shadows / warm highlights, soft bloom only on real light sources
# - volumetric haze in the air so moonlight and lamps make visible shafts
# - per-shot grain + vignette are added in the final ffmpeg pass (free, no render cost)
import bpy
from . import look as LK, shots as SH

CFG = dict(world=.3, fog=.018, aniso=.45, sat=.86, lift=(.975, 1.0, 1.035), gain=(1.045, 1.0, .955), bloom=(.9, .22, .6))


def grade(sc, mood=None):
    vs = sc.view_settings; LK._set(vs, 'view_transform', 'AgX'); LK._set(vs, 'look', 'AgX - Medium High Contrast')
    ng = sc.compositing_node_group
    if ng:
        for n in ng.nodes:
            if n.bl_idname == 'CompositorNodeGlare':
                th, st, sz = CFG['bloom']; LK._inp(n, 'Threshold', th); LK._inp(n, 'Strength', st); LK._inp(n, 'Size', sz)
            if n.bl_idname == 'CompositorNodeHueSat': LK._inp(n, 'Saturation', CFG['sat'])
            if n.bl_idname == 'CompositorNodeColorBalance':
                for s in n.inputs:
                    try:
                        if s.identifier == 'Lift Color': s.default_value = (*CFG['lift'], 1)
                        elif s.identifier == 'Gain Color': s.default_value = (*CFG['gain'], 1)
                        elif s.identifier == 'Lift Base': s.default_value = 0.0
                    except Exception as e: print('filmlook', e)
            if n.bl_idname == 'CompositorNodeLensdist': LK._inp(n, 'Dispersion', .004)
    for ld in bpy.data.lights:
        if ld.type == 'POINT' and not ld.get('fog'): ld.volume_factor = 0.0
    ee = sc.eevee
    for ob in sc.objects:                          # kill shadow acne (diagonal cross-hatch on doors/furniture): softer, filtered shadows
        if ob.type == 'LIGHT':
            ld = ob.data
            for a, v in (('shadow_filter_radius', 3.0), ('shadow_resolution_scale', 1.0), ('use_shadow_jitter', True), ('shadow_jitter_overblur', 20.0)):
                try: setattr(ld, a, v)
                except Exception: pass
            if ld.type in ('POINT', 'SPOT') and ld.shadow_soft_size < .12: ld.shadow_soft_size = .12
    for a, v in (('shadow_ray_count', 3), ('shadow_step_count', 12), ('use_shadow_jitter_viewport', True)):
        try: setattr(ee, a, v)
        except Exception: pass
    for a, v in (('use_volumetric_shadows', CFG.get('vshadow', False)), ('volumetric_tile_size', CFG.get('vtile', '2')), ('volumetric_samples', CFG.get('vsamp', 64)), ('volumetric_end', CFG.get('vend', 40.0)), ('volumetric_light_clamp', 6.0)):
        LK._set(ee, a, v)
    w = sc.world
    if w and w.use_nodes and CFG['fog'] > 0:
        nt = w.node_tree; out = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeOutputWorld'][0]
        vol = nt.nodes.get('FILM_FOG') or nt.nodes.new('ShaderNodeVolumePrincipled'); vol.name = 'FILM_FOG'
        vol.inputs['Density'].default_value = CFG['fog']; vol.inputs['Anisotropy'].default_value = CFG['aniso']; vol.inputs['Color'].default_value = (.8, .85, 1.0, 1)
        nt.links.new(vol.outputs[0], out.inputs['Volume'])
        for n in nt.nodes:
            if n.bl_idname == 'ShaderNodeBackground' and not n.get('film_scaled'):
                n.inputs['Strength'].default_value *= CFG['world']; n['film_scaled'] = 1


def enable(**k):
    CFG.update(k)
    LK.apply_whips = lambda shots, *a, **kk: 0
    a0 = LK.apply
    def apply(sc=None, mood='day', samples=None):
        ng = a0(sc, mood, samples); grade(sc or bpy.context.scene, mood); return ng
    LK.apply = apply
    SH.TARGET, SH.MAXLEN = 2.6, 3.6
    LK.KEY['horror'] = (k.get('key', 14), (.70, .80, 1.0))
