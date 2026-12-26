"""Letters and their dots in one piece.

The Arabic bases draw a dotted letter as a bare letter and a separate dot laid over it. On a page
that looks right; in a PDF the dot is a character of its own, away from its letter, and readers
take the jump for the end of a word: copied text comes out as "الخ دمة". Here every letter that
meets its dots gets a glyph of its own, made of the same two parts in the same place, and a last
ligature step swaps it in. A letter that also carries a vowel mark is left as it was, so all marks
keep their places."""
import copy, io, os
import uharfbuzz as hb
from fontTools.otlLib.builder import buildCoverage, buildLigatureSubstSubtable, buildLookup
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fontTools.ttLib.tables.TupleVariation import TupleVariation

HERE = os.path.dirname(os.path.abspath(__file__))
D = "\u0640"
COMMON = "ابجدرسصطعفقكلمنهويىةئآأإؤپچژگڤیکہےںھٹڈڑەۆێڵڕتثحخذزشضظغ"


def words():
    for n in ("ar", "fa", "ur"): yield from open(f"{HERE}/words/{n}.txt", encoding="utf8").read().split()


def shaper(f):
    b = io.BytesIO(); f.save(b); face = hb.Face(hb.Blob(b.getvalue())); order = f.getGlyphOrder()
    def shape(text, at=0.0, off=False):
        h = hb.Font(face); h.set_var_coords_normalized([at]); b = hb.Buffer(); b.add_str(text); b.guess_segment_properties()
        hb.shape(h, b, {"liga": False} if off else None)
        out, x = [], 0
        for i, p in zip(b.glyph_infos, b.glyph_positions): out.append((order[i.codepoint], x + p.x_offset, p.y_offset, p.x_advance, i.cluster)); x += p.x_advance
        return out
    return shape


def groups(line, marks):
    """The letter and the marks that sit on it, read from the right: [(letter, [(mark, dx, dy)])]."""
    out = []
    for g, x, y, a, c in reversed(line):
        if g in marks and out: out[-1][3].append((g, x - out[-1][1], y - out[-1][2]))
        else: out.append((g, x, y, []))
    return [(g, m) for g, _, _, m in out]


