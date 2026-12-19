# World detail: fills empty grass / ground with plants, flowers, clover and pebbles (geometry nodes, instanced = cheap).
#   scatter.fill(sc)                  -> every mesh whose object/material name says grass/lawn/ground/terrain/field/park/garden
#   scatter.fill(sc, objs=[ob], density=40)
# Library assets (Poly Haven plants via assets.py) are used when given: fill(sc, library=[obj, ...]); otherwise
# procedural tufts/flowers/pebbles with real colour variation are generated (no files needed).
# Points never land under faces pointing down, on steep slopes, or inside mesh objects tagged ob['no_scatter'].
import bpy, bmesh, math, random, re
from mathutils import Vector

HINT = re.compile(r'(grass|lawn|ground|terrain|field|meadow|park|garden|yard|hill|soil|dirt|forest_floor)', re.I)


def _mat(name, col, rough=.6, sss=0.0, var=.18):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = rough
    oi = nt.nodes.new('ShaderNodeObjectInfo'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    nt.links.new(oi.outputs['Random'], mx.inputs['Factor'])
    mx.inputs['A'].default_value = tuple(c * (1 - var) for c in col) + (1,); mx.inputs['B'].default_value = tuple(min(1, c * (1 + var)) for c in col) + (1,)
    nt.links.new(mx.outputs['Result'], bs.inputs['Base Color'])
    if sss:
        try: bs.inputs['Subsurface Weight'].default_value = sss
        except Exception: pass
    m['no_upgrade'] = 1; return m


def _blade_tuft(name, blades=9, h=.16, seed=1):
    rnd = random.Random(seed); bm = bmesh.new()
    for i in range(blades):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, .035); hh = h * rnd.uniform(.6, 1.2); lean = rnd.uniform(.15, .5)
        bx, by = r * math.cos(a), r * math.sin(a); dx, dy = math.cos(a + 1.57) * .006, math.sin(a + 1.57) * .006
        tip = Vector((bx + math.cos(a) * lean * hh, by + math.sin(a) * lean * hh, hh))
        mid = Vector((bx + math.cos(a) * lean * hh * .35, by + math.sin(a) * lean * hh * .35, hh * .55))
        v = [bm.verts.new((bx - dx, by - dy, 0)), bm.verts.new((bx + dx, by + dy, 0)),
             bm.verts.new((mid.x + dx * .7, mid.y + dy * .7, mid.z)), bm.verts.new((mid.x - dx * .7, mid.y - dy * .7, mid.z)), bm.verts.new(tip)]
        bm.faces.new((v[0], v[1], v[2], v[3])); bm.faces.new((v[3], v[2], v[4]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me


def _flower(name, col, seed=2):
    bm = bmesh.new(); rnd = random.Random(seed); h = rnd.uniform(.14, .24)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=.004, radius2=.003, depth=h, matrix=__import__('mathutils').Matrix.Translation((0, 0, h / 2)))
    stem_faces = len(bm.faces)
    for k in range(5):
        a = k * 2 * math.pi / 5; c = Vector((0, 0, h))
        p = [c, c + Vector((math.cos(a - .35) * .018, math.sin(a - .35) * .018, .004)), c + Vector((math.cos(a) * .03, math.sin(a) * .03, .008)),
             c + Vector((math.cos(a + .35) * .018, math.sin(a + .35) * .018, .004))]
        bm.faces.new([bm.verts.new(x) for x in p])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(_mat('scatter_stem', (.10, .28, .06), .6, .2)); me.materials.append(_mat('scatter_petal_' + name, col, .45, .3, .12))
    for i, p in enumerate(me.polygons): p.material_index = 0 if i < stem_faces else 1
    return me


def _pebble(name, seed=3):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.03); rnd = random.Random(seed)
    for v in bm.verts: v.co = Vector((v.co.x * rnd.uniform(.8, 1.4), v.co.y * rnd.uniform(.8, 1.3), v.co.z * .55 * rnd.uniform(.8, 1.2)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(_mat('scatter_stone', (.36, .34, .31), .85, 0, .25)); return me


def kit():
    """hidden collection of procedural ground cover (built once per file)"""
    c = bpy.data.collections.get('SCATTER_KIT')
    if c: return c
    c = bpy.data.collections.new('SCATTER_KIT'); bpy.context.scene.collection.children.link(c)
    c.hide_render = True; c.hide_viewport = True
    g = _mat('scatter_grass', (.12, .30, .06), .55, .25, .22); dry = _mat('scatter_grass_dry', (.34, .32, .12), .6, .2, .2)
    items = []
    for i in range(14):                                   # ~80 % grass, a few flowers and stones (random pick is uniform)
        me = _blade_tuft('tuft%d' % i, 9 + (i % 4) * 3, .10 + .025 * (i % 5), seed=i + 10); me.materials.append(dry if i % 7 == 6 else g); items.append(me)
    for i, col in enumerate(((.95, .92, .85), (.95, .78, .12))): items.append(_flower('flower%d' % i, col, seed=i + 20))
    items.append(_pebble('pebble0', seed=30))
    for me in items:
        ob = bpy.data.objects.new('kit_' + me.name, me); c.objects.link(ob)
    return c


def rv(ng, dt, mn, mx):
    """Random Value node output (works with 4.x static and 5.x dynamic socket layouts)"""
    n = ng.nodes.new('FunctionNodeRandomValue'); n.data_type = dt
    ins = [x for x in n.inputs if x.enabled and x.name in ('Min', 'Max')]
    ins[0].default_value = mn; ins[1].default_value = mx
    return [x for x in n.outputs if x.enabled][0]


def _gn(name, coll, density, seed, target, max_slope=.75, scale=(.7, 1.4)):
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes.new; L = ng.links.new
    gi = N('NodeGroupInput'); go = N('NodeGroupOutput')
    dp = N('GeometryNodeDistributePointsOnFaces'); dp.distribute_method = 'POISSON'
    dp.inputs['Density Max'].default_value = density; dp.inputs['Distance Min'].default_value = .05; dp.inputs['Seed'].default_value = seed
    nrm = N('GeometryNodeInputNormal'); sep = N('ShaderNodeSeparateXYZ'); L(nrm.outputs[0], sep.inputs[0])
    cmp = N('FunctionNodeCompare'); cmp.data_type = 'FLOAT'; cmp.operation = 'GREATER_THAN'; L(sep.outputs['Z'], cmp.inputs[0]); cmp.inputs[1].default_value = max_slope
    tg = N('GeometryNodeObjectInfo'); tg.transform_space = 'RELATIVE'; tg.inputs['Object'].default_value = target   # ground in world space
    L(tg.outputs['Geometry'], dp.inputs['Mesh']); L(cmp.outputs[0], dp.inputs['Selection'])
    ci = N('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = coll; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    iop = N('GeometryNodeInstanceOnPoints'); iop.inputs['Pick Instance'].default_value = True
    L(dp.outputs['Points'], iop.inputs['Points']); L(ci.outputs[0], iop.inputs['Instance'])
    L(rv(ng, 'FLOAT_VECTOR', (-.12, -.12, 0), (.12, .12, 6.283)), iop.inputs['Rotation'])
    L(rv(ng, 'FLOAT', scale[0], scale[1]), iop.inputs['Scale'])
    L(rv(ng, 'INT', 0, 99), iop.inputs['Instance Index'])
    L(iop.outputs[0], go.inputs[0])
    return ng


def targets(sc):
    out = []
    for ob in sc.objects:
        if ob.type != 'MESH' or ob.get('no_scatter') or ob.name.startswith(('kit_', 'SCATTER_')): continue
        names = ob.name + ' ' + ' '.join(s.material.name for s in ob.material_slots if s.material)
        if HINT.search(names) and max(ob.dimensions.x, ob.dimensions.y) > 1.5: out.append(ob)
    return out


def fill(sc=None, objs=None, density=110.0, library=None):
    sc = sc or bpy.context.scene; coll = kit()
    if library:
        lc = bpy.data.collections.get('SCATTER_LIB') or bpy.data.collections.new('SCATTER_LIB')
        if lc.name not in sc.collection.children: sc.collection.children.link(lc)
        lc.hide_render = lc.hide_viewport = True
        for o in library:
            if o.name not in lc.objects: lc.objects.link(o)
        for o in coll.objects:
            if o.name not in lc.objects: lc.objects.link(o)
        coll = lc
    n = 0
    for i, ob in enumerate(objs or targets(sc)):
        if bpy.data.objects.get('SCATTER_' + ob.name): continue
        holder = bpy.data.objects.new('SCATTER_' + ob.name, bpy.data.meshes.new('SCATTER_' + ob.name)); sc.collection.objects.link(holder)
        holder['no_scatter'] = 1                              # identity transform: instances keep real size, density is per m2
        md = holder.modifiers.new('TURBO_SCATTER', 'NODES'); md.node_group = _gn('TURBO_SCATTER_%s' % ob.name, coll, density, 7 + i, ob); n += 1
    print('quality.scatter: ground cover on %d objects' % n); return n
