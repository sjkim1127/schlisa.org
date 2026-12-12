# 정적 풀이: 바이너리를 실행하지 않고 .data 의 상수로 프로필 코드와 플래그를 계산한다.
from elftools.elf.elffile import ELFFile
f = ELFFile(open("files/credit_oracle","rb"))
sym = {s.name: s for s in f.get_section_by_name(".symtab").iter_symbols()}
def read(addr, n):
    for sec in f.iter_sections():
        h = sec.header
        if h.sh_addr <= addr < h.sh_addr + h.sh_size and h.sh_type != "SHT_NOBITS":
            o = addr - h.sh_addr; return sec.data()[o:o+n]
    raise SystemExit(f"addr {addr:#x} not in file")
for k in ("g_seed","ENC_PROFILE","ENC_FLAG_REAL","ENC_FLAG_DECOY"):
    print(k, hex(sym[k]["st_value"]), sym[k]["st_size"])
seed = read(sym["g_seed"]["st_value"], 1)[0] ^ 3        # .init_array 의 warm_up() 이 g_seed ^= 3 (TracerPid==0 일 때의 시드)
encp = read(sym["ENC_PROFILE"]["st_value"], 16)
prof = bytes(encp[i] ^ ((seed + 0x25*i) & 0xff) for i in range(16))
print("seed", hex(seed), "profile", prof)
def flag(name, n):
    enc = read(sym[name]["st_value"], n)
    return bytes(enc[i] ^ ((0xa5 + 7*i) & 0xff) ^ prof[i & 15] for i in range(n)).decode(errors="replace")
print("REAL :", flag("ENC_FLAG_REAL", 0x22 + 5))
print("DECOY:", flag("ENC_FLAG_DECOY", 0x22))
