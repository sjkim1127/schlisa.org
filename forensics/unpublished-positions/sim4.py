import struct, collections, csv, itertools, sys
from sim import parse, rhe

def run(path, o):
    ver, day, banks, bal, cur, recs = parse(path)
    rm = o.get('round','he')
    EXP=o.get('exp')
    def value(c, amt):
        _, e, r = cur[c]
        if EXP is not None: e=EXP[c]
        num=amt*r; den=10**e*10**4
        q, rem = divmod(num, den)
        if rm=='he': return rhe(num,den)
        if rm=='hu': return q+(1 if 2*rem>=den else 0)
        return q
    pay={}; queue=[[] for _ in banks]
    def keyf(p): return (-p['prio'], p['seq'])
    cmp_ge = o.get('cmp','ge')=='ge'
    depthcap = o.get('depth', 99)
    wlm = o.get('wl','fifo')
    LIM=o.get('lim',0)
    def release(b):
        wl = collections.deque([(b,0)]); inl={b}
        while wl:
            x,d = wl.popleft() if wlm=='fifo' else wl.pop()
            if o.get('visited')!='yes': inl.discard(x)
            while queue[x]:
                h=queue[x][0]
                if (bal[x]+LIM>=h['val']) if cmp_ge else (bal[x]+LIM>h['val']):
                    queue[x].pop(0); bal[x]-=h['val']; bal[h['rcv']]+=h['val']; h['st']='S'
                    if d+1<=depthcap and h['rcv'] not in inl:
                        if o.get('front')=='yes': wl.appendleft((h['rcv'],d+1))
                        else: wl.append((h['rcv'],d+1))
                        inl.add(h['rcv'])
                else: break
    TT=o.get('T'); TM=o.get('TM')
    for t,p in recs:
        tm_=struct.unpack_from('<II',p,0)[1]
        if TT is not None and t!=4 and tm_>=TT:
            if TM=='skip': continue
        if t==1:
            seq,tms,s,r,c,pr,amt,op = struct.unpack('<IIBBBBQH',p)
            mp_=o.get('imap')
            if mp_: s=mp_[s]; r=mp_[r]
            if o.get('cmap'): c=o['cmap'][c]
            if o.get('pmap'): pr=o['pmap'][pr]
            h=dict(seq=seq,snd=s,rcv=r,cur=c,prio=pr,amt=amt,val=value(c,amt),st='Q',op=op,cur0=c)
            pay[seq]=h; queue[s].append(h); queue[s].sort(key=keyf)
            if o.get('payrel','yes')=='yes' and not (TT is not None and TM=='norel' and tm_>=TT): release(s)
        elif t==2:
            seq,tms,ref,c,amt,op = struct.unpack('<IIIBQH',p); h=pay.get(ref)
            if h and o.get('sameop')=='ign' and h['op']==op: h=None
            if h and h['st']=='Q':
                if o.get('amhead')=='yes': h=queue[h['snd']][0]
                am=o.get('amsem','repl')
                if o.get('amcur')=='keep': c=h['cur']
                if am=='curonly': amt=h['amt']
                elif am=='add': amt=h['amt']+amt
                elif am=='ratio': pass
                oldc=h['cur']
                h['cur']=c; h['amt']=amt; h['val']=value(c,amt)
                if am=='krw': h['val']=amt
                if am=='origexp':
                    e_old=cur[h['cur0']][1]; h['val']=rhe(amt*cur[c][2],10**e_old*10**4)
                if am in ('oldexp','oldexp_hu','oldexp_fl'):
                    e_old=cur[oldc][1]; r_new=cur[c][2]; num=amt*r_new; den=10**e_old*10**4
                    q,rem=divmod(num,den)
                    h['val']= rhe(num,den) if am=='oldexp' else (q+(1 if 2*rem>=den else 0) if am=='oldexp_hu' else q)
                if am=='oldrate':
                    e_new=cur[c][1]; r_old=cur[oldc][2]; h['val']=rhe(amt*r_old,10**e_new*10**4)
                if o.get('amend')=='back':
                    queue[h['snd']].remove(h); h['seq']=seq; queue[h['snd']].append(h)
                queue[h['snd']].sort(key=keyf)
                if o.get('amrel','yes')=='yes': release(h['snd'])
            elif h and h['st']=='S' and o.get('amset')=='delta':
                nv=value(c,amt); dv=nv-h['val']
                if dv>0 and bal[h['snd']]>=dv: bal[h['snd']]-=dv; bal[h['rcv']]+=dv; h['val']=nv
                elif dv<0 and bal[h['rcv']]>=-dv: bal[h['snd']]-=dv; bal[h['rcv']]+=dv; h['val']=nv
        elif t==3:
            seq,tms,ref,op = struct.unpack('<IIIH',p); h=pay.get(ref)
            if h and o.get('sameop')=='ign' and h['op']==op: h=None
            if h and h['st']=='Q':
                if o.get('canhead')=='yes': h=queue[h['snd']][0]
                queue[h['snd']].remove(h); h['st']='C'
                if o.get('canrel','yes')=='yes': release(h['snd'])
            elif h and h['st']=='S' and o.get('canset')=='rev':
                if bal[h['rcv']]>=h['val']:
                    bal[h['rcv']]-=h['val']; bal[h['snd']]+=h['val']; h['st']='C'
                    if o.get('canrel2','yes')=='yes': release(h['snd'])
        elif t==4:
            if o.get('cutsweep')=='yes':
                for x in range(len(banks)): release(x)
            for q in queue: q.clear()
    return banks, bal


import multiprocessing as mp
PUB=[int(r['closing_balance_krw']) for r in csv.DictReader(open('files/eod_positions_20261109.csv'))]
def work(o):
    _,b=run('files/journal_20261109.rtgj',o)
    return sum(a==c for a,c in zip(b,PUB)), o
if __name__=='__main__':
    grid=dict(round=['he','hu','fl'],cmp=['ge','gt'],depth=[1,2,3,99],wl=['fifo','lifo'],payrel=['yes','no'],amend=['keep','back'],amcur=['apply','keep'],
              sameop=['no','ign'],amrel=['yes','no'],canrel=['yes','no'],amset=['no','delta'],canset=['no','rev'],cutsweep=['no','yes'])
    keys=list(grid)
    combos=[dict(zip(keys,c)) for c in itertools.product(*[grid[k] for k in keys])]
    best=0
    with mp.Pool(6) as pool:
        for i,(m,o) in enumerate(pool.imap_unordered(work,combos,chunksize=20)):
            if m>0: print('MATCHES',m,o,flush=True)
            if i%2000==0: print('progress',i,flush=True)
    print('done',len(combos),flush=True)
