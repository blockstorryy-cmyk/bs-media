# MEMORY DIAGNOSIS for one .blend (safe: a watchdog stops Blender at MEM_LIMIT_GB, default 10).
#   blender -b X.blend -P memdiag.py -- [report|render] [simplify] [nomat] [notex]
# report : static inventory (no render): polys incl. subdivision RENDER levels, modifiers, geometry nodes, particles,
#          instancing, volumes, curves, materials/shader count, images (float!), then RAM after load + after evaluation
# render : + renders ONE frame at 25 % size, printing RAM every 0.5 GB. Variants isolate the cause:
#          simplify = subdivision/particles/volumes capped (geometry suspect), nomat = one plain material for everything
#          (shader compilation suspect), notex = all image textures muted (texture suspect)
import bpy, os, sys, collections, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memwatch as MW
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['report']
LIMIT = float(os.environ.get('MEM_LIMIT_GB', 10))
OUTF = os.environ.get('MEMDIAG_OUT') or os.path.join(os.path.dirname(bpy.data.filepath), 'memdiag_%s.txt' % '_'.join(a))
F = open(OUTF, 'w', encoding='utf-8')
def log(*x):
    s = ' '.join(map(str, x)); print(s, flush=True); F.write(s + '\n'); F.flush()
MW.start(LIMIT, log, every=.5)
MW.stage('after load', log)
sc = bpy.context.scene; r = sc.render
if os.environ.get('CULL_JSON'):                            # diagnose exactly one render group (what run_cull loads)
    import json, cull; cull.apply(sc, json.load(open(os.environ['CULL_JSON']))['groups'][int(os.environ.get('CULL_GROUP', 0))])
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
log('file', bpy.data.filepath, '| frames', sc.frame_start, sc.frame_end, '| engine', r.engine, '| res', r.resolution_x, r.resolution_y)
log('counts: objects %d meshes %d materials %d node_groups %d images %d curves %d volumes %d particles %d libraries %d actions %d'
    % tuple(len(x) for x in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.node_groups, bpy.data.images, bpy.data.curves,
                             bpy.data.volumes, bpy.data.particles, bpy.data.libraries, bpy.data.actions)))
# ---- geometry estimate with RENDER settings
rows = []; mods = collections.Counter(); gn = collections.Counter(); users = collections.Counter()
for ob in sc.objects:
    if ob.type == 'MESH': users[ob.data.name] += 1
for ob in sc.objects:
    est, note = 0, []
    if ob.type == 'MESH':
        est = len(ob.data.polygons)
        for m in ob.modifiers:
            if not m.show_render: continue
            mods[m.type] += 1
            if m.type in ('SUBSURF', 'MULTIRES'):
                lv = m.render_levels; est *= 4 ** lv; note.append('%s render_levels=%d (viewport %d)' % (m.type, lv, getattr(m, 'levels', getattr(m, 'sculpt_levels', 0))))
            elif m.type == 'ARRAY': est *= max(1, m.count if m.fit_type == 'FIXED_COUNT' else 4); note.append('ARRAY')
            elif m.type == 'NODES' and m.node_group:
                gn[m.node_group.name] += 1; kinds = {n.bl_idname for n in m.node_group.nodes}
                if 'GeometryNodeRealizeInstances' in kinds: note.append('GN %s REALIZES instances' % m.node_group.name)
                else: note.append('GN %s' % m.node_group.name)
            elif m.type in ('REMESH', 'SOLIDIFY', 'BEVEL', 'SCREW', 'DISPLACE', 'OCEAN', 'WELD', 'BOOLEAN'): note.append(m.type)
        for ps in ob.particle_systems:
            st = ps.settings; n = st.count * (st.rendered_child_count if st.child_type != 'NONE' else 1)
            note.append('PARTICLES %s render=%d (%s)' % (st.name, n, st.type)); est += n * (10 if st.type == 'HAIR' else 1)
    elif ob.type in ('CURVE', 'FONT', 'SURFACE'):
        cu = ob.data; note.append('%s render_res_u=%s bevel=%s extrude=%s' % (ob.type, getattr(cu, 'render_resolution_u', '?'), getattr(cu, 'bevel_depth', 0), getattr(cu, 'extrude', 0)))
    elif ob.type == 'VOLUME': note.append('VOLUME %s' % ob.data.filepath)
    if ob.instance_type == 'COLLECTION' and ob.instance_collection: note.append('instances collection %s (%d objs)' % (ob.instance_collection.name, len(ob.instance_collection.all_objects)))
    rows.append((est, ob.name, ob.type, ob.data.name if ob.data else '', users.get(ob.data.name, 0) if ob.type == 'MESH' else 0, note))
