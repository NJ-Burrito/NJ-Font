"""Builds the NJ-Font family from openly licensed bases (SIL OFL). See SOURCES.md.

One path for every master and every static weight: take the base at a weight, bring it to one
scale, join Latin and Arabic, give both the family's folded dot, then name it.
"""
import copy, io, math, os, sys, tempfile
from fontTools import merge, subset
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.varLib.instancer import instantiateVariableFont, OverlapMode

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("NJ_BASES", os.path.join(HERE, "bases"))
ARABIC = [*range(0x600, 0x700), *range(0x750, 0x780), *range(0x8A0, 0x900), *range(0xFB50, 0xFDFF + 1), *range(0xFE70, 0xFEFD)]
SHARED = {0x20, 0xA0, 0x200C, 0x200D, 0x200E, 0x200F, 0x25CC, 0x640}
S3, S3I = "sourcesans3/SourceSans3[wght].ttf", "sourcesans3/SourceSans3-Italic[wght].ttf"
S4, S4I = "sourceserif4/SourceSerif4[opsz,wght].ttf", "sourceserif4/SourceSerif4-Italic[opsz,wght].ttf"
NSA, NNA = "notosansarabic/NotoSansArabic[wdth,wght].ttf", "notonaskharabic/NotoNaskhArabic[wght].ttf"
CC, CCI = "cascadiacode/CascadiaCode[wght].ttf", "cascadiacode/CascadiaCode-Italic[wght].ttf"
# What people reach for; small capitals and the per-letter variants of the bases are left out.
KEEP = "kern mark mkmk curs ccmp locl liga rlig calt clig dlig init medi fina isol case zero frac numr dnom sups subs ordn lnum onum pnum tnum ss01 ss02 ss03 swsh salt".split()
W9 = (200, 300, 400, 500, 600, 700, 800, 900)
W5, W4 = (300, 400, 500, 600, 700), (400, 500, 600, 700)
# The serifs: Arabic and Latin are paired by how dark a line of text looks (sources/dark.py), at
# one ratio through all weights: 0.82 in Text, 1.00 in Display. The Arabic base has 400 to 700;
# what lies outside is carried on along its line. NJ weight: (Latin, Arabic across, Arabic up).
# Display draws its Arabic with a pen's contrast: across thinner, so alef and lam are fine
# while the line they stand on stays full.
TEXT = {300: (350, 313, 313), 400: (400, 481, 481), 700: (620, 768, 768)}
SHOW = {400: (420, 289, 489), 700: (640, 630, 830)}
FAMILIES = {
    "Sans": dict(latin=S3, italic=S3I, loc={}, lscale=1.07, arabic=NSA, aloc={"wdth": 100}, ascale=1.0, map={}, weights=W9, dot="fold"),
    "Serif Text": dict(latin=S4, italic=S4I, loc={"opsz": 14}, lscale=1.07, arabic=NNA, aloc={}, ascale=1.08, map=TEXT, weights=W5, dot="nib"),
    "Serif Display": dict(latin=S4, italic=S4I, loc={"opsz": 60}, lscale=1.07, arabic=NNA, aloc={}, ascale=1.08, map=SHOW, weights=W4, dot="nib"),
    "Mono": dict(latin=CC, italic=CCI, loc={}, lscale=1.0, arabic=CC, aloc={}, ascale=1.0, map={}, weights=(200, 300, 400, 500, 600, 700), dot="fold"),
}
NAMES = {200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}
# How far each Latin italic leans, in degrees, from its own `post` table; its Arabic follows.
LEAN = {S3I: 11, S4I: 12, CCI: 10}
slant = lambda fam: math.tan(math.radians(LEAN[FAMILIES[fam]["italic"]]))


def part(path, arabic):
    """The Arabic or the other half of a base, still variable."""
    f = TTFont(os.path.join(BASE, path))
    o = subset.Options(layout_features=KEEP, notdef_outline=True, glyph_names=True, hinting=False, name_IDs=[], legacy_kern=False)
    o.layout_closure = True
    have = set(f.getBestCmap())
    want = have & set(ARABIC) if arabic else have - set(ARABIC)
    if arabic:
        want |= have & {0x25CC, 0x200C, 0x200D}
        o.layout_scripts = ["arab", "DFLT"]
    else:
        want -= {0x25CC, 0x200C, 0x200D}
        o.layout_scripts = ["latn", "cyrl", "grek", "DFLT"]
    s = subset.Subsetter(o); s.populate(unicodes=want); s.subset(f)
    for t in ("STAT", "MVAR", "DSIG", "meta", "BASE", "gasp"):
        if t in f: del f[t]
    b = io.BytesIO(); f.save(b); return b.getvalue()


