# VIRAL v5 hook-up for the existing Blender engine (core -> anim -> director -> worlds -> emo* -> pg -> <series>.py).
# Two lines in any film script, AFTER the engine import (from pg import * / from wt import *), switch the film to v5:
#     import viral.integrate as VI; VI.enable(mood='night')          # or mood={'square': 'night', 'kitchen': 'interior'}
# What it changes (no edits to the old engine files needed, old films keep building as before without enable()):
#   1. FFilm.autosplit  -> viral.shots.densify: every shot > 2.0 s is cut into coverage variants on word onsets
#      (one=1 no longer blocks the split; use hold=1 for a deliberate long take, e.g. a single continuous stunt).
#   2. FFilm.cameras    -> + viral.look.apply_whips: whip-pan between locations.
#   3. Film.save/preview-> + viral.look.apply: bloom, saturation, grade, lens dispersion; per-location exposure.
#   4. FFilm.finish     -> + viral.look.face_key: per-shot soft key light so faces read even at night.
import sys
from . import shots as SH, look as LK

STATE = dict(on=False, mood='day', report=None)


def _mood_track(film):
    m = STATE['mood']
    if isinstance(m, str): return None, m
    tr = []; last = None
    for x in film.shots:
        mm = m.get(x.get('set', ''), m.get('*', 'day'))
        if mm != last: tr.append((x['t0'], mm)); last = mm
    return tr, (tr[0][1] if tr else 'day')


def enable(mood='day', target=SH.TARGET, maxlen=SH.MAXLEN):
    import director, worlds
    STATE.update(on=True, mood=mood)
    if getattr(worlds.FFilm, '_viral', False): return
    FPS = getattr(director, 'FPS', 24)

    def autosplit(s):
        on = SH.words_from_lines(s.T['lines'])
        for x in s.shots: x.pop('one', None)
        s.shots = SH.densify(s.shots, on, fps=FPS, target=target, maxlen=maxlen)
        STATE['report'] = SH.report(s.shots); print('VIRAL shots', STATE['report'])
    worlds.FFilm.autosplit = autosplit

    cam0 = worlds.FFilm.cameras
    def cameras(s):
        cam0(s); n = LK.apply_whips(s.shots); print('VIRAL whips', n)
    worlds.FFilm.cameras = cameras

    fin0 = worlds.FFilm.finish
    def finish(s):
        fin0(s); m = STATE['mood']
        LK.face_key(s, (lambda x: m) if isinstance(m, str) else (lambda x: m.get(x.get('set', ''), m.get('*', 'day'))))
    worlds.FFilm.finish = finish

    def wrap(fn):
        def w(s, *a, **k):
            r_setup = director.rs.setup
            def setup(*aa, **kk):
                r_setup(*aa, **kk); tr, m0 = _mood_track(s); LK.apply(s.sc, m0)
                if tr and len(tr) > 1: LK.keyframe_mood(s.sc, tr, FPS)
            director.rs.setup = setup
            try: return fn(s, *a, **k)
            finally: director.rs.setup = r_setup
        return w
    # wrap whatever save/preview the loaded engine currently uses (emo.py replaces FFilm.preview with a fast 3-sample one)
    worlds.FFilm.save = wrap(worlds.FFilm.save); worlds.FFilm.preview = wrap(worlds.FFilm.preview)
    worlds.FFilm._viral = True