def whole(f):
    kinds = f["GDEF"].table.GlyphClassDef.classDefs; marks = {g for g, k in kinds.items() if k == 3}
    cm = f.getBestCmap(); letters = [chr(c) for c in cm if 0x620 <= c <= 0x6D5 or 0x750 <= c <= 0x77F or 0x8A0 <= c <= 0x8B4]
    letters = [c for c in letters if c.isalpha()]; shape = shaper(f)
    # Dots are the marks that letters bring along by themselves; vowels and hamzas typed alone are not.
    texts = [t for c in letters for t in (c, D + c, c + D, D + c + D)]; found = {}
    # Some shapes come only beside certain letters: every pair, and every letter between any two of the shapes there are.
    texts += [a + b for a in letters for b in letters] + [a + b + c for a in COMMON for b in COMMON for c in COMMON]
    LAM, ALEF = [c for c in letters if ord(c) in (0x644, *range(0x6B5, 0x6B9), 0x76A)], [c for c in letters if ord(c) in (0x622, 0x623, 0x625, 0x627, *range(0x671, 0x676), 0x773, 0x774)]
    texts += [a + b + c for a in ("", "ب") for b in LAM for c in ALEF]
    for t in texts + sorted(set(words())):
        if any("\u064b" <= c <= "\u0655" or c == "\u0670" for c in t): continue
        for g, m in groups(shape(t), marks):
            if m: found.setdefault((g, tuple(x[0] for x in m)), t)
    lines = {t: [groups(shape(t, at), marks) for at in (0.0, -1.0, 1.0)] for t in set(found.values())}
    glyf, hmtx, gvar, order, made = f["glyf"], f["hmtx"], f["gvar"], f.getGlyphOrder(), {}
    hvar = f["HVAR"].table
    for (g, ms), t in sorted(found.items()):
        if glyf[g].numberOfContours == 0: continue
        at = [next(m for b, m in line if b == g and tuple(x[0] for x in m) == ms) for line in lines[t]]
        name = "_".join((g, *ms))
        x = Glyph(); x.numberOfContours = -1; x.components = []
        for i, part in enumerate((g, *ms)):
            c = GlyphComponent(); c.glyphName = part; c.x, c.y = (0, 0) if i == 0 else at[0][i - 1][1:]; c.flags = 0x0004 | 0x0002; x.components.append(c)
        # A part that is itself put together is taken apart: no parts inside parts.
        flat = []; owner = []
        for i, c in enumerate(x.components):
            inner = glyf[c.glyphName]
            if inner.isComposite():
                for k in inner.components:
                    k = copy.copy(k); k.x += c.x; k.y += c.y; k.flags &= ~0x0200; flat.append(k); owner.append((i, inner, len([o for o in owner if o[0] == i])))
            else: flat.append(c); owner.append((i, None, 0))
        x.components = flat; wide = hmtx[g][0]; order = [*order, name]; f.setGlyphOrder(order); glyf.glyphs[name] = x; glyf.glyphOrder = order
        x.recalcBounds(glyf); hmtx[name] = (wide, x.xMin); vs = []
        for side, line in ((-1.0, at[1]), (1.0, at[2])):
            moved = [(0, 0) if i == 0 else tuple(b - a for a, b in zip(at[0][i - 1][1:], line[i - 1][1:])) for i in range(len(ms) + 1)]
            region = {"wght": (-1.0, -1.0, 0) if side < 0 else (0, 1.0, 1.0)}; ds = []
            for i, inner, k in owner:
                dx, dy = moved[i]
                if inner is not None:
                    for v in gvar.variations.get((g, *ms)[i], []):
                        if v.axes["wght"][1] * side > 0 and v.coordinates[k] is not None: dx += v.coordinates[k][0]; dy += v.coordinates[k][1]
                ds.append((dx, dy))
            grow = 0
            for v in gvar.variations.get(g, []):
                if v.axes["wght"][1] * side > 0 and v.coordinates[-3] is not None: grow += v.coordinates[-3][0]
            vs.append(TupleVariation(region, [*ds, (0, 0), (grow, 0), (0, 0), (0, 0)]))
        gvar.variations[name] = vs; kinds[name] = 1; made[(g, *ms)] = name
        for m in (hvar.AdvWidthMap, hvar.LsbMap, hvar.RsbMap):
            if m is not None: m.mapping[name] = m.mapping[g]
    swap(f, made, marks); follow(f, {n: k[0] for k, n in made.items()})
    f["maxp"].numGlyphs = len(order)
    return made


def parts(f):
    """{glyph: (letter, dots...)} of a finished font."""
    marks = {g for g, k in f["GDEF"].table.GlyphClassDef.classDefs.items() if k == 3}; have = set(f.getGlyphOrder())
    split = {g: tuple(g.split("_")) for g in have if "_" in g}
    return {g: p for g, p in split.items() if p[0] in have and set(p[1:]) <= marks}


