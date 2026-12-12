# fixroll.py polyphon_box roll.dat out_roll.dat : reorder blocks so the binary's perm() reads the right blocks
import sys,struct
sys.path.insert(0,'/home/claude/work/polyphon-box/scripts')
from poly import load_tables,run_vm,perm
binp,roll,out=sys.argv[1:4]
tb=load_tables(binp); r=bytearray(open(roll,'rb').read()); data=r[296:]
new=bytearray(data)
for t in range(4):
    R=run_vm(bytes(r[40+64*t:104+64*t]),t,tb[0]); Rb=struct.pack('<I',R[0])
    P=[perm(i,Rb) for i in range(512)]; inv=[0]*512
    for i,p in enumerate(P): inv[p]=i
    base=t*0x14000
    for i in range(512):
        new[base+P[i]*160:base+P[i]*160+160]=data[base+inv[i]*160:base+inv[i]*160+160]
open(out,'wb').write(bytes(r[:296])+bytes(new)); print(len(data))