rows.sort(reverse=True)
tot = sum(x[0] for x in rows)
log('\nESTIMATED RENDER POLYS total %.2f M (per-object counts, shared meshes counted per object)' % (tot / 1e6))
log('top 40 objects:')
for est, n, t, d, u, note in rows[:40]: log('  %9.0fk  %-32s %-6s data=%s (x%d)  %s' % (est / 1e3, n[:32], t, d[:24], u, '; '.join(note)))
log('modifiers (render on):', dict(mods.most_common()))
log('geometry-node groups in use:', dict(gn.most_common(15)))
subs = [x for x in rows if any('SUBSURF' in s or 'MULTIRES' in s for s in x[5])]
log('objects with subdivision at render: %d, their est. polys %.2f M' % (len(subs), sum(x[0] for x in subs) / 1e6))
# ---- materials / shaders
mat_used = {s.material for ob in sc.objects for s in getattr(ob, 'material_slots', []) if s.material}
log('\nmaterials used in scene: %d (Eevee compiles one shader each; heavy node trees cost GPU-driver RAM)' % len(mat_used))
big = sorted(((len(m.node_tree.nodes), m.name) for m in mat_used if m.use_nodes), reverse=True)[:10]
log('largest node trees:', big)
vol_mats = [m.name for m in mat_used if m.use_nodes and any(l.to_socket.name == 'Volume' for l in m.node_tree.links)]
log('materials with VOLUME output:', len(vol_mats), vol_mats[:10])
# ---- images (no pixel decode)
ext = collections.Counter(os.path.splitext(i.filepath)[1].lower() for i in bpy.data.images if i.source == 'FILE')
log('\nimages by type:', dict(ext), '| packed:', sum(1 for i in bpy.data.images if i.packed_file), '| loaded now:', sum(1 for i in bpy.data.images if i.has_data))
# ---- evaluation (viewport settings, same as Blender does before render)
MW.stage('depsgraph evaluate', log)
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
ev = 0
for inst in dg.object_instances:
    o = inst.object
    if o.type == 'MESH':
        try: ev += len(o.data.polygons)
        except Exception: pass
MW.stage('after evaluate', log); log('evaluated polys incl. instances (viewport levels): %.2f M' % (ev / 1e6))
if 'render' in a:
    if 'simplify' in a:
        r.use_simplify = True; r.simplify_subdivision_render = 0; r.simplify_child_particles_render = 0.0; r.simplify_volumes = 0.0; log('variant: SIMPLIFY (no subdiv/particles/volumes)')
    if 'nomat' in a:
        m = bpy.data.materials.new('MEMDIAG_GREY'); bpy.context.view_layer.material_override = m; log('variant: NOMAT (1 material for everything)')
    if 'notex' in a:
        n = 0
        for mt in bpy.data.materials:
            if mt.use_nodes:
                for nd in mt.node_tree.nodes:
                    if nd.bl_idname == 'ShaderNodeTexImage': nd.mute = True; n += 1
        log('variant: NOTEX (%d image nodes muted)' % n)
    r.resolution_percentage = 25; sc.eevee.taa_render_samples = 1; r.use_motion_blur = False
    sc.frame_set(sc.frame_start + 10); r.filepath = os.path.join(os.path.dirname(bpy.data.filepath), 'memdiag_frame.png')
    MW.stage('render 1 frame', log); t = time.time()
    bpy.ops.render.render(write_still=True)
    MW.stage('after render (%.0f s)' % (time.time() - t), log)
log('PEAK %.2f GB' % MW.STATE['peak']); log('report:', OUTF)