def at(data, loc):
    f = TTFont(io.BytesIO(data))
    axes = {a.axisTag: a.defaultValue for a in f["fvar"].axes}
    axes.update(loc)
    return instantiateVariableFont(f, axes, overlap=OverlapMode.KEEP_AND_SET_FLAGS)


def numbers(a, b, fn):
    """Walks two equal OpenType tables; numbers of positions become fn(name, a, b)."""
    if isinstance(a, list):
        for x, y in zip(a, b): numbers(x, y, fn)
    elif hasattr(a, "__dict__"):
        for k, v in list(a.__dict__.items()):
            w = getattr(b, k, None)
            if k in ("XPlacement", "YPlacement", "XAdvance", "YAdvance", "XCoordinate", "YCoordinate") and isinstance(v, (int, float)):
                setattr(a, k, round(fn(k, v, w if w is not None else 0)))
            elif isinstance(v, dict):
                for kk in v:
                    if w and kk in w: numbers(v[kk], w[kk], fn)
            elif isinstance(v, (list,)) or hasattr(v, "__dict__"):
                if w is not None: numbers(v, w, fn)


def beyond(data, loc, across, up, lo=400, hi=700):
    """The font on the line through lo and hi, also outside them, with a weight of its own for
    each direction: what differs between the two is the contrast of the pen."""
    if across == up and lo <= up <= hi: return at(data, {**loc, "wght": up})
    a, b = at(data, {**loc, "wght": lo}), at(data, {**loc, "wght": hi})
    mix = lambda p, q: p + (q - p) * (across - lo) / (hi - lo)
    miy = lambda p, q: p + (q - p) * (up - lo) / (hi - lo)
    for g in a.getGlyphOrder():
        x, y = a["glyf"][g], b["glyf"][g]
        if x.isComposite():
            for c, d in zip(x.components, y.components): c.x, c.y = round(mix(c.x, d.x)), round(miy(c.y, d.y))
        elif x.numberOfContours > 0:
            x.coordinates = GlyphCoordinates([(round(mix(p[0], q[0])), round(miy(p[1], q[1]))) for p, q in zip(x.coordinates, y.coordinates)])
        x.recalcBounds(a["glyf"])
        adv = max(0, round(mix(a["hmtx"][g][0], b["hmtx"][g][0])))
        a["hmtx"][g] = (adv, getattr(x, "xMin", 0) or 0)
    if "GPOS" in a:
        a["GPOS"].ensureDecompiled(True); b["GPOS"].ensureDecompiled(True)
        numbers(a["GPOS"].table, b["GPOS"].table, lambda k, p, q: (mix if k[0] == "X" else miy)(p, q))
    return a


def scaled(f, k):
    scale_upem(f, round(1000 * k)); f["head"].unitsPerEm = 1000
    return f


def slanted(f, SLANT):
    for g in f.getGlyphOrder():
        x = f["glyf"][g]
        if x.isComposite():
            for c in x.components: c.x = round(c.x + c.y * SLANT)
        elif x.numberOfContours > 0:
            x.coordinates = GlyphCoordinates([(round(px + py * SLANT), py) for px, py in x.coordinates])
        x.recalcBounds(f["glyf"]); f["hmtx"][g] = (f["hmtx"][g][0], getattr(x, "xMin", 0) or 0)
    if "GPOS" in f:
        f["GPOS"].ensureDecompiled(True)
        def walk(o):
            if isinstance(o, list): [walk(i) for i in o]
            elif isinstance(o, dict): [walk(i) for i in o.values()]
            elif hasattr(o, "__dict__"):
                if hasattr(o, "XCoordinate") and hasattr(o, "YCoordinate"): o.XCoordinate = round(o.XCoordinate + o.YCoordinate * SLANT)
                else: [walk(i) for i in list(o.__dict__.values())]
        walk(f["GPOS"].table)
    return f


def fold(cx, cy, s, lean=0):
    """The family's dot: a small sheet with its upper corner turned. Clockwise."""
    h, c = s / 2, s * .34
    p = [(-h, -h), (-h, h), (h - c, h), (h, h - c), (h, -h)]
    return [(round(cx + x + y * lean), round(cy + y)) for x, y in p]


