"""Build the capital S for the YuhShi wordmark (owner, 2026-12-03): Figtree Bold 'S' with the wordmark's rounded
corners (radius 14 units), placed where the lowercase s was with the same gaps; the letters after it move right."""
import math, re, sys
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import decomposeQuadraticSegment

FONT = sys.argv[1]
R = 14.0
f = TTFont(FONT); gs = f.getGlyphSet(); glyph = gs[f.getBestCmap()[ord('S')]]

class Rec:
    def __init__(self): self.contours = []; self.cur = None
    def moveTo(self, p): self.cur = {'start': p, 'segs': []}; self.last = p
    def lineTo(self, p): self.cur['segs'].append(('L', self.last, p)); self.last = p
    def qCurveTo(self, *pts):
        if pts[-1] is None: raise SystemExit('closed off-curve contour not handled')
        for c, e in decomposeQuadraticSegment(pts):
            self.cur['segs'].append(('Q', self.last, c, e)); self.last = e
    def curveTo(self, *pts): raise SystemExit('cubic not expected')
    def closePath(self):
        if self.last != self.cur['start']: self.cur['segs'].append(('L', self.last, self.cur['start']))
        self.contours.append(self.cur['segs']); self.cur = None
    endPath = closePath
    def addComponent(self, *a): raise SystemExit('component')

rec = Rec(); glyph.draw(rec)

def sub(a, b): return (a[0]-b[0], a[1]-b[1])
def norm(v): l = math.hypot(*v); return (v[0]/l, v[1]/l) if l else (0, 0)
def qpt(p0, c, p1, t): return ((1-t)**2*p0[0]+2*(1-t)*t*c[0]+t*t*p1[0], (1-t)**2*p0[1]+2*(1-t)*t*c[1]+t*t*p1[1])
def qsplit(p0, c, p1, t):
    a = (p0[0]+(c[0]-p0[0])*t, p0[1]+(c[1]-p0[1])*t); b = (c[0]+(p1[0]-c[0])*t, c[1]+(p1[1]-c[1])*t)
    m = (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
    return ('Q', p0, a, m), ('Q', m, b, p1)
def seglen(s):
    if s[0] == 'L': return math.dist(s[1], s[2])
    pts = [qpt(s[1], s[2], s[3], i/40) for i in range(41)]
    return sum(math.dist(pts[i], pts[i+1]) for i in range(40))
def tan_end(s): return norm(sub(s[-1], s[-2]))
def tan_start(s): return norm(sub(s[2], s[1]))
def t_at(s, d, from_end):
    """Parameter at arc length d from the start (or end)."""
    if s[0] == 'L':
        L = seglen(s); return (1 - d/L) if from_end else d/L
    acc = 0; prev = qpt(s[1], s[2], s[3], 1.0 if from_end else 0.0)
    for i in range(1, 401):
        t = 1 - i/400 if from_end else i/400
        p = qpt(s[1], s[2], s[3], t); acc += math.dist(prev, p); prev = p
        if acc >= d: return t
    return 0.5
def cut(s, t, keep):
    if s[0] == 'L':
        p = (s[1][0]+(s[2][0]-s[1][0])*t, s[1][1]+(s[2][1]-s[1][1])*t)
        return ('L', s[1], p) if keep == 'head' else ('L', p, s[2])
    a, b = qsplit(s[1], s[2], s[3], t)
    return a if keep == 'head' else b

out = []
for segs in rec.contours:
    n = len(segs); res = list(segs); fillets = {}
    for i in range(n):
        a, b = res[i], res[(i+1) % n]
        ta, tb = tan_end(a), tan_start(b)
        ang = math.degrees(math.acos(max(-1, min(1, ta[0]*tb[0]+ta[1]*tb[1]))))
        if ang > 20: fillets[i] = ang
    for i, ang in fillets.items():
        d = min(R*math.tan(math.radians(ang)/2), seglen(res[i])*0.45, seglen(res[(i+1) % n])*0.45)
        a, b = res[i], res[(i+1) % n]
        corner = a[-1]
        a2 = cut(a, t_at(a, d, True), 'head'); b2 = cut(b, t_at(b, d, False), 'tail')
        res[i] = a2; res[(i+1) % n] = b2
        fillets[i] = ('Q', a2[-1], corner, b2[1])
    contour = []
    for i in range(n):
        contour.append(res[i])
        if isinstance(fillets.get(i), tuple): contour.append(fillets[i])
    out.append(contour)

xs = [p[0] for c in out for s in c for p in s[1:]]
minx = min(xs)
X0 = float(sys.argv[2])  # where the left edge goes in wordmark units
def T(p): return (round(p[0]-minx+X0, 1), round(-p[1], 1))
d = []
for c in out:
    # rotate so the contour starts at the end of the last segment
    d.append('M%.1f %.1f' % T(c[0][1]))
    for s in c:
        if s[0] == 'L': d.append('L%.1f %.1f' % T(s[2]))
        else: d.append('Q%.1f %.1f %.1f %.1f' % (*T(s[2]), *T(s[3])))
    d.append('Z')
xs2 = [T(p)[0] for c in out for s in c for p in s[1:]]
print(''.join(d))
print('width', round(max(xs2)-min(xs2), 1), 'bounds', min(xs2), max(xs2), file=sys.stderr)
