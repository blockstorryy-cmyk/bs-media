# TURBO v7 – szybki render + pakiet jakości (BLOCK STORY)

**Cel:** cała seria na dzień (4 shorty po ~2 min + długi film poziomy 8+ min) w 30 min – 2 h zamiast 5–6 h, jednym kliknięciem,
bez utraty jakości (bench sprawdza to SSIM-em na prawdziwym filmie) i z lepszym wyglądem (ray tracing, tekstury, trawa, ruch, grading).

## Instalacja (raz, gdy GPU wolne)
1. Skopiuj cały folder `turbo\` do `F:\BLOCK STORY\_turbo\turbo\` (Python 3 i ffmpeg w PATH – już są).
2. Przeciągnij jeden `.blend` aktualnej serii na `turbo\BENCH_RAZ.bat` → po ~20 min powstaje `turbo\turbo.json`
   (najszybszy preset, który wygląda jak stare ustawienia, liczba równoległych Blenderów, NVENC tak/nie) i wypisuje,
   ile potrwa cały dzień.
3. Gotowe. Od teraz: przeciągnij folder serii na `turbo\RENDER_DAY.bat` (albo `RENDER_DAY.bat "F:\BLOCK STORY\X" --shutdown`).

## Skąd przyspieszenie
| Było | Jest | Zysk |
|---|---|---|
| 2560×2560, 12 próbek TAA | 75 % rozdzielczości + Lanczos + CAS (wyostrzanie) do 1440p; 8 próbek z denoise | ~2,5× |
| mgła: kafel 2, 64 próbki (16× więcej wokseli niż domyślnie) | kafel 4, 32 próbki (mgła i tak jest miękka) | duży przy nocnych/horrorowych scenach |
| cienie 3 promienie × 12 kroków na każdą próbkę | 2 × 8 | ~1,3× |
| 1 Blender (GPU czeka, gdy CPU liczy animację i zapis) | 2–3 Blendery naraz na kawałkach tego samego filmu (bench dobiera liczbę) | 1,2–1,6× |
| kompilacja shaderów w 1 wątku | `SUBPROCESS`, 8 workerów | start 3–5× szybciej |
| x264 `medium` na 1440p | NVENC p7 (karta graficzna), fallback x264 `faster` | kodowanie ~10× szybciej |
| osobny render pion + poziom | jeden kwadratowy render → przycięcie do pionu i do poziomu | do 2× przy nowych seriach |

Do tego **ray tracing Eevee** (prawdziwe odbicia i GI w przestrzeni ekranu, połowa rozdzielczości + odszumianie) – włączony
we wszystkich presetach poza `preview`. Wszystko można wznowić: przerwany render rusza od ostatniego kawałka (96 klatek).

## Pakiet jakości (`turbo\quality`)
W `film_xx.py` nowej serii, tuż przed `F.save()`:
```python
sys.path.insert(0, r'F:\BLOCK STORY\_turbo')
from turbo.quality import upgrade_all
upgrade_all(bpy.context.scene, dust_boxes=[((x, y, 1.5), (6, 6, 3))])   # dust_boxes tylko tam, gdzie są snopy światła
```
- **materiały:** każdy płaski kolor dostaje mikro-detal (zmienność koloru, chropowatości, mikro-wypukłości) dobrany do nazwy
  (drewno, metal, tkanina, beton, kora…); tekstury PBR dostają anty-kafelkowanie (brak powtarzającego się wzoru).
  Skóra, twarze, oczy, ekrany, napisy, szkło i świecące rzeczy są pomijane.
- **świat:** trawa / ziemia / trawnik / park dostaje gęstą trawę z kępkami, kwiatkami i kamykami (geometry nodes, instancje = tanie).
- **ruch:** delikatna „kamera z ręki”, wiatr na drzewach/roślinach/zasłonach/flagach, migotanie ognia/świec/neonów, pyłki w świetle.
- **kolor:** finalne LUT-y filmowe (`film, day, night, horror, epic, warm`) + odszumianie pasm, winieta, ziarno filmowe – w ffmpeg,
  0 kosztu renderu. Napisy są nakładane po gradingu (zostają czyste).

Stare paczki (VANISHED, FRAMED…) renderują się bez zmian wyglądu: `--quality` jest tylko na życzenie.

## Format folderu serii
Klasyczny (jak VANISHED): `pipeline.json`, `<ep>\<ep>.blend`, `<ep>\audio.flac`, `<ep>\captions_vertical.ass`,
`<ep>\captions_horizontal.ass`, `CUTS.json` (film_in / film_out dla długiego filmu). Albo `day.json`:
```json
{"episodes": [{"key": "mw_part1", "blend": "mwa/mwa.blend", "audio": "mwa/audio.flac", "mood": "night",
               "ass_v": "mwa/captions_vertical.ass", "ass_h": "mwa/captions_horizontal.ass", "film_in": 0, "film_out": 121.4,
               "blend_h": "mwa/mwa_land.blend"}],
 "vertical": "1440x2560", "horizontal": "2560x1440", "long_name": "mw_full_16x9.mp4"}
