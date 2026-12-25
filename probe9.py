import sys; sys.path.insert(0,'sources')
import uharfbuzz as hb, njfont as n
from compare import font
from fontTools.ttLib import TTFont
def go(f,w,feat=None):
    b=hb.Buffer(); b.add_str(w); b.guess_segment_properties(); hb.shape(f,b,feat or {}); return [i.codepoint for i in b.glyph_infos],[(p.x_advance,p.x_offset) for p in b.glyph_positions]
base,_=font(n.BASE+'/'+n.CC,wght=400); ws=open('sources/words/ar.txt',encoding='utf8').read().split()+open('sources/words/ur.txt',encoding='utf8').read().split()+open('sources/words/fa.txt',encoding='utf8').read().split()+['لله','اللَّهِ','(س)','«ب»']
print('rclt changes', sum(go(base,w)!=go(base,w,{'rclt':False}) for w in ws),'of',len(ws),[w for w in ws if go(base,w)!=go(base,w,{'rclt':False})][:8])
latin=open('sources/words/en.txt',encoding='utf8').read().split()+['->','!=','==','www','::']
print('latin rclt', sum(go(base,w)!=go(base,w,{'rclt':False}) for w in latin))
# brackets, quotes and digits, right to left and left to right, by glyph name order and mirrored form
for fam,b in (('Sans',n.NSA),('SerifText',n.NNA),('SerifDisplay',n.NNA)):
    f=TTFont(f'fonts/variable/NJ{fam}[wght].ttf'); g=TTFont(n.BASE+'/'+b); a,_=font(f'fonts/variable/NJ{fam}[wght].ttf'); c,_=font(n.BASE+'/'+b)
    for t in ('(س)','«ب»','[ج]{د}','١٢٣٤٥٦٧٨٩٠','۴۵۶','٪٫٬','س؟ ص؛ ع،','"ت"'):
        x=[f.getGlyphOrder()[i] for i in go(a,t)[0]]; y=[g.getGlyphOrder()[i] for i in go(c,t)[0]]
        if len(x)!=len(y) or '.notdef' in x: print(fam,t,x,y)
s=TTFont(n.BASE+'/'+n.S4).getBestCmap(); o=TTFont('fonts/variable/NJSerifText[wght].ttf').getBestCmap(); print('U+1F18 base',0x1F18 in s,'ours',0x1F18 in o)
for fam,F in n.FAMILIES.items():
    want=(set(TTFont(n.BASE+'/'+F['latin']).getBestCmap())-set(n.ARABIC))|(set(TTFont(n.BASE+'/'+F['arabic']).getBestCmap())&set(n.ARABIC)); print(fam,'letters lost from the bases:',[hex(u) for u in sorted(want-set(TTFont(f"fonts/variable/NJ{fam.replace(' ','')}[wght].ttf").getBestCmap()))][:20])