def nib(cx, cy, s, lean=0):
    """The same turned corner on a pen's lozenge, for the serifs."""
    h, c = s * .62, s * .17
    p = [(-h, 0), (-c * .7, h - c * .7), (c * .7, h - c * .7), (h, 0), (0, -h)]
    r = math.radians(-8)
    p = [(x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)) for x, y in p]
    return [(round(cx + x + y * lean), round(cy + y)) for x, y in p]


def dots_in(glyph):
    """Which outlines of a glyph are dots: small, as wide as high, and convex enough."""
    out, start = [], 0
    for i, end in enumerate(glyph.endPtsOfContours):
        pts = glyph.coordinates[start:end + 1]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        # Outer shapes run clockwise; the hole of an "a" runs the other way and is no dot.
        area = -sum(pts[k - 1][0] * pts[k][1] - pts[k][0] * pts[k - 1][1] for k in range(len(pts))) / 2
        out.append((start, end, w, h, area)); start = end + 1
    return out


DOTTED = "ij.:;!?¡¿…·‥¨˙äëïöüÿÄËÏÖÜṅżėċġŻĖİạẹịọụḍṇṣṭѕіїјёЁЇÄ;·؟؛٫۔" + "\u0307\u0308\u0323\u0324"


# How many dots these may have at most; none for marks and letters that only look like one.
MOST = {0x3B: 1, 0x61B: 1, 0x385: 2, 0x344: 2, 0x65A: 0, 0x65B: 0, 0x75: 0, 0x633: 0, 0xFEB2: 0, 0xFEB4: 0}


def plan(f, small=290):
    """Which outlines are dots. Decided once, on the regular weight, so that every weight has
    the same points."""
    cm, glyf, seen, asks, uni = f.getBestCmap(), f["glyf"], set(), set(), {}
    for u, g in cm.items(): uni.setdefault(g, set()).add(u)

    def reach(g):
        if g in seen: return
        seen.add(g)
        if glyf[g].isComposite(): [reach(c.glyphName) for c in glyf[g].components]
    for c in DOTTED:
        if ord(c) in cm: reach(cm[ord(c)])
    for g in f.getGlyphOrder():
        n = g.lower()
        if ("dot" in n or "dieresis" in n) and "dotless" not in n and "circle" not in n and "zero" not in n: reach(g)
    for c in "?¿؟": asks.add(cm.get(ord(c)))
    todo = {}
    for g in f.getGlyphOrder():
        x = glyf[g]
        # The small letters some Urdu, Kurdish and Pashto letters carry are no dots.
        if g not in seen or x.isComposite() or x.numberOfContours < 1 or any(k in g.lower() for k in ("tah", "vabove", "vbelow", "vinverted", "hamza", "ring", "wavy")): continue
        hit = [i for i, (s, e, w, h, a) in enumerate(dots_in(x)) if 25 < w < small and 25 < h < small and .74 < w / h < 1.35 and a > .42 * w * h]
        if g in asks:
            # Only the point itself: the lowest of ? and the highest of its turned form.
            up = g == cm.get(0xBF)
            hit = sorted(hit, key=lambda i: x.coordinates[dots_in(x)[i][0]][1] * (-1 if up else 1))[:1]
        most = min((MOST[u] for u in uni.get(g, ()) if u in MOST), default=9)
        # The roundest first: a comma or an accent beside the dots is no dot.
        d = dots_in(x)
        hit = sorted(sorted(hit, key=lambda i: abs(1 - d[i][2] / d[i][3]))[:most])
        if hit: todo[g] = hit
    return todo


def mids(x, hit):
    for i, (s, e, *_) in enumerate(dots_in(x)):
        if i in hit:
            c = x.coordinates[s:e + 1]
            yield (min(p[0] for p in c) + max(p[0] for p in c)) / 2, (min(p[1] for p in c) + max(p[1] for p in c)) / 2


