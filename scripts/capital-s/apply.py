"""Put the capital S into every master that carries the wordmark (owner, 2026-12-03: Yuhshi becomes YuhShi; only
the s changes). The h and i after it move right by the S's extra width; the gaps around the letters stay the same."""
import re, sys, glob
S = open('/home/claude/tools/caps/S.path').read().strip()
SHIFT = 115.0  # S is 526 wide where the s was 411; the gaps before and after stay 47 and 42
LOGO_W_OLD, LOGO_W_NEW = 1193.32, round(1193.32 + SHIFT * 0.25, 2)

def subpaths(d):
    return [p for p in re.split(r'(?=M)', d) if p]
def minx(sp):
    nums = list(map(float, re.findall(r'-?\d+\.?\d*', sp))); return min(nums[0::2])
def shift(sp):
    out = []; toks = re.findall(r'[MLQZ]|-?\d+\.?\d*', sp); i = 0; cmd = None; k = 0
    res = ''
    for t in toks:
        if t in 'MLQZ': res += t; k = 0; continue
        v = float(t)
        if k % 2 == 0: v += SHIFT
        res += ('%.1f' % v) + (' ' if k % 2 == 0 else '')
        k += 1
        if k % 2 == 0 and False: pass
    return re.sub(r'(\d) (?=[MLQZ])', r'\1', res.replace(' Q', 'Q'))

def fix_path(d):
    out = []
    for sp in subpaths(d):
        x = minx(sp)
        if 1600 < x < 1700: out.append(S)          # the lowercase s
        elif x >= 2100: out.append(shift_sp(sp))   # h and i
        else: out.append(sp)
    return ''.join(out)

def shift_sp(sp):
    # rewrite each x (first of each pair) by +SHIFT, keeping the original formatting style
    parts = re.findall(r'([MLQZ])([^MLQZ]*)', sp); res = ''
    for c, args in parts:
        nums = re.findall(r'-?\d+\.?\d*', args)
        if not nums: res += c; continue
        vals = [float(n) + (SHIFT if j % 2 == 0 else 0) for j, n in enumerate(nums)]
        pairs = [('%.1f %.1f' % (vals[j], vals[j+1])) for j in range(0, len(vals), 2)]
        res += c + ' '.join(pairs)
    return res

for f in sys.argv[1:]:
    s = open(f).read()
    s = re.sub(r'(<path[^>]*d=")(M20\.0 -678\.7[^"]*)(")', lambda m: m.group(1) + fix_path(m.group(2)) + m.group(3), s)
    s = s.replace('cx="2735.0"', 'cx="%.1f"' % (2735.0 + SHIFT))
    s = s.replace('viewBox="0.00 -736.00 2866.00 748.00"', 'viewBox="0.00 -736.00 %.2f 748.00"' % (2866 + SHIFT))
    s = s.replace('width="716" height="187"', 'width="%d" height="187"' % round((2866 + SHIFT) * 716 / 2866))
    s = s.replace('viewBox="0 0 1193.32 315.00"', 'viewBox="0 0 %.2f 315.00"' % LOGO_W_NEW)
    s = s.replace('width="1193" height="315"', 'width="%d" height="315"' % round(LOGO_W_NEW))
    if 'og-image' in f:
        x = (1200 - LOGO_W_NEW * 0.563135) / 2
        s = s.replace('translate(264.000 226.306)', 'translate(%.3f 226.306)' % x)
    s = s.replace('Yuhshi', 'YuhShi')
    open(f, 'w').write(s)
    print('updated', f)
