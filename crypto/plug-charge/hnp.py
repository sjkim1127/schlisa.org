from common import *
from fpylll import IntegerMatrix, LLL, BKZ
T,K=load()
L=[t for t in T if t['iss']=='CPO-LEGACY-01']
Q=K['CPO-LEGACY-01']
def hnp(bits, lsb=0, N=None):
    # k_i = (u_i + t_i d) mod n, with k_i = 2^lsb * k', k' < 2^bits  (k' ~ unknown)
    S=L[:N]
    m=len(S); B=2**bits
    inv=pow(2**lsb,-1,n)
    tt=[];uu=[]
    for t in S:
        r,s=parse(t); si=pow(s,-1,n)
        tt.append(r*si*inv%n); uu.append(H(msg(t))*si*inv%n)
    # k'_i - t_i d - u_i = 0 mod n ; center: k'_i - B/2
    M=IntegerMatrix(m+2,m+2)
    for i in range(m): M[i,i]=n*1
    for i in range(m): M[m,i]=tt[i]
    for i in range(m): M[m+1,i]=uu[i]-B//2
    # scale
    # basis: rows ; use scaled version
    W=B  # weights
    M=IntegerMatrix(m+2,m+2)
    for i in range(m): M[i,i]=n*W
    for i in range(m): M[m,i]=tt[i]*W
    M[m,m]=1
    for i in range(m): M[m+1,i]=(uu[i]-B//2)*W
    M[m+1,m+1]=n  # scale embedding
    M[m+1,m+1]=B
    LLL.reduction(M); BKZ.reduction(M,BKZ.Param(20))
    for row in range(m+2):
        v=M[row]
        if abs(v[m+1])==B:
            for sg in (1,-1):
                d=(sg*v[m])%n
                if mul(d)==Q: return d
                d=(-sg*v[m])%n
                if mul(d)==Q: return d
    return None
if __name__=="__main__":
    for lsb in (0,):
      for bits in range(250,150,-8):
        d=hnp(bits,lsb); print(bits,d)
        if d: break
