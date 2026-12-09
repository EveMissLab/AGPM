"""W17 UNTRUSTED producer geometry. Exact directional W3 mesh-tube transfer.

W17 inherits W15 verified source partition, polygon and 677 motion witnesses;
NOT an independent search for any geometric placement or a Moser optimum.
"""
from __future__ import annotations
from fractions import Fraction as F
from math import isqrt, lcm

SCHEMA = 'agpm-moser-w17-directional-source-tube-transfer-v1'
SCOPE = 'W15_FULL_PLACEMENTS_AND_W16_CLOSED_SOURCE_CLASSIFICATION_CONDITIONAL_TRANSFER'
PARENT_W15_SHA = '0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
PARENT_W16_SHA = 'ed35914a866e6dfd7e230951c200ce51af3eccad96c3a0fc89f1ea1a2b2732d3'
PARENT_W16_COMMIT = 'e0037d5813285ec48d8a7848bd0d2bd17a0c6512'
PARENT_W15_COMMIT = '9e64fad1888f9cbed5219621ba77566cb9970314'
OLD_AREA = '103114548886277081952852569/28134997093449142307389440'
BASE_NORMALS = ((F(0),-F(1)),(F(1),-F(1)),(F(1),F(0)),
                (F(1),F(1)),(F(0),F(1)),(-F(1),F(1)),
                (-F(1),F(0)),(-F(1),-F(1)))
TILTS=(0,12,0,0,0,0,0,-1)
SUPPORT_BASE=(57169,128417,73433,128817,57617,128905,73521,128457)
PARENT_EROSION=2190
DEN=65536
NOTE=('Conditional-on-verified-W15 full 677-path SE2 motion ledger and W16 complete '
      'closed set-valued nearest-rounding source classification. New facetwise '
      'mesh support error uses rotation-invariant Euclidean chord deviation 1/4 '
      'plus Euclidean grid rounding radius sqrt(2)/8, times |normal|_2. '
      'Both sqrt(2) and normal length have exact rational upper square checks. '
      'This is a proof-preserving shrink of the W15 '
      '8-halfplane cover without changing its angle or translation witnesses. '
      'The source gamma->net analytic bridge is explicitly documented, not '
      'Lean/Coq-checked. Standalone W17 checker accepts only a conditional '
      'transfer: W15 upstream original receipt and Git ancestry must be '
      'independently replayed in the Windows parent gate. No optimum or '
      'competitive new Moser bound is claimed.')


def parent_geometry():
    normals=tuple((x-F(k,32768)*y,y+F(k,32768)*x) for (x,y),k in zip(BASE_NORMALS,TILTS))
    rhs=tuple(F(h,DEN)-F(PARENT_EROSION,DEN) for h in SUPPORT_BASE)
    return normals,rhs


def norm_upper(n,bits=12):
    """Minimum rational upper bound sqrt(nx²+ny²) on denominator D=LCM*2**bits."""
    a,b=n
    scale=lcm(a.denominator,b.denominator)*(1<<bits)
    x=int(a*scale);y=int(b*scale)
    m=isqrt(x*x+y*y)
    if m*m<x*x+y*y:m+=1
    return m,scale,F(m,scale)


def dot(a,b):return a[0]*b[0]+a[1]*b[1]


def intersection(n,h,m,k):
    d=n[0]*m[1]-n[1]*m[0]
    if not d:raise ValueError('parallel supporting lines')
    return ((h*m[1]-n[1]*k)/d,(n[0]*k-h*m[0])/d)


def polygon(normals,rhs):
    """Exact 8-active-facet bounded strictly convex halfplane intersection."""
    pts=tuple(intersection(normals[i-1],rhs[i-1],normals[i],rhs[i]) for i in range(8))
    for i,n in enumerate(normals):
        if dot(n,pts[i])!=rhs[i] or dot(n,pts[(i+1)%8])!=rhs[i]:
            raise ValueError('support facet lost its adjacent vertices')
        if any(dot(n,p)>rhs[i] for p in pts):
            raise ValueError('one vertex escaped a halfplane')
    for i in range(8):
        a,b,c=pts[(i-1)%8],pts[i],pts[(i+1)%8]
        x=(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
        if x<=0:raise ValueError('non-strictly convex polygon')
    area=sum((x*pts[(i+1)%8][1]-y*pts[(i+1)%8][0] for i,(x,y) in enumerate(pts)),F(0))/2
    if area<=0:raise ValueError('nonpositive area')
    return pts,area


def derive(bits=12):
    if type(bits) is not int or bits not in (4,12):raise ValueError('W17 fixed rational upper-norm grids are 4 or 12 bits')
    normals,old_rhs=parent_geometry()
    bounds=[];new_rhs=[]
    rho_scale=1<<bits
    rho_numer=isqrt(2*rho_scale*rho_scale)
    if rho_numer*rho_numer<2*rho_scale*rho_scale:rho_numer+=1
    rho=F(rho_numer,rho_scale)
    for n,h in zip(normals,old_rhs):
        m,scale,upper=norm_upper(n,bits)
        sqnorm=n[0]**2+n[1]**2
        old_pad=F(1,2)*(abs(n[0])+abs(n[1]))
        new_pad=(F(1,4)+rho/8)*upper
        delta=old_pad-new_pad
        if not (F(0)<delta and upper*upper>=sqnorm):raise ValueError('bad rational support tightening')
        new_rhs.append(h-delta)
        bounds.append({'scale':scale,'integer_upper':m,'upper_norm_exact':str(upper),
                       'norm_squared_exact':str(sqnorm),
                       'old_padding_exact':str(old_pad),'new_padding_exact':str(new_pad),
                       'facet_saving_exact':str(delta),'new_rhs_exact':str(h-delta)})
    poly0,area0=polygon(normals,old_rhs)
    poly1,area1=polygon(normals,tuple(new_rhs))
    if str(area0)!=OLD_AREA or not area1<area0:
        raise ValueError('W15 old shape/area drift or no proved improvement')
    return {'normals':normals,'old_rhs':old_rhs,'new_rhs':tuple(new_rhs),
            'facet_bounds':bounds,'rho_scale':rho_scale,'rho_integer_upper':rho_numer,'rho_exact':str(rho),'old_polygon':poly0,'new_polygon':poly1,
            'old_area':area0,'new_area':area1}