```
`blend_h` tylko gdy poziom ma osobny plik; bez niego poziom jest wycinany z kwadratowego renderu.
Wyniki: `<seria>\FINAL\<ep>.mp4` (pion) i `FINAL\<long_name>` (poziom). Log: `<seria>\_logs\render_day_<data>.log`.
Gdy działa inny render Blendera, RENDER_DAY czeka i startuje sam (`--now` wymusza start).

## Zgodność ze starym studio.py
`python turbo\run_turbo.py render <ep>.blend --compat 2560` zapisuje `render1440\chunk_0000.mp4 + list.txt + ALL_DONE`
(układ render_square.py, 2560²), więc dalsze kroki studio.py działają jak dotąd.

## LOW-MEMORY (zawieszanie PC, 19.12)
Przyczyna: 16-bitowe tekstury PNG (normal/rough z Poly Haven) Blender trzyma jako FLOAT (16 B/piksel). Stary „RAM guard”
(`img.scale`) dodatkowo wczytywał każdą w pełnym rozmiarze i zostawiał ją jako float 1024² (16 MB CPU + float na GPU):
500 tekstur ≈ 18,5 GB → zgadza się z obserwowanymi 19 GB, pełnym VRAM i zamarzniętym PC.
Test tutaj (30 tekstur 4k/16-bit): bez limitu 9,8 GB, stary guard 2,6 GB, **v2 2,0 GB**, obraz identyczny (SSIM 0,999).
Na prawdziwym GPU v2 to ~4 MB RAM + ~4 MB VRAM na teksturę (8-bit, 1024 px).

`turbo\lowmem\render_fast.py` = zamiennik 1:1 dla `F:\BLOCK STORY\_render\render_fast.py` (te same tryby i wyjścia,
render_all.ps1 / START_RENDER.bat działają bez zmian). Pierwszy odcinek zamienia tekstury przez ffmpeg (2–4 min,
cache `F:\BLOCK STORY\_tex_cache`), kolejne biorą je z cache. Ta sama dieta jest w render_turbo / bench.
Na 16 GB RAM TURBO używa 1 Blendera (bench testuje 2–3 tylko z `--try-parallel`).

## Tryb FAST (ok. 10x szybciej) + narzędzia AI na CUDA

FAST=1 w render_all.ps1: Blender renderuje co 2. klatkę w połowie rozdzielczości, potem `lowmem\fast_post.py`:
1. RIFE 4.6 (PyTorch/CUDA) tworzy brakujące klatki pośrednie, tylko w obrębie ujęcia (nigdy przez cięcie),
2. Real-ESRGAN general-x4v3 (PyTorch/CUDA, zachowuje prawdziwe tekstury) skaluje do pełnej rozdzielczości,
3. `qc_fast.py` porównuje każde ujęcie z pełnym renderem kontrolnym; słabe ujęcia renderuje normalnie.

Jednorazowa instalacja: `lowmem\INSTALL_AI_CUDA.bat` (osobny Python 3.12 + torch CUDA w `_turbo\tools\aienv`, ok. 2,5 GB).
Każda klatka AI jest sprawdzana (śmieci/smugi/czerń = odrzucenie). Odrzucone klatki pośrednie -> renderowane normalnie,
odrzucony upscale -> Lanczos+CAS. Bez instalacji FAST dalej działa, tylko wolniej.
Przełączniki: AI_UP=lanczos (bez AI upscale), AI_UP_MODEL=anime (szybszy, gładszy), AI_BACKEND=ncnn (stare Vulkan, na tym PC się wiesza).

## Cały dzień w 2 godziny (4 x 2 min + długi film)

Jeden render kwadratowy daje oba formaty (pion 9:16 i poziom 16:9 to kadry z tego samego obrazu), więc dzień = ok. 11 500 klatek.
2 h = 7200 s, czyli ok. 0,6 s na klatkę łącznie. Z trybem STEP 2 (RIFE robi co drugą klatkę) scena może renderować
maksymalnie ok. 0,75 s na klatkę. Dźwignie:
1. STEP 2 + RIFE (domyślne w RENDER_DAY): ok. 1,7x (ujęcia z deszczem/szybkim ruchem renderują się normalnie).
2. bench.py: najszybszy preset, który wygląda tak samo (SSIM >= 0,97): zwykle 1,3-2x.
3. Lekkie sceny: najważniejsze. Limit dla tego PC: <= 1,5 mln poligonów w kadrze, <= 120 materiałów, <= 150 tekstur.
   Scena typu Babysitter (17,8 mln poligonów, 3 s/klatkę) nie zmieści się w 2 h żadnym ustawieniem bez utraty jakości.
4. Odcinanie niewidocznych obiektów (cull) i dieta tekstur: już działa, chroni RAM.
Przed dniem renderu: przeciągnij folder serii na BUDGET.bat. Pokaże czas każdego odcinka i czy dzień mieści się w 2 h,
a z --auto sam dobierze szybsze presety, które wyglądają tak samo (zapis w day.json).

## Optymalizator "niewidoczny" (OPTIMIZE)
`lowmem\optimize.py` dla każdej grupy ujęć mierzy, jak duży jest każdy obiekt na ekranie. Tylko obiektom, które zawsze
są małe (np. wazon w tle), obniża poziom wygładzania (Subdivision) i liczbę trójkątów (Decimate). Nic nie jest usuwane
ani chowane, postacie i rzeczy blisko kamery są nietknięte. `opt_check.py` renderuje klatki przed i po; optymalizacja
włącza się dla grupy tylko przy zgodności >= 99 % (raport opt_<tryb>.txt z czasami, obraz opt_before_after_<tryb>.png).
RENDER_DAY robi to automatycznie; w render_all.ps1: `$env:OPTIMIZE='1'`.
Poziomy: 2 = geometria + odcięcie światła tam, gdzie dodaje < 3 % (szybsze cienie), 1 = tylko geometria, 0 = wyłączone.
`lowmem\OPTIMIZE_ALL.bat`: rano, raz na wszystkie sceny (czeka, aż karta będzie wolna). Raport `_turbo\OPT_REPORT.txt`
(czas i energia na klatkę przed/po) + obrazy przed/po w `_turbo\opt_pictures\`.
`lowmem\POWER_SAVE.bat` (jako administrator): limit mocy karty 200 W -> 170 W, ok. 15 % mniej prądu na klatkę.