def redot(f, todo, shape, lean=0):
    draw = fold if shape == "fold" else nib
    for g, hit in todo.items():
        x = f["glyf"][g]; pts, flags, ends = [], bytearray(), []
        for i, (s, e, w, h, a) in enumerate(dots_in(x)):
            if i in hit:
                c = x.coordinates[s:e + 1]
                cx, cy = (min(p[0] for p in c) + max(p[0] for p in c)) / 2, (min(p[1] for p in c) + max(p[1] for p in c)) / 2
                # Air between neighbours: two and three dots must not run together.
                near = min([math.hypot(cx - u, cy - v) for u, v in mids(x, hit) if (u, v) != (cx, cy)], default=1e9)
                new = draw(cx, cy, min(math.sqrt(max(a, 1)) * 1.03, near * .8), lean)
                pts += new; flags += bytes([1] * len(new))
            else:
                pts += list(x.coordinates[s:e + 1]); flags += bytes(x.flags[s:e + 1])
            ends.append(len(pts) - 1)
        x.coordinates = GlyphCoordinates(pts); x.flags = flags; x.endPtsOfContours = ends
        x.recalcBounds(f["glyf"]); f["hmtx"][g] = (f["hmtx"][g][0], x.xMin)


def joined(latin, arabic):
    d = tempfile.mkdtemp(); a, b = os.path.join(d, "l.ttf"), os.path.join(d, "a.ttf")
    # One name for a glyph on each side: the merger would number the second one by order.
    latin.save(a); arabic.save(b)
    o = merge.Options(); o.drop_tables = ["avar", "STAT", "fvar", "gvar", "HVAR", "MVAR"]
    return merge.Merger(options=o).merge([a, b])


def master(fam, w, italic, halves, todo=None):
    F = FAMILIES[fam]; lat, ara = halves
    lw, across, up = F["map"].get(w, (w, w, w))
    L = scaled(at(lat, {**F["loc"], "wght": lw}), F["lscale"])
    A = beyond(ara, F["aloc"], across, up) if F["arabic"] == NNA else at(ara, {**F["aloc"], "wght": up})
    A = scaled(A, F["ascale"])
    lean = slant(fam) if italic else 0
    if italic: slanted(A, lean)
    f = joined(L, A)
    composed(f, lean)
    if todo is None: todo = plan(f)
    redot(f, todo, F["dot"], lean)
    tidy(f)
    return f, todo


def tidy(f):
    """What font programs trip over: parts inside parts, names of sets that are gone, a letter
    filed as a mark. And a little air under the dots that stand on a letter."""
    glyf, cm = f["glyf"], f.getBestCmap()
    for u in (0x307, 0x308):
        x = glyf[cm[u]]
        if u in cm and not x.isComposite(): x.coordinates.translate((0, 22)); x.recalcBounds(glyf)

    def flat(g, dx=0, dy=0):
        for c in glyf[g].components:
            if glyf[c.glyphName].isComposite(): yield from flat(c.glyphName, dx + c.x, dy + c.y)
            else: yield c, dx + c.x, dy + c.y
    for g in f.getGlyphOrder():
        x = glyf[g]
        if x.isComposite() and any(glyf[c.glyphName].isComposite() for c in x.components):
            if any(hasattr(c, "transform") for c in x.components):
                # A turned or mirrored part cannot be named by its place alone: drawn out instead.
                pen, w = TTGlyphPen(None), f["hmtx"][g][0]
                rec = DecomposingRecordingPen(f.getGlyphSet()); f.getGlyphSet()[g].draw(rec); rec.replay(pen)
                glyf[g] = pen.glyph(); glyf[g].recalcBounds(glyf); f["hmtx"][g] = (w, glyf[g].xMin); continue
            parts = []
            for c, px, py in flat(g):
                k = copy.copy(c); k.x, k.y = px, py; parts.append(k)
            x.components = parts
    for g in f.getGlyphOrder():
        if glyf[g].isComposite():
            # The width is the letter's own, never the one of an accent inside it.
            for c in glyf[g].components: c.flags &= ~0x0200
            glyf[g].recalcBounds(glyf)
    for t in ("GSUB", "GPOS"):
        for rec in f[t].table.FeatureList.FeatureRecord: rec.Feature.FeatureParams = None
    kinds = f["GDEF"].table.GlyphClassDef.classDefs
    if 0x674 in cm: kinds[cm[0x674]] = 1


