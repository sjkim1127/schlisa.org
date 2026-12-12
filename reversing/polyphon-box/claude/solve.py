# usage: python3 -I solve.py <polyphon_box> <roll.dat> <outdir>
# Re-implements polyphon_box with the block-permutation bug fixed (inverse perm),
# verifies all 4 track integrity hashes, writes clean per-track WAVs and the binary-style mix.
import sys,struct,numpy as np,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from poly import load_tables,run_vm,render_track
from mix import post
binp,roll,outd=sys.argv[1:4]
tables=load_tables(binp); r=open(roll,'rb').read()
crc=struct.unpack('<4I',r[24:40]); fs=struct.unpack('<I',r[16:20])[0]
progs=[r[40+64*t:40+64*(t+1)] for t in range(4)]; data=r[296:]
def wav(path,x,rate):
    x=np.asarray(x,dtype='<i2').tobytes()
    open(path,'wb').write(b'RIFF'+struct.pack('<I',36+len(x))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,1,rate,rate*2,2,16)+b'data'+struct.pack('<I',len(x))+x)
tr=[]
for t in range(4):
    R=run_vm(progs[t],t,tables[0])
    out,h,dec=render_track(data[t*0x14000:(t+1)*0x14000],progs[t],t,tables,R,fixperm=True)
    print(f'track {t}: hash {h:08x} stored {crc[t]:08x} {"OK" if h==crc[t] else "MISMATCH"}')
    wav(f'{outd}/track{t}_clean_{fs}.wav',out,fs); tr.append(out)
wav(f'{outd}/mix_binary_style_fixed.wav',post(tr,np.cos),fs//2)
