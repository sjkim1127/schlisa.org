#!/bin/sh
# Offline re-run: practice-set accuracy + group statistics. No network, no flag.
cd "$(dirname "$0")" || exit 1
[ -d files/frames ] || (cd files && unzip -q -o noisy_archive.zip)
python3 solve.py practice/frames
python3 solve.py frames
python3 - <<'P'
import json, collections
d = 'files/practice/answers/'
F = set(open(d + 'forged.txt').read().split()); R = dict(l.split() for l in open(d + 'regions.txt'))
r = json.load(open('.cache/analysis_practice_frames.json'))
ids = r['ids']; pred = set(r['derived'])
print('practice derived-frame accuracy: %d/%d' % (sum((i in pred) == (i in F) for i in ids), len(ids)))
print('practice region labels correct: %d/%d' % (sum(r['derived'].get(k, {}).get('label') == v for k, v in R.items()), len(R)))
r = json.load(open('.cache/analysis_frames.json'))
print('scored set: %d frames, %d groups (sizes %s), %d singleton originals, %d derived' % (
    len(r['ids']), len(r['groups']), dict(collections.Counter(len(g['members']) for g in r['groups'])),
    len(r['ids']) - sum(len(g['members']) for g in r['groups']), len(r['derived'])))
print('original chosen by: ring+sharp %d, sharp-only %d, structure-only %d' % (
    sum(g['by_ring'] for g in r['groups']), sum((not g['by_ring']) and g['ncand'] > 1 for g in r['groups']), sum(g['ncand'] == 1 for g in r['groups'])))
P
wc -l forged.txt