def composed(f, lean):
    """Four rare letters the serif base has no drawing for, put together from its own parts."""
    cm, glyf = f.getBestCmap(), f["glyf"]
    box = lambda g: (glyf[g].xMin, glyf[g].yMin, glyf[g].xMax, glyf[g].yMax)
    for code, base, part in ((0x12C, "I", 0x306), (0x12D, "ı", 0x306), (0x166, "T", 0x2D), (0x167, "t", 0x2D)):
        if code in cm or ord(base) not in cm or part not in cm: continue
        b, m = cm[ord(base)], cm[part]; B, M = box(b), box(m); name = f"uni{code:04X}"
        y = max(0, round(B[3] + 50 - M[1])) if part == 0x306 else round((B[1] + B[3]) / 2 - (M[1] + M[3]) / 2)
        x = round((B[0] + B[2]) / 2 - (M[0] + M[2]) / 2 + (y * lean if part == 0x306 else 0))
        pen = TTGlyphPen(f.getGlyphSet()); pen.addComponent(b, (1, 0, 0, 1, 0, 0)); pen.addComponent(m, (1, 0, 0, 1, x, y))
        if name not in f.getGlyphOrder(): f.setGlyphOrder([*f.getGlyphOrder(), name])
        glyf.glyphs[name] = pen.glyph(); glyf.glyphOrder = f.getGlyphOrder(); glyf[name].recalcBounds(glyf); f["hmtx"][name] = (f["hmtx"][b][0], glyf[name].xMin)
        for t in f["cmap"].tables:
            if t.isUnicode(): t.cmap[code] = name


def halves(fam, italic):
    F = FAMILIES[fam]
    return part(F["italic"] if italic else F["latin"], False), part(F["arabic"], True)


def finish(f, fam, w, italic, version="1.000"):
    family, style = f"NJ {fam}", NAMES[w] + (" Italic" if italic else "")
    if style == "Regular Italic": style = "Italic"
    ribbi = style in ("Regular", "Bold", "Italic", "Bold Italic")
    n = f["name"] = newTable("name"); n.names = []
    ps = f"{family}-{style}".replace(" ", "")
    credit = open(os.path.join(HERE, "COPYRIGHT.txt"), encoding="utf8").read().strip()
    fields = {0: credit, 1: family if ribbi else f"{family} {NAMES[w]}", 2: style if ribbi else ("Italic" if italic else "Regular"), 3: f"{version};NJ;{ps}", 4: f"{family} {style}", 5: f"Version {version}", 6: ps, 9: "Nader Alzghoul, after the authors named in the copyright", 11: "https://github.com/NJ-Burrito/NJ-Font", 13: "This Font Software is licensed under the SIL Open Font License, Version 1.1.", 14: "https://openfontlicense.org"}
    if not ribbi: fields.update({16: family, 17: style})
    for i, s in fields.items(): n.setName(s, i, 3, 1, 0x409)
    o, h = f["OS/2"], f["hhea"]
    o.usWeightClass, o.fsType, o.achVendID = w, 0, "NJBR"
    o.fsSelection = (1 if italic else 0) | (32 if style.startswith("Bold") else 0) | (64 if style == "Regular" else 0) | 128
    f["head"].macStyle = (1 if style.startswith("Bold") else 0) | (2 if italic else 0)
    o.sTypoAscender = h.ascent = 1000; o.sTypoDescender = h.descent = -250; o.sTypoLineGap = h.lineGap = 0
    ys = [(g.yMax, g.yMin) for g in (f["glyf"][x] for x in f.getGlyphOrder()) if g.numberOfContours]
    # Rounded up to a hundred, so that roman and italic of a family say the same.
    o.usWinAscent, o.usWinDescent = -(-max(y[0] for y in ys) // 100) * 100, -(min(y[1] for y in ys) // 100) * 100
    cm = f.getBestCmap(); top = lambda c: f["glyf"][cm[ord(c)]].yMax
    o.sxHeight, o.sCapHeight = top("x"), top("H")
    f["head"].fontRevision = float(version)
    f["post"].formatType = 2.0; f["post"].extraNames, f["post"].mapping = [], {}
    o.recalcUnicodeRanges(f); o.recalcAvgCharWidth(f)
    g = f["gasp"] = newTable("gasp"); g.version = 1; g.gaspRange = {0xFFFF: 0x000F}
    p = f["prep"] = newTable("prep")
    from fontTools.ttLib.tables.ttProgram import Program
    p.program = Program(); p.program.fromAssembly(["PUSHW[]", "511", "SCANCTRL[]", "PUSHB[]", "4", "SCANTYPE[]"])
    if fam == "Mono": f["post"].isFixedPitch = 1; o.panose.bProportion = 9
    return f
