"""python sources/check.py [fontdir]: the gate. Exit 1 when anything fails. Whether words still shape as in the bases: compare.py."""
import glob, io, os, re, sys
from concurrent.futures import ProcessPoolExecutor
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
import uharfbuzz as hb

DIR = sys.argv[1] if len(sys.argv) > 1 else "fonts"
FORBIDDEN = os.environ.get("NJ_FORBIDDEN", "")  # a folder of fonts this family must share nothing with
NEED = {
    "Arabic": [*range(0x621, 0x63B), *range(0x640, 0x653), *range(0x660, 0x66A), 0x60C, 0x61B, 0x61F, 0x670, 0x671],
    "Persian": [0x67E, 0x686, 0x698, 0x6A9, 0x6AF, 0x6CC, *range(0x6F0, 0x6FA)],
    "Urdu": [0x679, 0x688, 0x691, 0x6BA, 0x6BE, 0x6C1, 0x6D2, 0x6D4],
    "Kurdish": [0x695, 0x6B5, 0x6C6, 0x6CE, 0x6D5],
    "Latin": [*range(0x20, 0x7F), *(c for c in range(0xA1, 0x180) if c not in (0xAD, 0x149, 0x17F, 0x13F, 0x140, 0x132, 0x133, 0x138))],
    "Vietnamese": range(0x1EA0, 0x1EFA), "Cyrillic": range(0x410, 0x450), "Greek": [c for c in range(0x391, 0x3CA) if c != 0x3A2],
    "Signs": [0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x20AC, 0x2190, 0x2191, 0x2192, 0x2193, 0x2212, 0xD7, 0xF7, 0x2264, 0x2265, 0x2260],
}
WORDS = ["بيت", "نحن", "ههه", "سسس", "ععع", "ككك", "للا", "لإ", "يجيء", "ممم", "پچژگ", "ٹڈڑے", "ڕۆژێڵ", "ثُمَّ", "الله", "قَالَ"]


def outline(f, g):
    p = DecomposingRecordingPen(f.getGlyphSet()); f.getGlyphSet()[g].draw(p); return tuple((o, a) for o, a in p.value)


def check(path):
    bad, f = [], TTFont(path); cm = f.getBestCmap(); n = f["name"]
    text = " ".join(str(r) for r in n.names)
    if re.search("thmanyah|ثمانية", text, re.I): bad.append("names Thmanyah")
    if re.search(r"\b(Source|Plex|Cascadia)\b", " ".join(str(n.getName(i, 3, 1, 0x409) or "") for i in (1, 2, 4, 6, 16))): bad.append("reserved name in the family name")
    if f["OS/2"].fsType: bad.append("embedding is restricted")
    if "Open Font License" not in (n.getDebugName(13) or ""): bad.append("no licence")
    if f["head"].unitsPerEm != 1000: bad.append("units")
    for k, v in NEED.items():
        miss = [f"U+{c:04X}" for c in v if c not in cm]
        if miss: bad.append(f"{k} lacks {' '.join(miss[:12])}{' ...' if len(miss) > 12 else ''}")
    data = open(path, "rb").read(); face = hb.Face(data); font = hb.Font(face)
    for w in WORDS:
        b = hb.Buffer(); b.add_str(w); b.guess_segment_properties(); hb.shape(font, b)
        if any(i.codepoint == 0 for i in b.glyph_infos): bad.append(f"does not shape {w}")
    # Joined letters must be other glyphs than the lone ones, and tashkeel must sit off the origin.
    alone = lambda t: [i.codepoint for i in shape(font, t)[0]]
    if alone("ههه")[1] in alone("ه"): bad.append("letters do not join")
    if not any(p.x_offset or p.y_offset for p in shape(font, "ثُمَّ")[1]): bad.append("tashkeel is not placed")
    # An accent must not lend its width to the letter, and accented letters are as wide as plain ones.
    if any(c.flags & 0x0200 for g in f.getGlyphOrder() if f["glyf"][g].isComposite() for c in f["glyf"][g].components): bad.append("a part sets the width of a letter")
    for a, b in ("ọo", "ệe", "ẳa", "ợơ", "ộo", "éè", "üu", "ñn"):
        if abs(f["hmtx"][cm[ord(a)]][0] - f["hmtx"][cm[ord(b)]][0]) > 12: bad.append(f"{a} is not as wide as {b}")
    if "Mono" in path:
        odd = {f["hmtx"][g][0] for u, g in cm.items() if f["hmtx"][g][0] and not (0x2000 <= u <= 0x200F or 0xFDF0 <= u <= 0xFDFF)}
        if len(odd) > 1: bad.append(f"advances differ: {sorted(odd)[:8]}")
    return path, bad, {hash(outline(f, g)) for g in set(cm.values()) if len(outline(f, g)) > 8} if "-Regular" in path or "Medium" in path else set()


def shape(font, t):
    b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(font, b); return b.glyph_infos, b.glyph_positions


def prints(path):
    f = TTFont(path); return {hash(outline(f, g)) for g in set(f.getBestCmap().values()) if len(outline(f, g)) > 8}


if __name__ == "__main__":
    os.environ.setdefault("PYTHONHASHSEED", "0")
    files = sorted(glob.glob(f"{DIR}/ttf/*.ttf") + glob.glob(f"{DIR}/variable/*.ttf")); fails = 0
    if [x for x in glob.glob("**/*", recursive=True) if "thmanyah" in x.lower()]: print("FAIL a Thmanyah file is in the project"); fails += 1
    with ProcessPoolExecutor(6) as x:
        ours = set()
        for p, bad, seen in x.map(check, files):
            ours |= seen; fails += len(bad)
            if bad: print("FAIL", os.path.basename(p), "|", "; ".join(bad))
        if FORBIDDEN:
            theirs = set().union(*x.map(prints, glob.glob(f"{FORBIDDEN}/**/*.otf", recursive=True) + glob.glob(f"{FORBIDDEN}/**/*.ttf", recursive=True)))
            same = len(ours & theirs); print(f"outlines shared with the forbidden fonts: {same} of {len(ours)}"); fails += same
    singles = len(glob.glob(f"{DIR}/ttf/*.ttf")); variable = len(glob.glob(f"{DIR}/variable/*.ttf"))
    if (singles, variable) != (46, 8): print(f"FAIL {singles} single and {variable} variable fonts, not 46 and 8"); fails += 1
    print(f"{'PASS' if files and not fails else 'FAIL'}: {len(files)} fonts, {fails} faults"); sys.exit(bool(fails or not files))
