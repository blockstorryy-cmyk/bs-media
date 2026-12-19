# BLOCK STORY quality pack v7 - one call upgrades a built film scene (use in film_xx.py before F.save(), or
# render_turbo.py --quality for a quick try). Every step is safe to call twice and can be switched off.
#   from turbo.quality import upgrade_all; upgrade_all(sc, dust_boxes=[((x, y, z), (sx, sy, sz))])
from . import materials, scatter, life


def upgrade_all(sc=None, textures=True, ground=True, handheld=True, sway=True, flicker=True, dust_boxes=(), library=None, density=110.0):
    import bpy
    sc = sc or bpy.context.scene; rep = {}
    if textures: rep['materials'] = materials.upgrade(sc)
    if ground: rep['scatter'] = scatter.fill(sc, density=density, library=library)
    if handheld: rep['handheld'] = life.handheld(sc)
    if sway: rep['sway'] = life.sway(sc)
    if flicker: rep['flicker'] = life.flicker(sc)
    for c, s in dust_boxes: life.dust(sc, c, s)
    return rep
