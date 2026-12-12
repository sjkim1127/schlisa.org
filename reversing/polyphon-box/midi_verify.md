# MIDI verification of polyphon-box tracks — PARTIAL (stopped at player's request)

Method: own 36-bin (1/3-semitone) vibrato-blurred harmonic-salience chroma (50 ms hop) of each track vs. chroma of
public MIDI files (bitmidi.com search results, up to 4 per query), all 36 rotations x 25 tempo ratios (0.5-2x) x all offsets,
score = mean centred-cosine over audio frames. librosa/pretty_midi DTW and basic-pitch note transcription were NOT done
(librosa import is broken here: no `_lzma`; work stopped before the basic-pitch step). No transcribed note sequences exist.

Caveats (weak evidence): only 24 pieces finished (of ~60 queries); bitmidi search returns many wrong files (labels come from the
query, not the file — e.g. "beethoven5" hits included a Schubert symphony; "vivaldi_*" queries often returned the same file);
chroma of an unsmoothed 10 s excerpt is not very discriminative; rot/cents column is unreliable, ignore it.

## Results (best file per query; z = vs. the 24-piece distribution)
- track1: swan_lake 0.289 (z 2.5, noisy file), vivaldi_spring2 (La Primavera) 0.278 (z 1.9), vivaldi_spring 0.258 (z 0.9). Differences are within noise -> INCONCLUSIVE for Vivaldi Spring (not contradicted: ranks 2-3).
- track2: **Eine Kleine Nachtmusik K525 mvt 1: 0.396 / 0.383 (two different files), z 3.9, ratio 1.00, offset ~5.6 s in file**, next best 0.290 (z 0.8). Clear outlier (per-file z 17.8 vs its own background). Matches the earlier hand reading (E B E B E B E G# B ... = G D G D G D G B D transposed down ~3 semitones, ~-48 cents). Waltz of the Flowers ranked 21/24 (z -0.65) -> player's guess CONTRADICTED; K525 strongly suggested (verify by ear: opening "G D G D G D G B D" phrase, rests between phrases fit the 3.85 s gaps seen in the spectrogram).
- track3: all top candidates tie at 0.296 (same wrong/duplicate files; z 1.2). Beethoven 5 rank 5 (z 1.2, from a mislabeled Schubert file). INCONCLUSIVE.
- track4: Fur Elise 0.374 (z 1.7, several files 0.36-0.37), vivaldi_spring 0.367 (z 1.5). Weak, INCONCLUSIVE (Für Elise is top but not separated).

## Player's guesses
- track1 = Vivaldi Spring RV269: inconclusive (plausible, not separated). Hand analysis (F C F F C Bb F C F chords) is consistent with a tonic/dominant ritornello but not unique.
- track2 = Waltz of the Flowers: contradicted; Eine kleine Nachtmusik K525 strongly favoured.
- track3 = Beethoven 5th: inconclusive. track4 = Für Elise: inconclusive/weakly top.

Scratch files: /private/var/folders/65/l9m02xg91b11jdfch2cycz9m0000gn/T/opencode/pbmidi (match.py, run1.py, rank.py, res.json, midi/).
