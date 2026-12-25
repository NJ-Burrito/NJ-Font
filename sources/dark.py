"""python sources/dark.py [fontdir]: how dark a line of text looks in the serifs, Arabic beside
Latin: ink over the room it takes. The ratio must stay the same through the weights: exit 1 when it drifts
by more than 0.05. Word by word, so that no space and no missing letter is counted."""
import sys
import uharfbuzz as hb
from fontTools.pens.areaPen import AreaPen
from fontTools.ttLib import TTFont

DIR = sys.argv[1] if len(sys.argv) > 1 else "fonts"
AR = "كان الورق أول ما طواه الإنسان ليحفظ فكرته ثم صار الطي لغة زاوية تثنى فتقول عد إلى هنا"
LA = "Paper was the first thing we folded to keep a thought then the fold became a language"


def dark(path, text):
    f, font = TTFont(path), hb.Font(hb.Face(hb.Blob.from_file_path(path))); gs, order, ink, room = f.getGlyphSet(), f.getGlyphOrder(), 0, 0
    for word in text.split():
        b = hb.Buffer(); b.add_str(word); b.guess_segment_properties(); hb.shape(font, b)
        for i, p in zip(b.glyph_infos, b.glyph_positions):
            assert i.codepoint, f"no letter for {word}"
            pen = AreaPen(gs); gs[order[i.codepoint]].draw(pen); ink += abs(pen.value); room += p.x_advance
    return ink / room


bad = 0
for fam, ws in (("SerifText", "Light Regular Medium SemiBold Bold"), ("SerifDisplay", "Regular Medium SemiBold Bold")):
    r = {w: dark(f"{DIR}/ttf/NJ{fam}-{w}.ttf", AR) / dark(f"{DIR}/ttf/NJ{fam}-{w}.ttf", LA) for w in ws.split()}
    drift = max(r.values()) - min(r.values()); bad |= drift > .05
    print("NJ", fam, " ".join(f"{w} {v:.2f}" for w, v in r.items()), f"drift {drift:.2f}")
print("FAIL" if bad else "PASS"); sys.exit(bad)
