import re,collections
MIN='1.1754943508222875079687365372222e-38'
G=re.compile(r'\((\d+)u < \(\(\*spvDescriptorSet0\.\w+_c25\)\._m0\[\d+\]\.\w >> 2u\)\) \? (\(\*spvDescriptorSet0\.\w+\)\._m0\[\d+\](?:\.\w)?|as_type<\w+>\(\(\*spvDescriptorSet0\.\w+\)\._m0\[\d+\](?:\.\w)?\)) : (?:0\.0|0u|0|as_type<\w+>\(0u?\))')
def guard(s): return G.subn(r'\2',s)
D=re.compile(r'^\s*(?:thread )?(\w+) (_\d+) = (.*);$',re.M)
def defs(s): return {m[2]:(m[1],m[3]) for m in D.finditer(s)}
def once(s): c=collections.Counter(re.findall(r'^\s*(?:\w+ )?(_\d+) = ',s,re.M)); return {k for k,v in c.items() if v==1}
INV={'>=':'<','<=':'>','>':'<=','<':'>='}
def compare(s):
    d=defs(s); o=once(s); n=0
    def rep(m):
        nonlocal n
        ty,v,ex=m.groups(); ind=m[0][:len(m[0])-len(m[0].lstrip())]
        a=re.fullmatch(r'(_\d+) \|\| (_\d+)',ex)
        if ty!='bool' or not a or a[2] not in d: return m[0]
        nb=re.fullmatch(r'isnan\((.+)\)',d[a[2]][1]); l=d.get(a[1])
        if not nb or not l: return m[0]
        a2=re.fullmatch(r'(_\d+) \|\| (_\d+)',l[1])
        if not a2 or a2[1] not in d or a2[2] not in d: return m[0]
        na=re.fullmatch(r'isnan\((.+)\)',d[a2[2]][1]); c=re.fullmatch(r'(\S+) (>=|<=|>|<) (\S+)',d[a2[1]][1])
        if not na or not c or {na[1],nb[1]}!={c[1],c[3]}: return m[0]
        if not {x for x in (a[1],a[2],a2[1],a2[2])}<=o: return m[0]
        n+=1; return f'{ind}bool {v} = !({c[1]} {INV[c[2]]} {c[3]});'
    return D.sub(rep,s),n
def flush(s,every=False):
    d=defs(s); o=once(s); n=0; F={}
    for v,(ty,ex) in d.items():
        m=re.fullmatch(r'(_\d+) \? 0\.0 : (\S+)',ex)
        if m and v in o and m[1] in d:
            t=re.fullmatch(r'(\S+) < '+re.escape(MIN),d[m[1]][1])
            if t and (t[1]==f'abs({m[2]})' or d.get(t[1],('',''))[1]==f'abs({m[2]})'): F[v]=m[2]
    def big(x):
        try: return abs(float(x))>=1.2e-38
        except ValueError: return False
    if every:
        for v,x in F.items():
            s,k=re.subn(rf'(float {v} = )_\d+ \? 0\.0 : \S+;',rf'\g<1>{x};',s); n+=k
        return s,n
    def rep(m):
        nonlocal n
        a,op,b=m[2],m[3],m[4]
        if a in F and big(b): n+=1; a=F[a]
        elif b in F and big(a): n+=1; b=F[b]
        return f'{m[1]}{a} {op} {b}{m[5]}'
    return re.sub(r'(= !?\(?)(\S+) (>=|<=|>|<|==|!=) ([^\s;)]+)(\)?;)',rep,s),n
def persp(s):
    d=defs(s); o=once(s); n=0
    w={v for v,(t,e) in d.items() if e=='gl_FragCoord.w'}; r={v for v,(t,e) in d.items() if re.fullmatch(r'1\.0 / (_\d+)',e) and e[6:] in w}
    def rep(m):
        nonlocal n
        a,b=m[2],m[3]
        if b in r: a,b=b,a
        if a not in r or b not in d: return m[0]
        x=re.fullmatch(r'(_\d+) \* (_\d+)',d[b][1])
        if not x: return m[0]
        q=x[1] if x[2] in w else x[2] if x[1] in w else None
        if not q or b not in o: return m[0]
        n+=1; return f'{m[1]}{q};'
    return re.sub(r'(= )(_\d+) \* (_\d+);',rep,s),n
STEPS=[('guard',guard),('compare',compare),('flushc',flush),('persp',persp)]
