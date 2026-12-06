# Blender smoke test: look.apply() builds the compositor, Eevee renders a frame with bloom, apply_whips() swings cameras.
# run: python3 engine/tests/test_look_bpy.py [out.png]
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
from viral import look

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 360; sc.render.resolution_y = 640
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.02, .04, .15, 1)
bpy.ops.mesh.primitive_plane_add(size=20); bpy.ops.mesh.primitive_cube_add(location=(0, 0, 1))
m = bpy.data.materials.new('lamp'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .7, .3, 1); b.inputs['Emission Strength'].default_value = 25
bpy.ops.mesh.primitive_uv_sphere_add(radius=.25, location=(1.2, 0, 2.2)); bpy.context.object.data.materials.append(m)
bpy.ops.object.light_add(type='POINT', location=(1.2, -.5, 2.2)); bpy.context.object.data.energy = 300
cams = []
for i in range(2):
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('cam%d' % i, cd); sc.collection.objects.link(cam); cam.rotation_mode = 'QUATERNION'
    cam.location = (0, -6, 1.6); cam.rotation_quaternion = (cam.location.to_track_quat('Z', 'Y') if False else (math.cos(math.radians(45)), math.sin(math.radians(45)), 0, 0))
    for f in range(1 + i * 10, 11 + i * 10): cam.keyframe_insert('rotation_quaternion', frame=f)
    cams.append(dict(cam=cam, f0=1 + i * 10, f1=10 + i * 10))
cams[0]['whip_out'] = 1; cams[1]['whip_in'] = 1
sc.camera = cams[0]['cam']
look.apply(sc, 'night', samples=4)
n = look.apply_whips(cams)
q_mid = list(cams[0]['cam'].rotation_quaternion); sc.frame_set(10); q_end = list(cams[0]['cam'].rotation_quaternion)
assert n == 1 and q_mid != q_end, (n, q_mid, q_end)
sc.frame_set(5); out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/look_test.png'
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
assert os.path.exists(out)
print('LOOK OK', out, 'compositor nodes:', [nd.bl_idname for nd in sc.compositing_node_group.nodes])
