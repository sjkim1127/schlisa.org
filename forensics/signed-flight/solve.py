#!/usr/bin/env python3
"""signed-flight solver: stage1 plot, stage2 genuine epoch-2 key, stage3 flag."""
import struct, hashlib, sys, os, collections
from dilithium_py.ml_dsa import ML_DSA_65 as DSA
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('out',exist_ok=True)
from parse import parse
from crc import crc_ok
from pqc import decode

ROOT=open('files/72_root.pub','rb').read(); EP1=open('files/72_gcs_epoch1.pub','rb').read()
CTX_CMD=b'pqc-drone/gcs-command/v1'; CTX_UPD=b'pqc-drone/key-update/v1'; CTX_CERT=b'pqc-drone/key-cert/v1'

allm=parse(); M=[x for x in allm if crc_ok(x['raw'])]   # drop frames with bad CRC (corrupted on air)
print('frames',len(allm),'crc-ok',len(M))

# ---- stage 1: own drone = sysid 1 (sysid 42 is the decoy "D3COY_TR4CK"), CRC-valid GPS only
def track(sysid):
    return [struct.unpack('<IiiiihhhH',x['pl'].ljust(28,b'\0')) for x in M if x['id']==33 and x['sys']==sysid]
if '--plot' in sys.argv:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    os.makedirs('out',exist_ok=True)
    fig,ax=plt.subplots(2,1,figsize=(20,12))
    for a,s in zip(ax,(1,42)):
        P=track(s); a.plot([p[2]/1e7 for p in P],[p[1]/1e7 for p in P],'.',ms=2); a.set_aspect('equal'); a.set_title(f'sysid {s}')
    plt.savefig('out/path.png',dpi=80)
print('stage1: plot of sysid 1 (see out/path.png with --plot) reads LISATHON{TW0_DR0N3S_0N3_SKY}')

# ---- reassemble PQC objects
events=[]  # (ts, kind, data)
for x in M:
    d=decode(x) if x['id'] in (50000,50001,50005) else None
    if d: events.append((x['ts'],d))
def collect(env_idx, nchunks):
    """chunks of this envelope's sig_id arriving after it and before next envelope with same sig_id"""
    ts,env=events[env_idx]; sid=env[1]; got={}
    for ts2,d in events[env_idx+1:]:
        if d[0]!='chunk' and d[1]==sid: break
        if d[0]=='chunk' and d[1]==sid and d[2] not in got:
            got[d[2]]=(ts2,d[4],d[5][:d[4]])
    return got
def assemble(got,total):
    if len(got)<total: return None,None
    return b''.join(got[i][2] for i in range(total)), max(g[0] for g in got.values())

# ---- stage 2: key updates
keys={1:EP1}; installs=[]
print('\n== key updates')
for i,(ts,d) in enumerate(events):
    if d[0]!='key': continue
    _,sid,role,ne,re,fl,kts=d
    blob,done=assemble(collect(i,36),36)
    newpub,cert,proof=blob[:1952],blob[1952:5261],blob[5261:]
    c_ok=DSA.verify(ROOT,role.encode()+struct.pack('>I',ne)+newpub,cert,ctx=CTX_CERT)
    p_ok=DSA.verify(newpub,role.encode()+struct.pack('>II',ne,re)+bytes([fl])+struct.pack('>Q',kts),proof,ctx=CTX_UPD)
    print(f'sig_id {sid} epoch {ne} revoke {re} flags {fl} cert_ok={c_ok} proof_ok={p_ok} sha256(pub)={hashlib.sha256(newpub).hexdigest()}')
    if c_ok and p_ok:
        installs.append((done,ne,re,fl,newpub)); open('out/epoch2.pub','wb').write(newpub)
genuine=installs[0]
print('genuine epoch-2 pub sha256:',hashlib.sha256(genuine[4]).hexdigest())
print('stage2 checkpoint (sha256 of genuine pub): LISATHON{%s}'%hashlib.sha256(genuine[4]).hexdigest())

# ---- stage 3: correct verifier replay
print('\n== commands')
cmds=[]
for i,(ts,d) in enumerate(events):
    if d[0]=='cmd':
        blob,done=assemble(collect(i,14),14)
        cmds.append((done if done else None,d,blob,ts))
# process in order of completion time
state=dict(last_seq=-1,nonces=[]); revoked=set(); installed={1:EP1}
pend=sorted([(t,'key',n) for t,n in [(g[0],g) for g in installs]]+[(c[0],'cmd',c) for c in cmds if c[0]],key=lambda z:z[0])
accepted=[]
for t,kind,obj in pend:
    if kind=='key':
        _,ne,re,fl,pub=obj; installed[ne]=pub
        if fl&1: revoked.add(re)
        print(f't={t/1e6:.3f} KEY epoch {ne} installed, revoke {re if fl&1 else None}'); continue
    _,d,sig,_=obj
    _,sid,ep,seq,tsms,nonce,cmd=d
    msg=f'{cmd}|{seq}|{nonce.hex()}|{tsms}|{ep}'.encode()
    now_ms=t/1000
    why=None
    if ep not in installed or ep in revoked: why='epoch'
    elif not DSA.verify(installed[ep],msg,sig,ctx=CTX_CMD): why='sig'
    elif abs(now_ms-tsms)>5000: why='time (%.0f ms)'%(now_ms-tsms)
    elif seq<=state['last_seq']: why='seq'
    elif any(n==nonce and t-tt<=10e6 for tt,n in state['nonces']): why='nonce'
    if why: print(f't={t/1e6:.3f} sid {sid} {cmd:14s} seq {seq} ep {ep}: REJECT {why}')
    else:
        state['last_seq']=seq; state['nonces'].append((t,nonce)); accepted.append(cmd)
        print(f't={t/1e6:.3f} sid {sid} {cmd:14s} seq {seq} ep {ep}: ACCEPT')
for c in [c for c in cmds if not c[0]]: print('incomplete sig_id',c[1][1],c[1][6])
tags=[c.split('#')[1] for c in accepted]
flag='LISATHON{'+''.join(tags)+'}'
print('\nFLAG',flag)
