"""Half section in the XZ plane. Units also define the calibrated reference image."""

WIDTH, HEIGHT = 2.8, 4.8
CENTER = 2.1
# The cross section runs from the underside of the foot to the inside of the bowl.
PATH = [(0, .028)]
def curve(a,b,c,n=8):
    x,z=PATH[-1]
    for i in range(1,n+1):
        t=i/n
        u=1-t
        PATH.append(tuple(u**3*d+3*u*u*t*p+3*u*t*t*q+t**3*r
                          for d,p,q,r in zip((x,z),a,b,c)))

curve((.28,.028),(.48,0),(.64,0),4)
curve((.728,0),(.75,.035),(.688,.068),6)
curve((.55,.125),(.137,.084),(.079,.266),10)
curve((.043,.43),(.05,1.19),(.056,1.43),8)
curve((.058,1.62),(.117,1.679),(.288,1.735),8)
curve((.719,1.877),(.97,2.21),(.97,2.811),16)
curve((.97,3.255),(.816,3.848),(.701,4.18),16)
curve((.695,4.2),(.665,4.196),(.672,4.171),6)
curve((.786,3.837),(.94,3.25),(.94,2.811),16)
curve((.94,2.248),(.702,1.948),(.277,1.801),16)
curve((.198,1.774),(.106,1.761),(0,1.761),6)
