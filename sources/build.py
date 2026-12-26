"""python sources/build.py [outdir]: the variable fonts, then every static and web font cut from them.

Two or three weights per family are set (lightest, Regular, heaviest); every weight between is on the
straight line, so the steps look even and a static font is the variable one at that weight."""
import io, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import njfont as n
import onepiece
from fontTools import varLib
from fontTools.otlLib.builder import buildStatTable
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, InstanceDescriptor, SourceDescriptor
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import OverlapMode, instantiateVariableFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "fonts"
VERSION = "1.101"


def path(fam, w, it, kind="ttf"):
    return f"{OUT}/{kind}/NJ{fam}-{n.NAMES[w]}{'Italic' if it else ''}.{kind}".replace(" ", "").replace("RegularItalic", "Italic")


def var(fam, it): return f"{OUT}/variable/NJ{fam}{'-Italic' if it else ''}[wght]".replace(" ", "")


def drawn(job):
    """The three weights and the variable font between them."""
    fam, it = job; h = n.halves(fam, it); ws = n.FAMILIES[fam]["weights"]; doc = DesignSpaceDocument()
    a = AxisDescriptor(); a.name, a.tag, a.minimum, a.default, a.maximum = "Weight", "wght", ws[0], 400, ws[-1]; doc.addAxis(a)
    regular, todo = n.master(fam, 400, it, h)
    for w in sorted({ws[0], 400, ws[-1]}):
        s = SourceDescriptor(); s.name = str(w); s.location = {"Weight": w}
        s.font = n.finish(regular if w == 400 else n.master(fam, w, it, h, todo)[0], fam, 400, it, VERSION); doc.addSource(s)
    for w in ws:
        i = InstanceDescriptor(); i.familyName, i.styleName, i.location = f"NJ {fam}", ("Italic" if it and w == 400 else n.NAMES[w] + (" Italic" if it else "")), {"Weight": w}; doc.addInstance(i)
    f, _, _ = varLib.build(doc)
    if "STAT" in f: del f["STAT"]
    buildStatTable(f, [dict(tag="wght", name="Weight", ordering=0, values=[dict(value=w, name=n.NAMES[w], flags=2 if w == 400 else 0, **({"linkedValue": 700} if w == 400 else {})) for w in ws]),
                       dict(tag="ital", name="Italic", ordering=1, values=[dict(value=1, name="Italic") if it else dict(value=0, name="Roman", flags=2, linkedValue=1)])], macNames=False)
    if n.FAMILIES[fam]["arabic"] != n.CC: f = pieced(f)
    f.save(var(fam, it) + ".ttf"); f.flavor = "woff2"; f.save(var(fam, it) + ".woff2")
    return fam, it, len(f.getGlyphOrder())


def pieced(f):
    """Read back whole, so that every table is in its final shape."""
    b = io.BytesIO(); f.save(b); b.seek(0); f = TTFont(b); f.ensureDecompiled(); onepiece.whole(f); return f


def cut(job):
    fam, w, it = job
    f = instantiateVariableFont(TTFont(var(fam, it) + ".ttf"), {"wght": w}, overlap=OverlapMode.KEEP_AND_SET_FLAGS)
    if "STAT" in f: del f["STAT"]
    n.finish(f, fam, w, it, VERSION); f.save(path(fam, w, it)); f.flavor = "woff2"; f.save(path(fam, w, it, "woff2"))


if __name__ == "__main__":
    t = time.time()
    for d in ("ttf", "woff2", "variable"): os.makedirs(f"{OUT}/{d}", exist_ok=True)
    only = os.environ.get("NJ_ONLY", "")
    jobs = [(f, i) for i in (False, True) for f in n.FAMILIES if only in f]
    with ProcessPoolExecutor(int(os.environ.get("NJ_JOBS", 6))) as x:
        for r in x.map(drawn, jobs): print(*r, flush=True)
        print(f"variable {round(time.time() - t)} s", flush=True)
        list(x.map(cut, [(f, w, i) for f, i in jobs for w in n.FAMILIES[f]["weights"]]))
    print(f"all {round(time.time() - t)} s")
