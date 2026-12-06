import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.environ.get('BS_ENGINE', '/home/user/bs-media/engine'))
from pg import *
import viral.integrate as VI; VI.enable(mood={'orch': 'night', 'ghome': 'interior'})
F = FFilm('vtest'); F.build('orch', 'ghome'); c = F.coll
g = F.add(grace(c)); gp = F.add(grandpa(c))
B = F.B(0, 'orch', 'orchn'); B.p(g, 11.0, -9.3, (12, -8, 2.0), None, 'scared'); B.p(gp, 9.6, -9.8, g, None, 'sad')
B.cams(B.cp((12.9, -10.3, 1.5), (11.2, -9.0, 1.75), lens=34, w=1, one=1), dict(tg=g, rel=False, az=-47, d=2.3, el=3, lens=40, dz=.1, w=1, one=1))
B = F.B(1, 'ghome', 'ghome'); lights_ghome(F, F.ghomeset, B.t0, 'day'); B.p(g, 2.0, -2.15, (4, -.4, 1.4), None, 'happy'); B.p(gp, 4.0, -.4, g, None, 'happy')
B.cams(dict(tg=g, az=20, d=2.2, el=3, lens=40, w=1, one=1))
B = F.B(2, 'orch', 'orchn'); B.p(g, 11.0, -9.3, (12, -8, 2.0), None, 'scared'); B.cams(dict(tg=g, az=-30, d=2.6, el=4, lens=35, w=1, one=1))
F.finish(); F.preview('/tmp/pgt/prev', res=300)
print('SHOTS', [(round(x['t0'],2), round(x['t1'],2), x.get('cutfx'), x.get('lens')) for x in F.shots])
for x in F.shots: F.sc.frame_set(x['f0'] + 2); print('EXP', x.get('set'), round(F.sc.view_settings.exposure, 2))
print('ANIM', F.sc.animation_data and F.sc.animation_data.action)