def swap(f, made, marks):
    """liga, as the last step of all: letter + dots become one, unless another mark follows."""
    t = f["GSUB"].table; ids = f.getReverseGlyphMap(); looks = t.LookupList.Lookup; n = len(looks)
    looks.append(buildLookup([buildLigatureSubstSubtable(made)]))
    subs = []
    for size in sorted({len(k) for k in made}, reverse=True):
        keys = [k for k in made if len(k) == size]
        for held in (True, False):
            s = ot.ChainContextSubst(); s.Format = 3; s.BacktrackCoverage = []; s.BacktrackGlyphCount = 0
            s.InputCoverage = [buildCoverage({k[i] for k in keys}, ids) for i in range(size)]; s.InputGlyphCount = size
            s.LookAheadCoverage = [buildCoverage(marks, ids)] if held else []; s.LookAheadGlyphCount = len(s.LookAheadCoverage); s.SubstLookupRecord = []
            if not held: r = ot.SubstLookupRecord(); r.SequenceIndex, r.LookupListIndex = 0, n; s.SubstLookupRecord.append(r)
            s.SubstCount = len(s.SubstLookupRecord); subs.append(s)
    looks.append(buildLookup(subs)); t.LookupList.LookupCount = len(looks)
    recs = t.FeatureList.FeatureRecord; new = {}
    for sr in t.ScriptList.ScriptRecord:
        if sr.ScriptTag not in ("arab", "DFLT"): continue
        for ls in [sr.Script.DefaultLangSys, *[l.LangSys for l in sr.Script.LangSysRecord]]:
            if ls is None: continue
            old = next((i for i in ls.FeatureIndex if recs[i].FeatureTag == "liga"), None)
            if old not in new:
                r = ot.FeatureRecord(); r.FeatureTag = "liga"; r.Feature = ot.Feature(); r.Feature.FeatureParams = None
                r.Feature.LookupListIndex = [*(recs[old].Feature.LookupListIndex if old is not None else []), n + 1]; r.Feature.LookupCount = len(r.Feature.LookupListIndex); recs.append(r); new[old] = len(recs) - 1
            ls.FeatureIndex = [i for i in ls.FeatureIndex if i != old] + [new[old]]; ls.FeatureCount = len(ls.FeatureIndex)
    # Feature records are kept in the order of their names.
    old = list(recs); recs.sort(key=lambda r: r.FeatureTag); to = {id(r): i for i, r in enumerate(recs)}
    for sr in t.ScriptList.ScriptRecord:
        for ls in [sr.Script.DefaultLangSys, *[l.LangSys for l in sr.Script.LangSysRecord]]:
            if ls is not None: ls.FeatureIndex = sorted(to[id(old[i])] for i in ls.FeatureIndex)
    t.FeatureList.FeatureCount = len(recs)


def follow(f, bare):
    """Spacing: the new glyph behaves as its bare letter did in every pair, link and context."""
    ids = f.getReverseGlyphMap(); like = {}
    for n, g in bare.items(): like.setdefault(g, []).append(n)
    def cover(c, *beside):
        if c is None: return
        rows = list(zip(c.glyphs, *beside)); extra = [(n, *r[1:]) for r in rows for n in like.get(r[0], [])]
        rows = sorted(rows + extra, key=lambda r: ids[r[0]]); c.glyphs = [r[0] for r in rows]
        for i, b in enumerate(beside): b[:] = [r[i + 1] for r in rows]
    def classes(d):
        if d is not None: d.classDefs.update({n: k for g, k in list(d.classDefs.items()) for n in like.get(g, [])})
    for look in f["GPOS"].table.LookupList.Lookup:
        for s in look.SubTable:
            s = getattr(s, "ExtSubTable", s); kind = type(s).__name__
            if kind == "PairPos":
                if s.Format == 1:
                    for p in {id(p): p for p in s.PairSet}.values():
                        p.PairValueRecord += [q for r in p.PairValueRecord for n in like.get(r.SecondGlyph, []) for q in [copy.copy(r)] if not setattr(q, "SecondGlyph", n)]
                        p.PairValueRecord.sort(key=lambda r: ids[r.SecondGlyph]); p.PairValueCount = len(p.PairValueRecord)
                    cover(s.Coverage, s.PairSet); s.PairSetCount = len(s.PairSet)
                else: classes(s.ClassDef1); classes(s.ClassDef2); cover(s.Coverage)
            elif kind == "CursivePos": cover(s.Coverage, s.EntryExitRecord); s.EntryExitCount = len(s.EntryExitRecord)
            elif kind == "SinglePos": cover(s.Coverage, *([s.Value] if s.Format == 2 else [])); s.ValueCount = len(s.Coverage.glyphs)
            elif kind in ("ChainContextPos", "ContextPos"):
                if s.Format == 3:
                    for c in [*getattr(s, "BacktrackCoverage", []), *getattr(s, "InputCoverage", []), *getattr(s, "LookAheadCoverage", []), *(s.Coverage if isinstance(getattr(s, "Coverage", None), list) else [])]: cover(c)
                elif s.Format == 2:
                    for d in ("ClassDef", "BacktrackClassDef", "InputClassDef", "LookAheadClassDef"): classes(getattr(s, d, None))
                    cover(s.Coverage)
