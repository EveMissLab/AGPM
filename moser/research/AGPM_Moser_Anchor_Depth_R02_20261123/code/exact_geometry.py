"""R02 finite examples only. Not a proof of Moser optimality.

All geometric decisions in this module use fractions.Fraction, never float.
"""
from fractions import Fraction as Q

def pt(x, y):
    return (Q(x), Q(y))

T = (pt(0, 0), pt(Q(1, 2), 0), pt(Q(1, 2), Q(1, 2)))
S = (pt(Q(-1, 2), 0), pt(Q(1, 2), 0))
RECT = (pt(Q(-1, 2), 0), pt(Q(1, 2), 0), pt(Q(1, 2), Q(1, 2)), pt(Q(-1, 2), Q(1, 2)))

def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

def hull(points):
    p = sorted(set(points))
    if len(p) < 2:
        return tuple(p)
    low = []
    for x in p:
        while len(low) >= 2 and cross(low[-2], low[-1], x) <= 0:
            low.pop()
        low.append(x)
    upper = []
    for x in reversed(p):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], x) <= 0:
            upper.pop()
        upper.append(x)
    return tuple(low[:-1] + upper[:-1])

def area(points):
    p = hull(points)
    if len(p) < 3:
        return Q(0)
    return abs(sum(x[0]*y[1] - x[1]*y[0] for x,y in zip(p,p[1:]+p[:1]))) / 2

def scale(points, k):
    k = Q(k)
    return tuple((k*x, k*y) for x,y in points)

def norm2(p):
    return p[0]*p[0] + p[1]*p[1]

def squared_distance(a, b):
    return norm2((a[0]-b[0], a[1]-b[1]))

def anchor_bounds(points):
    """If convex hull(T ∪ points) has area A, all its points satisfy anchor bounds."""
    h = hull(T + tuple(points))
    a = area(h)
    return all(abs(y) <= 4*a and abs(x-Q(1,2)) <= 4*a for x,y in h)

def inside_convex(point, vertices):
    p = hull(vertices)
    if len(p)<3:
        raise ValueError('strictly two-dimensional convex polygon required')
    return all(cross(p[i],p[(i+1)%len(p)],point)>=0 for i in range(len(p)))

