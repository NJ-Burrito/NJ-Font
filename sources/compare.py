"""python sources/compare.py [fontdir]: shapes the words of the Universal Declaration of Human
Rights (sources/words) with each family and with the fonts it is built from. The same number of
glyphs must come out (a letter in one piece with its dots counts as its parts), and in Sans and Mono the same widths. Exit 1 when not."""
import glob, os, sys
import uharfbuzz as hb
import njfont as n
import onepiece
from fontTools.ttLib import TTFont

DIR = sys.argv[1] if len(sys.argv) > 1 else "fonts"
ARABIC = {"ar", "fa", "ur"}
MORE = {"ar": "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ لَّا أُفُقٌ ضُحًى يٍّ لإ لأ لآ مُؤَقَّتًا".split(), "ur": "ٹھیک ڈاک ڑ ہے".split(), "ckb": "ڕۆژ ێوە ڵ ڤ گەورە چیا ژیان پێ".split()}


def font(path, **loc):
    f = hb.Font(hb.Face(hb.Blob.from_file_path(path))); f.set_variations(loc) if loc else None; return f, f.face.upem


def shape(f, w, lang):
    b = hb.Buffer(); b.add_str(w); b.guess_segment_properties(); b.language = lang; hb.shape(f, b)
    return [i.codepoint for i in b.glyph_infos], sum(p.x_advance for p in b.glyph_positions)


if __name__ == "__main__":
    words = {os.path.basename(p)[:-4]: open(p, encoding="utf8").read().split() for p in glob.glob(os.path.join(n.HERE, "words", "*.txt"))}
    for k, v in MORE.items(): words[k] = words.get(k, []) + v
    faults = 0
    for fam, F in n.FAMILIES.items():
        for italic in (False, True):
            name = f"{DIR}/variable/NJ{fam.replace(' ', '')}{'-Italic' if italic else ''}[wght].ttf"; ours, _ = font(name); tt = TTFont(name); ids = tt.getReverseGlyphMap(); one = {ids[g]: len(p) for g, p in onepiece.parts(tt).items()}; same = total = wide = 0; shown = []
            lw, across, up = F["map"].get(400, (400, 400, 400))
            for lang, ws in words.items():
                arabic = lang in ARABIC or lang == "ckb"
                base, upem = font(os.path.join(n.BASE, F["arabic"] if arabic else F["italic" if italic else "latin"]), **({**F["aloc"], "wght": up} if arabic else {**F["loc"], "wght": lw}))
                k = (F["ascale"] if arabic else F["lscale"]) * 1000 / upem
                for w in ws:
                    a, aw = shape(ours, w, lang); b, bw = shape(base, w, lang); total += 1
                    size = sum(one.get(i, 1) for i in a)
                    if size == len(b) and a.count(0) == b.count(0): same += 1
                    elif len(shown) < 6: shown.append(f"{lang}:{w} {size}/{len(b)}")
                    if fam in ("Sans", "Mono") and abs(aw - bw * k) > 2 + size * 1.5: wide += 1; len(shown) < 6 and shown.append(f"{lang}:{w} width {aw}/{bw * k:.0f}")
            print(f"NJ {fam}{' Italic' if italic else ''}: {same} of {total} words shape as in the bases, {wide} of another width", *shown); faults += total - same + wide
        tags = lambda p: {r.FeatureTag for t in ("GSUB", "GPOS") if t in p for r in p[t].table.FeatureList.FeatureRecord}
        had = tags(TTFont(os.path.join(n.BASE, F["latin"]))) | tags(TTFont(os.path.join(n.BASE, F["arabic"]))); has = tags(TTFont(f"{DIR}/variable/NJ{fam.replace(' ', '')}[wght].ttf"))
        print("   features left out:", " ".join(sorted(had - has)) or "none")
    print("PASS" if not faults else f"FAIL {faults}"); sys.exit(bool(faults))
