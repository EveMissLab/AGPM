from fractions import Fraction as F
s=F(133,820); h2=F(979667,1000000)
pi_lo=F(314159265,10**8); pi_hi=F(314159266,10**8)
atan_lo=s-s**3/3+s**5/5-s**7/7; atan_hi=s-s**3/3+s**5/5
chi_lo,chi_hi=2*atan_lo,2*atan_hi
def ok(tdeg):
    t_hi=F(tdeg)/180*pi_hi
    a1=chi_lo-t_hi; a2=pi_lo/6-chi_hi
    if not(a1>0 and a2>0): return False
    c1=1-a1**2/2+a1**4/24; c2=1-a2**2/2+a2**4/24
    return c1<h2 and c2<h2
for t in ["6.85","6.851","6.8515","6.8518","6.8519","6.852"]:
    print(t, ok(F(t)))
