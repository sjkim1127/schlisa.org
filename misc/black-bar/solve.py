#!/usr/bin/env python3
"""Black Bar: recover redacted names from the gap widths left in the TJ arrays."""
import csv, re, os, sys, zipfile, io
import pymupdf as fitz
import matplotlib
from fontTools.ttLib import TTFont

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'files')
if not os.path.exists(f'{D}/black_bar/register.csv'):
    zipfile.ZipFile(f'{D}/black_bar.zip').extractall(f'{D}/black_bar')
D += '/black_bar'
doc = fitz.open(f'{D}/decision_CMCB-2026-0417_public.pdf')
R = list(csv.DictReader(open(f'{D}/register.csv', encoding='utf-8')))

# glyph widths: the PDF's own /Widths (per 1000 em, WinAnsi codes)
W = list(map(int, re.search(r'/Widths \[(.*?)\]', doc.xref_object(3), re.S).group(1).split()))
pw = lambda c: W[c.encode('cp1252')[0] - 32]
pws = lambda s: sum(map(pw, s))

# kern pairs (full DejaVu Serif; the PDF generator splits TJ strings at kern pairs)
font = TTFont(os.path.join(matplotlib.get_data_path(), 'fonts/ttf/DejaVuSerif.ttf'))
cm = font.getBestCmap(); kt = {}
for t in font['kern'].kernTables: kt.update(t.kernTable)
def kerns(s):
    return [round(-kt.get((cm[ord(a)], cm[ord(b)]), 0) * 1000 / 2048) for a, b in zip(s, s[1:])
            if kt.get((cm[ord(a)], cm[ord(b)]), 0)]
def segs(s):
    out, cur = [], ''
    for i, c in enumerate(s):
        if i and kt.get((cm[ord(s[i-1])], cm[ord(c)]), 0): out.append(cur); cur = ''
        cur += c
    return out + [cur]

# glyphs present in the embedded subset font (subset built from the unredacted text)
sub = TTFont(io.BytesIO(doc.extract_font(3)[3]))
subchars = {chr(c) for c in sub.getBestCmap()}

# --- gaps read from the page-1 content stream ---
cs = doc.xref_stream(doc[0].get_contents()[0]).decode('latin1')
# A: 10.5pt, Tw -0.218 applied per space -> pre-Tw width = gap + 0.218*1000/10.5 per space
gapA = 7949.238; twA = -0.218 * 1000 / 10.5
# B: 9.5pt, Tc -0.15 per glyph, segments split at kern pairs 87 / 78
tcB = -0.15 * 1000 / 9.5
gapsB = [644.211, 2790.053, 3245.263]
# C: footnote, 1pt font scaled by Tm 8; Tw -0.017 em
gapC = 8252; twC = -0.017 * 1000
for needle in ('-7949.238', '-644.211', '-2790.053', '-3245.263', '-8252'):
    assert needle in cs, needle

def match_A(r):
    n = r['name']; return not kerns(n) and abs(pws(n) + twA * n.count(' ') - gapA) < 0.01
def match_B(r):
    n = r['name']; s = segs(n)
    return kerns(n) == [87, 78] and len(s) == 3 and all(
        abs(pws(x) + len(x) * tcB - g) < 0.01 for x, g in zip(s, gapsB))
def match_C(r):
    n = r['name']; return not kerns(n) and pws(n) + twC * n.count(' ') == gapC
A = [r for r in R if match_A(r)]
B = [r for r in R if match_B(r)]
C = [r for r in R if match_C(r)]
print('A', A); print('B', B); print('C (width only)', C)
# tie-break: 'oslash' is in the subset font although it is not visible anywhere -> redacted text contains ø
extra = {chr(c) for c in sub.getBestCmap()} - set(''.join(p.get_text() for p in doc))
print('subset glyphs not visible in text:', extra)
C = [r for r in C if set(r['name']) <= subchars]
C = [r for r in C if extra & set(r['name'])]
print('C', C)
assert len(A) == len(B) == len(C) == 1
print('LISATHON{%s_%s_%s}' % (A[0]['register_no'], B[0]['register_no'], C[0]['register_no']))
