#!/usr/bin/env python3
"""Task b: regions.txt (derived ID + face|mouth). Reuses the pipeline of task a."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, '..', 'noise-archive-a-derived-frames')
sys.path.insert(0, A)
os.environ.setdefault('NAB_CACHE', os.path.join(A, '.cache'))
import solve as a
a.FILES = os.path.join(A, 'files')
res = a.analyse('frames')
with open(os.path.join(HERE, 'regions.txt'), 'w') as f:
    for k in sorted(res['derived']):
        f.write('%s %s\n' % (k, res['derived'][k]['label']))
print('regions.txt:', len(res['derived']), 'derived;',
      sum(v['label'] == 'face' for v in res['derived'].values()), 'face,',
      sum(v['label'] == 'mouth' for v in res['derived'].values()), 'mouth')
