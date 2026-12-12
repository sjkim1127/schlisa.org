import pydicom, numpy as np, re, hashlib
from kyber_py.ml_kem import ML_KEM_768
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ds = pydicom.dcmread('files/73_chest_xray.dcm')
a = ds.pixel_array
# Stage 2: LSB plane of rows 256.. (row-major, MSB first) holds the keyring
kr = np.packbits((a[256:].flatten() & 1).astype(np.uint8)).tobytes().split(b'END')[0].decode()
print(kr)
seeds = dict(re.findall(r'\[([A-Z-]+)\]\s+mlkem768-seed=([0-9a-f]{128})', kr))
sop = str(ds.SOPInstanceUID).encode()
for lab_i, lab in ((0x1010, 'AI-TRIAGE'), (0x1020, 'RADIOLOGIST'), (0x1030, 'ARCHIVE')):
    label = ds[0x11, lab_i].value
    kid = bytes.fromhex(ds[0x11, lab_i + 1].value)
    ct, nonce, body = (ds[0x11, lab_i + k].value for k in (2, 3, 4))
    print('==', label, 'envelope')
    for name, s in seeds.items():
        s = bytes.fromhex(s)
        ek, dk = ML_KEM_768._keygen_internal(s[:32], s[32:])
        ok = hashlib.sha256(ek).digest()[:8] == kid
        ss = ML_KEM_768.decaps(dk, ct)
        k = HKDF(hashes.SHA256(), 32, kid, b'lisa-vault/dicom-note/v1').derive(ss)
        try:
            pt = AESGCM(k).decrypt(nonce, body, sop)
            print(f'  key {name} (key_id match={ok}):', pt.decode())
        except Exception as e:
            print(f'  key {name} (key_id match={ok}): fail')
