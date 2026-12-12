import json,base64,os
from Crypto.Cipher import AES
from Crypto.Util import Counter
d=os.path.dirname(os.path.abspath(__file__))
t=json.load(open(d+'/files/transcript.json'));k=bytes.fromhex(t['session_key_hex'])
c1,c2=[base64.b64decode(a['ciphertext_b64']) for a in t['artifacts']]
n1=int(t['artifacts'][0]['nonce_hex'],16)
ks=AES.new(k,AES.MODE_ECB)
# keystream actually used for both frames = AES-CTR keystream at nonce of wrapped_flag
stream=AES.new(k,AES.MODE_CTR,counter=Counter.new(128,initial_value=n1)).encrypt(b'\0'*len(c2))
assert bytes(a^b for a,b in zip(c1,stream)).startswith(b'LISATHON{')   # decoy
p2=bytes(a^b for a,b in zip(c2,stream))
print(p2.decode())
