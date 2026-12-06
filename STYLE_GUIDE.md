# BLOCK STORY – przewodnik stylu i produkcji (silnik VIRAL v5)

Obowiązuje **każdy nowy film i każdą serię** od 6.12.2026. Źródło: analiza klatka po klatce filmu wzorcowego wuka
(12 mln polubień, 81,5 s, pion 720×1280, 30 kl/s) + pomiary ffmpeg. Liczby z pomiarów są w
`engine/reference/reference_qc.json`. Kod silnika: `engine/viral/` (opis w `engine/README.md`).

Zasady projektu nadal obowiązują i mają pierwszeństwo: rezerwa tygodniowego limitu na publikację, jakość wizualna
(zero pustych teł, prawdziwe rekwizyty, zero przenikania), muzyka (In This World = jeden stały motyw, reszta = własna
kompozycja pod temat, lektor wyraźnie głośniej), hook na początku każdego partu 2+, porządek na dysku F.

---

## 1. Co zrobiło z tego filmu wiral (pomiary)

| Cecha | Wzór | Nasz stary silnik | Cel v5 |
|---|---|---|---|
| Długość ujęcia (mediana) | **1,30 s** | ~2,4 s (prawie wszystkie ujęcia `one=1`) | 1,3–1,5 s |
| Najdłuższe ujęcie | 3,7 s (2 z 55 powyżej 3 s) | 4–5 s | ≤ 2,0 s (wyjątek: `hold=1`) |
| Cięć na minutę | ~40 | ~25 | 38–45 |
| Tempo lektora | ~3,3 słowa/s, **zero ciszy > 0,3 s** | 3,0–3,5 | 3,3–3,6, bez dziur |
| Głośność | −14,2 LUFS, zakres (LRA) **3,8 LU** | −14, LRA do 9 | −14, LRA ≤ 7 |
| Muzyka/tło vs lektor | ~10 dB ciszej, lektor w środku | ~12 dB | 10–11 dB + duck 6 dB na słowach |
| Napisy | 1 słowo, małe litery, pop, ~69 % wysokości | 1 słowo, WIELKIE | jak wzór |
| Naklejki (duże kolorowe słowa) | **~19 na 81 s** (co ~4 s) | 3–5 na film | 1 na 3–5 s |
| Jasność (mediana luma ujęć) | 0,45, noc też czytelna | noce za ciemne | ≥ 0,30, twarze zawsze widoczne |

Miniatury wszystkich 55 ujęć wzoru: `/mnt/project-files/engine_v5_ref/wzor_ujecia_55.jpg` (nie w repo – repo jest publiczne).

## 2. Storytelling – szkielet obowiązkowy

Wzór to „zasada świata + kara + osobista stawka + twist o bohaterze + przysięga”. Ten sam mechanizm w każdym gatunku
(horror, drama, przygoda, In This World):

1. **0–3 s HOOK**: pierwsze zdanie ≤ 12 słów, mówi zasadę świata albo szokujący fakt. Na ekranie od razu
   najdziwniejszy/największy obraz filmu (wzór: gigantyczny stwór nad miastem z lotu ptaka).
2. **3–12 s ZASADY**: 2–3 krótkie reguły, każda z obrazem i naklejką (godzina, „HANDMADE”, „STORE-BOUGHT”).
3. **do 20 s DOWÓD KARY**: pokaż, co się dzieje, gdy ktoś złamie zasadę – konkretny człowiek, konkretna kara.
   Widz musi się bać o bohatera, zanim go polubi.
4. **20–35 s OSOBISTA STAWKA**: bliska osoba + rzecz z wadą (wzór: siostra, ptaszek sklejony z 4 kawałków).
   Emocja na twarzy w dużym zbliżeniu (łzy, uśmiech „najlepsza rzecz ever”).
5. **35–55 s ESKALACJA PO KOLEI**: „jeden po drugim” – 3 przykłady, każdy mocniejszy (zaakceptowane, zaakceptowane,
   zmiażdżone). Odliczanie zbliża się do bohatera.
6. **55–62 s POŚWIĘCENIE**: bohater sam wchodzi pod zagrożenie („TAKE ME INSTEAD!”).
7. **62–72 s TWIST**: prawda łączy zagrożenie z przeszłością bohatera (maska = jego rysunek z przedszkola).
8. **ostatnie 8 s KONSEKWENCJA + PRZYSIĘGA**: strata + zapowiedź („next Sunday… this time…”). To jest cliffhanger
   serii i powód, żeby wejść na profil.

