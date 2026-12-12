# Black Bar (Misc) — Writeup

Flag: `LISATHON{MH-68041_MH-82902_MH-12975}`

## Principle
The redactor removes the text but leaves its *advance width* behind. Each name was replaced in the content-stream
`TJ` array by a numeric gap (and a black rectangle drawn on top). The gap equals the width of the removed text in
the PDF's own `/Widths` (1/1000 em), adjusted by the active `Tc`/`Tw`. Matching those widths against the 1,800
register names identifies the people. Kerning numbers that the redactor left between the gaps also leak letter pairs.

## Steps (page 1 content stream; `qpdf`-less: use PyMuPDF `xref_stream`)
- **A** (10.5 pt, `-0.218 Tw`): single gap `-7949.238`. The gap is the width plus `Tw*1000/10.5` per space (−20.762),
  so the width is 7970 per 1000 em with one space and no kern pair. Only `Hyun-woo Baek` (MH-68041) matches.
- **B** (9.5 pt, `-0.15 Tc` per glyph): `-644.211 87 -2790.053 78 -3245.263`. The original string was split at two kern
  pairs (87 and 78 per 1000 em, read from the DejaVu Serif kern table) into three segments. Each gap is the segment's
  width plus n·Tc. Only `Yuna Tavares` ("Y" | "una T" | "avares") fits all three (MH-82902).
- **C** (footnote, 1 pt font under `Tm 8`, `-0.017 Tw`): gap `-8252`, so the width is 8269 per 1000 em with one space and
  no kern pair. Three names tie: Celine Robinson, Bjørn Halvorsen, Ji-woo Gutiérrez. Tie-break: the embedded font
  subset (`QZMRKA+DejaVuSerif`) contains the glyph `oslash` (ø), which appears nowhere in the visible text. So a
  redacted string contains ø, which leaves `Bjørn Halvorsen` (MH-12975). A and B contain no ø, and the account number has no letters.
- The account number (gap `-8308`) is not needed.

## Repro
`./verify.sh` (runs `solve.py`, which unzips `files/black_bar.zip`; needs pymupdf, fonttools, matplotlib for the DejaVu kern table).
