import json, hashlib, os
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'files/timelock.json')))
N = int(d['N'], 16); T = d['T']; g = d['g']
# found with: ecm -pm1 1e8 (p-1 smooth, factor found in stage 1)
p = 8811345871539128442994955911315697055145343022719901972338652580306494062681051235875600251790639446043744099575492965665591375473112997962407437904860119
q = N // p
assert p * q == N
phi = (p - 1) * (q - 1)
y = pow(g, pow(2, T, phi), N)
key = hashlib.sha256(y.to_bytes(128, 'big')).digest()
ct = bytes.fromhex(d['vault']['ct'])
ks = b''.join(hashlib.sha256(key + i.to_bytes(4, 'little')).digest() for i in range((len(ct) + 31) // 32))
flag = bytes(c ^ s for c, s in zip(ct, ks))
print(flag.decode())
