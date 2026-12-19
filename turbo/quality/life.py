# Secondary motion so nothing in frame is dead-still (all procedural, 0 credits, no simulation caches):
#   handheld(sc)  - subtle filmic camera breathing on every camera (skips cameras tagged cam['locked'])
#   sway(sc)      - wind sway on trees / plants / grass / curtains / flags (pivot at the object's base)
#   flicker(sc)   - fire, candles, torches, neon and broken lamps flicker (energy noise)
#   dust(sc)      - floating dust motes that catch the light (geometry nodes, time-driven, deterministic per frame)
import bpy, re, random

def _fcs(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    try: return [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    except Exception: return list(getattr(ad.action, 'fcurves', []))


def _noise_on(idb, path, idx, strength, scale, phase=None):
    fc = next((f for f in _fcs(idb) if f.data_path == path and f.array_index == idx), None)
    if fc is None:
        v = getattr(idb, path)[idx] if idx >= 0 else getattr(idb, path)
        idb.keyframe_insert(path, index=idx, frame=bpy.context.scene.frame_start)
        fc = next((f for f in _fcs(idb) if f.data_path == path and f.array_index == idx), None)
        if fc is None: return False
    if any(m.type == 'NOISE' for m in fc.modifiers): return False
    m = fc.modifiers.new('NOISE'); m.strength = strength; m.scale = scale; m.phase = phase if phase is not None else random.uniform(0, 500)
    m.blend_in = 0; return True


def handheld(sc=None, amount=1.0):
    sc = sc or bpy.context.scene; n = 0
    for ob in sc.objects:
        if ob.type != 'CAMERA' or ob.get('locked'): continue
        for i in range(3): _noise_on(ob, 'location', i, .010 * amount, 70)
        if ob.rotation_mode == 'QUATERNION':
            for i in (1, 2, 3): _noise_on(ob, 'rotation_quaternion', i, .0012 * amount, 55)
        else:
            for i in (0, 1, 2): _noise_on(ob, 'rotation_euler', i, .0025 * amount, 55)
        n += 1
    print('quality.life: handheld on %d cameras' % n); return n


SWAY = re.compile(r'(tree|plant|bush|shrub|fern|palm|grass|reed|flower|leaf|leaves|ivy|vine|curtain|flag|banner|cloth_hang|hedge)', re.I)


def sway(sc=None, amount=1.0):
    sc = sc or bpy.context.scene; n = 0
    for ob in sc.objects:
        if ob.parent is not None and SWAY.search(ob.parent.name): continue          # move the root, not each part
        if ob.type not in ('MESH', 'EMPTY') or not SWAY.search(ob.name) or ob.get('no_sway') or ob.name.startswith(('kit_', 'SCATTER_', 'TURBO_')): continue
        if ob.type == 'MESH' and (max(ob.dimensions) > 12 or bpy.data.objects.get('SCATTER_' + ob.name) is not None): continue   # ground, not a plant
        big = max(ob.dimensions) > 3 if ob.type == 'MESH' else True
        k = (.012 if big else .035) * amount
        _noise_on(ob, 'rotation_euler', 0, k, 90 if big else 45); _noise_on(ob, 'rotation_euler', 1, k, 95 if big else 50); n += 1
    print('quality.life: wind sway on %d objects' % n); return n


FLICK = re.compile(r'(fire|flame|candle|torch|campfire|fireplace|lantern|neon|flicker|broken)', re.I)


def flicker(sc=None):
    sc = sc or bpy.context.scene; n = 0
    for ob in sc.objects:
        if ob.type == 'LIGHT' and (FLICK.search(ob.name) or FLICK.search(ob.data.name)):
            e = ob.data.energy; fast = 'neon' not in ob.name.lower()
            _noise_on(ob.data, 'energy', -1, e * (.22 if fast else .08), 3 if fast else 12); n += 1
    print('quality.life: flicker on %d lights' % n); return n


def dust(sc=None, center=(0, 0, 1.5), size=(8, 8, 3), count=900, glow=.25):
    """floating dust motes inside a box (put it where the light shafts are). Moves with a noise field over time."""
    sc = sc or bpy.context.scene; rnd = random.Random(5)
    me = bpy.data.meshes.new('dust_pts'); me.from_pydata([(rnd.uniform(-.5, .5) * size[0], rnd.uniform(-.5, .5) * size[1], rnd.uniform(-.5, .5) * size[2]) for _ in range(count)], [], [])
    ob = bpy.data.objects.new('TURBO_DUST', me); sc.collection.objects.link(ob); ob.location = center
    ng = bpy.data.node_groups.new('TURBO_DUST', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes.new; L = ng.links.new; gi = N('NodeGroupInput'); go = N('NodeGroupOutput')
    pos = N('GeometryNodeInputPosition'); t = N('GeometryNodeInputSceneTime')
    add = N('ShaderNodeVectorMath'); add.operation = 'ADD'; L(pos.outputs[0], add.inputs[0])
    cx = N('ShaderNodeCombineXYZ'); L(t.outputs['Seconds'], cx.inputs['Z']); L(cx.outputs[0], add.inputs[1])
    sc_ = N('ShaderNodeVectorMath'); sc_.operation = 'SCALE'; sc_.inputs['Scale'].default_value = .08; L(add.outputs[0], sc_.inputs[0])
    nz = N('ShaderNodeTexNoise'); nz.noise_dimensions = '3D'; nz.inputs['Scale'].default_value = 1.0; L(sc_.outputs[0], nz.inputs['Vector'])
    ctr = N('ShaderNodeVectorMath'); ctr.operation = 'SUBTRACT'; L(nz.outputs['Color'], ctr.inputs[0]); ctr.inputs[1].default_value = (.5, .5, .5)
    amp = N('ShaderNodeVectorMath'); amp.operation = 'SCALE'; amp.inputs['Scale'].default_value = 1.6; L(ctr.outputs[0], amp.inputs[0])
    sp = N('GeometryNodeSetPosition'); L(gi.outputs[0], sp.inputs['Geometry']); L(amp.outputs[0], sp.inputs['Offset'])
    ico = N('GeometryNodeMeshIcoSphere'); ico.inputs['Radius'].default_value = .0035; ico.inputs['Subdivisions'].default_value = 1
    iop = N('GeometryNodeInstanceOnPoints'); L(sp.outputs[0], iop.inputs['Points']); L(ico.outputs['Mesh'], iop.inputs['Instance'])
    from .scatter import rv; L(rv(ng, 'FLOAT', .4, 1.3), iop.inputs['Scale'])
    m = bpy.data.materials.new('dust_mote'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (.9, .85, .75, 1); bs.inputs['Emission Color'].default_value = (1, .92, .8, 1); bs.inputs['Emission Strength'].default_value = glow
    m['no_upgrade'] = 1
    sm = N('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = m; L(iop.outputs[0], sm.inputs['Geometry']); L(sm.outputs[0], go.inputs[0])
    md = ob.modifiers.new('TURBO_DUST', 'NODES'); md.node_group = ng
    print('quality.life: %d dust motes' % count); return ob
