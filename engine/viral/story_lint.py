#!/usr/bin/env python3
# VIRAL v5 script linter. Run on every script BEFORE spending any voice credits.
#   python3 story_lint.py path/to/xx_scripts.py            (module with STORIES = {key: [(speaker, tag, text), ...]})
# Checks the structure that made the reference go viral (see STYLE_GUIDE.md, part 2): hook in the first line, stakes
# proven early, fast dense lines, a payoff/twist, a cliffhanger, part-2+ recap hook, and enough "sticker" words.
import sys, re, importlib.util, os

WPS = 3.4            # reference narration speed (words per second, measured from captions: ~270 words / 81 s)
STAKE = set('die dies dead death kill killed lose lost gone takes took steal stole stolen never forever last only alone trapped fold folded crushed eaten disappear disappeared vanish vanished fired evicted banned prison cage destroy destroyed wipe erase deadline seconds minutes hours days'.split())
TWIST = set('but then until except instead actually realized truth secret already real wasn\'t never'.split())


def load(p):
    spec = importlib.util.spec_from_file_location('scripts_mod', p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def words(t): return re.findall(r"[A-Za-z0-9$'\-]+", t)


def sticker_candidates(text):
    c = re.findall(r"\$?\d[\d,.:]*\s?(?:%|percent|days?|weeks?|hours?|minutes?|seconds?|million|thousand|dollars?)?", text)
    c += re.findall(r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|twelve|fifty|hundred|thousand|million|billion)\b(?:\s(?:hundred|thousand|million|billion|percent|dollars?|days?|weeks?|years?|hours?|minutes?|seconds?|kilometers?))*", text.lower())
    c += [w for w in words(text) if w.isupper() and len(w) > 2]
    c += re.findall(r'"([^"]{3,24})"', text)
    return c


def lint(key, lines, idx):
    out = []; W = [len(words(t)) for _, _, t in lines]; tot = sum(W); dur = tot / WPS
    f = lambda lvl, msg: out.append((lvl, msg))
    hook = lines[1][2] if idx > 0 and len(lines) > 1 and W[0] <= 30 and re.search(r'last time|previously', lines[0][2].lower()) else lines[0][2]
    s1 = re.split(r'(?<=[.!?])\s', hook.strip())[0]
    if len(words(s1)) > 12: f('FAIL', 'first sentence of the hook has %d words - it must land in <= 3.5 s (<= 12 words): "%s"' % (len(words(s1)), s1))
    early = ' '.join(t for _, _, t in lines[:max(2, len(lines) // 5)]).lower()
    if not (set(words(early)) & STAKE): f('WARN', 'no stake/danger word in the first 20 %% - show what can be LOST early (reference: man folded into a paper crane at 0:20)')
    long_ = [i for i, n in enumerate(W) if n > 24]
    if long_: f('WARN', 'lines %s are longer than 24 words - split them (one image per sentence)' % long_)
    last = lines[-1][2].lower()
    if not (last.rstrip().endswith('?') or re.search(r'\bpart\b|\bnext\b|\bcomes back\b|\bthis time\b|\bto be continued\b', last)):
        f('FAIL', 'last line is not a cliffhanger/vow (reference: "next sunday it comes back - and this time...")')
    if idx > 0 and not re.search(r'last time|previously|yesterday|before|so far', lines[0][2].lower()):
        f('WARN', 'part %d: line 0 should be a very short recap/foreshadow hook' % (idx + 1))
    body = ' '.join(t for _, _, t in lines[len(lines) * 3 // 5:]).lower()
    if not (set(words(body)) & TWIST): f('WARN', 'no turn/twist marker in the last 40 % (but/until/instead/already/truth...)')
    st = sum(len(sticker_candidates(t)) for _, _, t in lines); need = int(dur / 6)
    if st < need: f('WARN', 'only %d automatic sticker words (numbers, CAPS, "quotes") for ~%.0f s - plan >= %d callouts by hand (1 every 3-5 s)' % (st, dur, need))
    spk = {s for s, _, _ in lines}
    f('INFO', '%d lines, %d words, ~%.0f s at %.1f w/s, %d speakers, %d sticker words' % (len(lines), tot, dur, WPS, len(spk), st))
    return out


if __name__ == '__main__':
    m = load(sys.argv[1]); bad = 0
    for i, (k, L) in enumerate(m.STORIES.items()):
        print('==', k)
        for lvl, msg in lint(k, L, i):
            print('  %-4s %s' % (lvl, msg)); bad += lvl == 'FAIL'
    print('RESULT:', 'FAIL' if bad else 'OK'); sys.exit(1 if bad else 0)
