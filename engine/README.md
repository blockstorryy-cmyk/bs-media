# VIRAL v5 – warstwa silnika BLOCK STORY

Dokłada się do istniejącego silnika Blendera (core → anim → director → worlds → emo* → pg/wt → film_xx.py,
źródła w `/mnt/project-files/<seria>/build_src` lub `src/engine`). Stare filmy budują się jak dawniej;
nowe włączają v5 dwiema linijkami. Zasady stylu: `../STYLE_GUIDE.md`.

| Moduł | Co robi | bpy? |
|---|---|---|
| `viral/shots.py` | dzieli ujęcia > 2 s na warianty pokrycia, cięcia na początkach słów, oznacza whip/smash | nie |
| `viral/look.py` | bloom, nasycenie, grading, dyspersja, nastrój/ekspozycja per miejsce, whip-pany, światło na twarz | tak |
| `viral/integrate.py` | podpina powyższe do FFilm (autosplit, cameras, finish, save, preview) | tak |
| `viral/captions.py` | napisy 1 słowo dopasowane do fali głosu + naklejki 3D (ASS) | nie |
| `viral/sound.py` | syntezowane SFX (whip, swish, impact, pop, ding, riser, subdrop), łańcuch lektora, master −14 LUFS | nie |
| `viral/qc.py` | bramka jakości gotowego mp4 + arkusz klatek | nie |
| `viral/story_lint.py` | kontrola struktury scenariusza przed nagraniem lektora | nie |

## Użycie w filmie

```python
import sys; sys.path.insert(0, '/ścieżka/do/bs-media/engine')
from wt import *                                   # albo: from pg import *
import viral.integrate as VI
VI.enable(mood={'garage': 'interior', 'tower': 'night', '*': 'day'})
# ... sety, obsada, B.cams(...) jak dotąd; hold=1 = świadome długie ujęcie, hit=1 = smash cut
F.finish(); F.preview(out); F.save()
```

## Miks (w mixerze serii, zamiast starych caps()/whoosh)

```python
from viral import captions as C, sound as S
words = C.align(T['lines'], voice, 48000)
cos = C.auto_callouts(words, {'million': ('$1,000,000', 'gold'), 'stole': 'danger'}) + [(t0, t1, 'TAKE ME INSTEAD!', 'shock')]
C.write_ass(words, cos, 1440, 2560, 'captions_vertical.ass', yellow={'pixel', 'leo'})
C.write_ass(words, cos, 2560, 1440, 'captions_horizontal.ass', yellow={'pixel', 'leo'})
from viral import shots as SH; SH.mark_transitions(T['shots'])          # whip przy zmianie miejsca
fx = S.render_events(S.cut_events(T['shots']) + S.callout_events(cos) + S.twist_events(t_twist), N)
st = S.master(voice, music, fx + foley, amb); S.export(st, 'audio.flac')
```
(`T['shots']` z audio_events.json niesie `t0` i `set`; `foley` = dotychczasowe efekty z `T['sfx']`.)

## Testy

```bash
python3 engine/tests/test_pipeline.py <własny_klip.mp4> <folder_z_Inter-ExtraBold> /tmp/out.mp4   # bez Blendera
VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json python3 engine/tests/test_look_bpy.py                  # bpy 5.3
python3 engine/viral/qc.py film.mp4 --sheet arkusz.png
```
`tests/film_vtest_example.py` = minimalny film na silniku PERFECT GROOM z włączonym v5 (zweryfikowany: 7 ujęć,
mediana 1,46 s, 2 whip-pany, czytelne twarze w nocy – `reference/v5_engine_test.jpg`).
