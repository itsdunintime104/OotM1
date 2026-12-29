import re,fixes
def guard(s,have):
    def r(m):
        sl=re.search(r'_c25\)\._m0\[(\d+)\]\.(\w)',m[0]); return m[2] if 4*int(sl[1])+'xyzw'.index(sl[2]) in have else m[0]
    return fixes.G.sub(r,s)
