import json, gmpy2
pk = json.load(open("files/pubkey.json"))
n = int(pk["n"], 16); e = pk["e"]
c = int(open("files/settlement.enc").read().strip(), 16)
m, exact = gmpy2.iroot(c, e)          # c = m^e (mod 만큼 안 넘음) → 정수 e제곱근
print("exact:", exact, " c<n:", c < n)
m = int(m)
print(m.to_bytes((m.bit_length()+7)//8, "big").decode(errors="replace"))