Zasady pisania: każde zdanie = jeden obraz; ≤ 24 słowa w linii; konkret zamiast ogólników (liczby, ceny, imiona,
przedmioty); narrator w 1. osobie, czas przeszły, krótko; dialog tylko w kulminacjach (krzyk, prośba, wyrok).
Dramy (np. BUILT BY ME) mają ten sam rytm: co 10–15 s nowa informacja albo zwrot, nigdy dwie linie z rzędu
„gadające głowy” – każda linia ma akcję w kadrze (ktoś biegnie, rzuca, łapie, otwiera, upada).

Przed jakimkolwiek wydaniem kredytów na lektora: `python3 engine/viral/story_lint.py <skrypt>.py` musi dać `OK`.

## 3. Tempo i montaż

- Mediana ujęcia 1,3–1,5 s, max 2,0 s. Silnik sam tnie dłuższe ujęcia na **warianty pokrycia** (zbliżenie
  z dłuższym obiektywem, kontra z drugiej strony, niska żabia perspektywa, detal oczu) – zawsze na początku słowa.
- Każde cięcie zmienia coś wyraźnie: obiektyw ×1,35+ albo kąt 20°+ (zero jump-cutów).
- Zmiana miejsca = **whip-pan** (szybki obrót kamery z rozmyciem ruchu + świst).
- Cięcie „smash” (hit=1) na szokujących słowach: twardo + uderzenie basu.
- Akcja zaczyna się w kadrze od pierwszej klatki ujęcia (bez rozbiegówki), kończy się przed cięciem.

## 4. Kamera – słownik ujęć (proporcje z 55 ujęć wzoru)

| Typ | Udział | Kiedy |
|---|---|---|
| Lot ptaka / dron nad miejscem (szeroki 18–24 mm) | ~10 % | hook, każde nowe miejsce, finał |
| Żabia perspektywa na zagrożenie (szeroki, kamera nisko) | ~15 % | potwór, szef, tłum, każda „moc” |
| Duże zbliżenie twarzy (50–85 mm, płytka ostrość) | ~20 % | każda emocja, każda kwestia dialogu |
| Plan średni z ruchem (orbita/najazd) | ~30 % | narracja, akcje |
| Detal rekwizytu (makro, rozmyte tło) | ~10 % | przedmioty z historii (ptaszek, metka z ceną, chip) |
| Tłum / z góry na tłum | ~10 % | skala, „wszyscy patrzą” |
| POV / przez ramię | ~5 % | strach bohatera |

Kamera **nigdy nie stoi**: najazd, orbita albo dźwig w każdym ujęciu; wstrząs na uderzeniach. Szerokie obiektywy
blisko postaci (dynamiczna perspektywa) zamiast teleobiektywu z daleka.

## 5. Postacie, mimika, aktorstwo

- Twarze 2D-cartoon z dużymi oczami: każda kwestia ma **wyraźnie inną minę** niż poprzednia; łzy, kropla potu,
  błysk w oczach, szeroki uśmiech „cringe”, zgrzytające zęby (wzór robi to na każdym zbliżeniu).
- Zmiana miny dokładnie na słowie, które ją wywołuje; reakcja słuchającego w osobnym ujęciu.
- Ciało gra całe: podskok przy okrzyku, cofnięcie przy strachu, ręce na głowie, opadające ramiona.
- Różnorodność: każda postać inna sylwetka (wzrost, szerokość), fryzura, kolor ubrania z czytelnej palety;
  tłum min. 40–100 osób w scenach zbiorowych, losowane wyglądy, nikt nie stoi jak manekin (idle, rozglądanie).
- Zero przenikania (separate_clips w silniku) i rekwizyty zsynchronizowane z dłonią co do klatki.

## 6. Świat, wygląd, światło

- Kolory nasycone, „zabawkowe”, czyste; noc = głęboki niebieski z ciepłymi lampami, **twarze zawsze czytelne**
  (silnik dodaje miękkie światło na twarz w każdym ujęciu, `look.face_key`).
