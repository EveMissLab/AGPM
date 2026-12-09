"""W18 UNTRUSTED producer-side exact Cayley angle-dependent quantization bound.

The W17 Euclidean error term is universally rotation safe. This optional
refinement is sound ONLY when the externally checked W15 parent selects every
path's Cayley cell from the declared four-element subset; this is a separately
verified antecedent in the W18 Windows parent gate. No all-angle claim.
"""
from __future__ import annotations
from fractions import Fraction as F
from itertools import product
from . import moser_w17_core as w17

SCHEMA = 'agpm-moser-w18-angle-resolved-quantization-v1'
SCOPE = 'CONDITIONAL_W15_VERIFIED_SELECTED_CELLS_W17_SUPPORT_TRANSFER'
PARENT_W17_REPLAY_SHA = '90aaf5455a731c60a391423985798e7cef21ed9ac49968cc8bc76091e71e1632'
PARENT_W15_REPLAY_SHA = '0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
PARENT_W16_REPLAY_SHA = 'ed35914a866e6dfd7e230951c200ce51af3eccad96c3a0fc89f1ea1a2b2732d3'
PARENT_W17_COMMIT = 'ab0c62366e88c09077f63ebb8f509d0b345c2564'
PARENT_MAIN_SHA = {'complete_directional_mesh_tubes':
                   'a6863a284940d9414fdb7924a7512f66daf8119bccfc346e071bb574eec92503',
                   'budget_40_directional_prefix':
                   'c3748b38829177fb7abd839375e055d1474046db158e8be354d1ed99eef4a4ef'}
# Angle cells are an EXACT source-verified W15 antecedent, not a new search catalog.
ANGLE_CELLS = ((0,F(-7,16384),F(1,16384),1),
               (8,F(16377,16384),F(1,16384),1),
               (16,F(-12295,16384),F(1,16384),1),
               (24,F(12281,16384),F(1,16384),1))
FULL_USAGE = {'0':495,'8':170,'16':6,'24':6}
PREFIX_USAGE = {'0':33,'8':6,'16':1}
NOTE = ('Exact two-variable-coordinate rounding box projected after SE2 Cayley '
        'rotation, uniform only over four W15-selected angle cells; each facet '
        'uses a certified upper bound on abs(n dot R e_x)+abs(n dot R e_y), '
        'proved by four sign-wise rational quadratics on every closed cell. '
        'A W17 directional error/shape certificate is independently checked. '
        'W15 original all-677 motion receipt, exact angle-use subset and W17 '
        'Git ancestry are EXTERNAL Windows-parent-gate antecedents. '
        'Unconditional parent replay, mathematical optimum, competitive '
        'new Moser record, Lean/Coq check and all SO2 angles are NOT claimed.')


def quadratic_min(a,b,c,lo,hi):
    """Minimum of a*t^2+b*t+c on CLOSED rational [lo,hi]."""
    vals=[(a*lo*lo+b*lo+c,lo),(a*hi*hi+b*hi+c,hi)]
    if a>0:
        x=-b/(2*a)
        if lo<=x<=hi: vals.append((a*x*x+b*x+c,x))
    return min(vals)


def rows(n,K):
    """For each sign pair, demand K*(1+t²) >= signed coordinate sum.

    W1=nx*(1-t²)+2*ny*t; W2=ny*(1-t²)-2*nx*t.
    Then abs(W1)+abs(W2)=max_{s1,s2 in {+-1}} s1*W1+s2*W2.
    """
    nx,ny=n
    for idx,center,radius,hand in ANGLE_CELLS:
        if hand!=1:raise ValueError('not SE2')
        lo,hi=center-radius,center+radius
        for s1,s2 in product((-1,1),repeat=2):
            alpha=s1*nx+s2*ny
            beta=2*(s1*ny-s2*nx)
            v,x=quadratic_min(K+alpha,-beta,K-alpha,lo,hi)
            yield idx,s1,s2,x,v


def all_nonnegative(n,K):
    return all(value>=0 for _,_,_,_,value in rows(n,K))


def exact_grid_upper(n,bits):
    if type(bits) is not int or bits not in (12,20):raise ValueError('W18 allowed grid precision 12 or 20')
    d=1<<bits
    hi=(abs(n[0])+abs(n[1]))*2*d
    hi=hi.numerator//hi.denominator+bool(hi.numerator%hi.denominator)
    lo=0
    if not all_nonnegative(n,F(hi,d)):raise ValueError('upper search range insufficient')
    while lo<hi:
        mid=(lo+hi)//2
        if all_nonnegative(n,F(mid,d)):hi=mid
        else:lo=mid+1
    K=F(lo,d)
    if lo==0:raise ValueError('zero rotating normal')
    prev=F(lo-1,d)
    negative=next(((idx,s1,s2,t,v) for idx,s1,s2,t,v in rows(n,prev) if v<0),None)
    if negative is None:raise ValueError('no precise preceding-grid counterwitness')
    return lo,K,negative


def derive(parent_w17,bits):
    if type(parent_w17) is not dict or parent_w17.get('schema')!='agpm-moser-w17-directional-source-tube-transfer-v1':
        raise ValueError('not W17 certified geometry object')
    if (bits==20)!=(parent_w17.get('transferred_paths_count')==677):
        raise ValueError('grid bits disagree with W17 full/budget profile')
    normals=tuple(tuple(F(v) for v in p) for p in parent_w17['facet_normals'])
    old_rhs=tuple(F(v) for v in parent_w17['new_rhs_exact'])
    if len(normals)!=8:raise ValueError('eight normals required')
    rows_out=[];new_rhs=[]
    rho=F(parent_w17['sqrt2_upper_exact'])
    for i,(n,h) in enumerate(zip(normals,old_rhs)):
        grid_n,M,negative=exact_grid_upper(n,bits)
        beta=F(parent_w17['rational_norm_bounds'][i]['upper_norm_exact'])
        old_padding=(F(1,4)+rho/8)*beta
        new_padding=beta/4+M/8
        saved=old_padding-new_padding
        if saved<=0:raise ValueError('nonpositive certified facet saving')
        new_h=h-saved
        new_rhs.append(new_h)
        idx,s1,s2,t,value=negative
        rows_out.append({'facet_index':i,'grid_numerator':grid_n,'angle_l1_upper_exact':str(M),
                         'chord_norm_upper_exact':str(beta),'old_error_exact':str(old_padding),
                         'new_error_exact':str(new_padding),'support_saving_exact':str(saved),
                         'new_rhs_exact':str(new_h),
                         'previous_grid_counterexample':{'cell_index':idx,'sign_x':s1,'sign_y':s2,
                                                         'parameter_exact':str(t),'negative_gap_exact':str(value)}})
    old_poly,old_area=w17.polygon(normals,old_rhs)
    new_poly,new_area=w17.polygon(normals,tuple(new_rhs))
    if not 0<new_area<old_area:raise ValueError('not a true decrease / convex polygon')
    return {'facet_bounds':rows_out,'new_rhs':tuple(new_rhs),'new_polygon':new_poly,
            'old_polygon':old_poly,'old_area':old_area,'new_area':new_area}
