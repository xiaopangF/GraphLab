"""Find a hundredth-grid candidate. Floating point search is only exploratory.
The final candidate is separately verified by certificate.py using fractions.
"""
def drops(a,b):
    w=[0,0,a,b,100,100]
    for d in (3,4,5):
        for r in range(2,d+1):
            yield w[d]+d*(w[r]-w[r-1]),w[d]+d*w[r]
def grid():
    # For fixed q, q^-A + q^-B is convex in neighbor counts, so pure
    # profiles suffice during optimization. The certificate checks mixtures.
    high=1.01
    for a in range(1,101):
        for b in range(a,101):
            pairs=list(drops(a,b))
            def ok(q):
                return all(q**(-x)+q**(-y)<=1 for x,y in pairs)
            if not ok(high):continue
            lo,hi=1.,high
            for _ in range(42):
                q=(lo+hi)/2
                if ok(q):hi=q
                else:lo=q
            if hi<high:
                high=hi; best=(a,b)
    return best,high
if __name__=='__main__':
    w,q=grid()
    print('weights in hundredths:',w,'per-vertex estimate:',q**100)
