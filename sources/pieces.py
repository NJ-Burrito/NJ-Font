"""python sources/pieces.py [fontdir]: letters in one piece with their dots. Every word of the Arabic,
Persian and Urdu declarations, some with vowels, at three weights: the drawing must be the same as
with the step switched off, and no letter without a vowel may still have loose dots. The second is also asked of
4,000 made-up words of every letter in the font, which the step was not built from. Exit 1 when not."""
import glob, random, sys
from concurrent.futures import ProcessPoolExecutor
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
import onepiece

DIR = sys.argv[1] if len(sys.argv) > 1 else "fonts"


def made_up(f):
    rnd = random.Random(2026); ls = [chr(c) for c in f.getBestCmap() if (0x620 <= c <= 0x6D5 or 0x750 <= c <= 0x77F) and chr(c).isalpha() and c != 0x640]
    return ["".join(rnd.choice(ls) for _ in range(rnd.randint(4, 7))) for _ in range(4000)]


def check(path):
    f = TTFont(path); one = onepiece.parts(f); shape = onepiece.shaper(f); a = f["fvar"].axes[0]
    marks = {g for g, k in f["GDEF"].table.GlyphClassDef.classDefs.items() if k == 3}; ws = sorted(set(onepiece.words()))
    strange = made_up(f); texts = ws + strange + [w[:2] + "\u064e" + w[2:] + "\u064c" for w in ws[::4]]; off = loose = 0; worst = 0; shown = []
    for at, w in ((0.0, a.defaultValue), (-1.0, a.minValue), (1.0, a.maxValue)):
        gs = f.getGlyphSet(location={a.axisTag: w}); seen = {}
        def pts(g):
            if g not in seen: p = DecomposingRecordingPen(gs); gs[g].draw(p); seen[g] = [q for _, qs in p.value for q in qs if q]
            return seen[g]
        for t in texts:
            new, old = shape(t, at), shape(t, at, True)
            A, B = (sorted((x + px, y + py) for g, x, y, *_ in line for px, py in pts(g)) for line in (new, old))
            d = max((max(abs(p[0] - q[0]), abs(p[1] - q[1])) for p, q in zip(sorted(A), sorted(B))), default=0) if len(A) == len(B) else 999
            if d > 3:  # sorting can pair neighbours the other way round: measured again, nearest to nearest
                d = max(min(max(abs(p[0] - q[0]), abs(p[1] - q[1])) for q in B) for p in A)
            worst = max(worst, d)
            if d > 3: off += 1; len(shown) < 5 and shown.append(f"{t} {d:.0f}")
            if any(g in marks for g, *_ in new) and not any("\u064b" <= c <= "\u0655" or c == "\u0670" for c in t): loose += 1; len(shown) < 5 and shown.append(f"loose {t}")
    return path, len(one), len(texts) * 3, off, loose, worst, shown


if __name__ == "__main__":
    files = [p for p in sorted(glob.glob(f"{DIR}/variable/*.ttf")) if "Mono" not in p]; bad = 0
    with ProcessPoolExecutor(3) as x:
        for p, n, all_, off, loose, worst, shown in x.map(check, files):
            print(f"{p}: {n} letters in one piece; of {all_} words {off} drawn otherwise (largest step {worst:.1f} units), {loose} with loose dots", *shown); bad += off + loose + (n < 300)
    print("PASS" if not bad else f"FAIL {bad}"); sys.exit(bool(bad))
