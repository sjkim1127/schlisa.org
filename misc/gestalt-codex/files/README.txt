=== 83_Gestalt_Codex ===
Category: Misc

[EN]
Six high-resolution visual plates (`plate_01.png` .. `plate_06.png`) are packaged
with `gallery.html` for convenient browsing. Each plate encodes a short token:

- Plate 1: 5-letter uppercase English word (`WORD1`)
- Plate 2: 5-letter uppercase English word (`WORD2`) obtained by tracing wires `1`..`5`
- Plate 3: 5-letter uppercase English word (`WORD3`)
- Plate 4: 5-letter uppercase English word (`WORD4`)
- Plate 5: 4-digit sequence (`D1D2D3D4`), one digit from each panel `I..IV`
           (in each panel, look at the `YES` vs `NO` examples to deduce the rule,
            then pick the single candidate `0`..`9` that belongs to `YES`)
- Plate 6: 5-letter uppercase English word (`WORD6`)

Join the six tokens in plate order with hyphens:
  `WORD1-WORD2-WORD3-WORD4-D1D2D3D4-WORD6`
(Formatting example only: `ALPHA-BRAVO-CHARL-DELTA-0123-ECHOS`)

Decrypt `vault.enc`:
- File layout:
    magic (5B: b"GECX\x01") || salt (16B) || ct_len (4B uint32_le)
    || ciphertext (ct_len B) || hmac_sha256 (32B over everything before tag)
- Key derivation:
    dk = hashlib.pbkdf2_hmac("sha256", key.encode("utf-8"), salt, 200_000, dklen=32)
- Stream decryption (`ctr = 0, 1, ...`):
    ks_block = hashlib.sha256(dk + struct.pack("<I", ctr)).digest()
    plaintext = ciphertext ^ keystream

Quick Python decrypt snippet:
```python
import hashlib, hmac, struct
data = open("vault.enc", "rb").read()
assert data[:5] == b"GECX\x01"
salt, ct_len = data[5:21], struct.unpack("<I", data[21:25])[0]
ct, tag = data[25:25 + ct_len], data[25 + ct_len:]
key = "WORD1-WORD2-WORD3-WORD4-D1D2D3D4-WORD6"
dk = hashlib.pbkdf2_hmac("sha256", key.encode(), salt, 200_000, dklen=32)
assert hmac.compare_digest(tag, hmac.new(dk, data[:25 + ct_len], "sha256").digest())
ks = b"".join(hashlib.sha256(dk + struct.pack("<I", c)).digest() for c in range((ct_len + 31) // 32))
print(bytes(a ^ b for a, b in zip(ct, ks)).decode())
```

The challenge is offline: no service. It is solvable from the handout alone.

[KO]
여섯 개의 고해상도 시각 도판(`plate_01.png` .. `plate_06.png`)과 `gallery.html`이
제공됩니다. 각 도판에서 5글자 대문자 영단어(도판 1, 2, 3, 4, 6)와 4자리 숫자(도판 5:
`I..IV` 각 패널의 `YES`/`NO` 예시로 규칙을 파악한 뒤 `0`~`9` 중 유일한 `YES` 후보 선택)를
차례대로 하이픈으로 연결하여(`WORD1-WORD2-WORD3-WORD4-D1D2D3D4-WORD6`)
`vault.enc`를 복호화하세요.