- Świecące rzeczy świecą naprawdę (bloom w kompozytorze), okna nocą świecą, latarnie mają poświatę.
- Płytka głębia ostrości na zbliżeniach i detalach, rozmycie ruchu na szybkich ruchach.
- Każde tło wypełnione: domy z oświetlonymi oknami, drzewa, girlandy, ławki, autobus w tle; wnętrza z meblami,
  zegarem, plakatami, roślinami. Zero pustej trawy i pustych ścian.
- Nastrój per miejsce: `day`, `interior`, `night`, `horror`, `epic` (ekspozycja, nasycenie, bloom, ton świateł).

## 7. Napisy i naklejki

- Napisy: jedno słowo, małe litery, biały gruby font z ciemną obwódką, pop (55 % → 112 % → 100 % w 0,12 s),
  ~69 % wysokości kadru; słowa-klucze (imiona, rzeczy z historii) na żółto. Czas słów dopasowany do fali głosu.
- Naklejki: 1 na 3–5 s, górna trzecia część kadru, przechylone, wypukłe litery 3D, kolor = znaczenie:
  `danger` czerwony (zagrożenie, zakaz), `good` zielony (udało się), `gold` żółty (liczby, superlatywy),
  `info` biały (czas, miejsce), `sfx` dźwiękonaśladowcze (CRUNCH, FOLD), `shock` drżące (NIE!, TAKE ME INSTEAD!).
  Każda naklejka ma dźwięk (pop / uderzenie / dzwonek).

## 8. Dźwięk i muzyka

- Lektor: ciągły, bez dziur, kompresja 4:1, podbicie obecności ~3 kHz, w środku stereo.
- Muzyka zgodnie z zasadą projektu, 10–11 dB pod lektorem + ściszenie 6 dB, gdy pada słowo; narasta przed twistem
  i w ostatnich sekundach (cliffhanger).
- Efekt na **każdym** cięciu (lekki świst), whip przy zmianie miejsca, uderzenie na smash i czerwonych naklejkach,
  riser 1,6 s do twistu + sub-drop na twist. Wszystko syntezowane lokalnie (0 kredytów).
- Master: −14 LUFS, TP −1 dB, LRA ≤ 7 (dwuprzebiegowy loudnorm). Przy składaniu wideo audio kopiowane, nie
  kodowane drugi raz.

## 9. Kontrola jakości – nic nie wychodzi bez PASS

`python3 engine/viral/qc.py film.mp4 --sheet arkusz.png` (podgląd 720p wystarczy) sprawdza: mediana ujęcia ≤ 1,8 s
(długi film ≤ 2,2 s), najdłuższe ≤ 4 s, −15,5…−12,5 LUFS, LRA ≤ 8, true peak ≤ −0,5, cisza ≤ 0,8 s, zamrożone
klatki ≤ 0,6 s, zero czarnych klatek w środku, max 1 bardzo ciemne ujęcie, mediana jasności ≥ 0,30. Wzór przechodzi.
Arkusz z jedną klatką z każdego ujęcia trzeba obejrzeć: plecy zamiast twarzy, puste tło, przenikanie, zła mina,
rekwizyt w złym miejscu = poprawka przed renderem 1440p.

## 10. Koszt: najlepsza jakość za najmniej kredytów

- Kredyty ElevenLabs tylko na lektora, jedno podejście, dopiero po `story_lint` = OK.
- Bloom, grading, whip-pany, napisy, naklejki, SFX, muzyka = 0 kredytów (lokalnie).
- Render: Eevee 12 próbek, 1440p kwadrat → pion + poziom z jednego renderu; kompozytor działa na GPU po renderze
  (praktycznie bez kosztu). Gęstsze cięcia nie zwiększają czasu renderu (ta sama liczba klatek).
- Podgląd w chmurze 300 px, 3 próbki, jedna klatka na ujęcie – tanio i wystarcza do QC kadrów.
- Rezerwa limitu na publikację ma pierwszeństwo przed produkcją nowych serii.

## 11. Kolejność pracy (każdy film)

1. Scenariusz → `story_lint.py` → poprawki → OK.
2. Lektor (1 podejście) → timeline.
3. Sceny w silniku + w skrypcie filmu: `import viral.integrate as VI; VI.enable(mood={...})` (po importach silnika).
4. Podgląd (`F.preview`) → arkusz → poprawki kadrów.
5. Miks: `viral.captions` (słowa + naklejki), `viral.sound` (efekty cięć/naklejek/twistu + master).
6. Paczka na PC → render 1440p → `qc.py` na gotowym pliku → PASS → publikacja.
