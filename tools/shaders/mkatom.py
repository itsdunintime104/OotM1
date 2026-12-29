"""mkatom.py <out side> <key list>: compute shaders where every thread adds to the same memory word. Rewrites them to add inside the SIMD group first and do one atomic per group.
Two forms: 1) atomic_fetch_{add,min,max} with a constant place and an unused result; 2) the translator's float add made of a compare-exchange loop on a place that is the same for all threads."""
import re,sys,os,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
UNI=re.compile(r'\d+u?|int\((_\d+)\)|(_\d+)')
def uniform(idx,s,depth=0):
    if re.fullmatch(r'-?\d+u?',idx): return True
    v=set(re.findall(r'\b_\d+\b',idx))
    if depth>12: return False
    for x in v:
        if x.startswith('_m'): continue
        d=re.findall(r'\b(?:u?int|float|bool) '+x+r' = ([^;]+);',s)
        if len(d)!=1 or len(re.findall(r'\b'+x+r' = ',s))!=1: return False
        e=re.sub(r'\(\*spvDescriptorSet0\.cp_c\d+\)\._m0\[\d+\](\.\w+)?','0',d[0])
        if 'spvDescriptorSet' in e or 'gl_' in e or 'simd' in e or not uniform(e,s,depth+1): return False
    return not re.search(r'gl_|simd|spvDescriptorSet0\.cp_[st]',re.sub(r'\(\*spvDescriptorSet0\.cp_c\d+\)\._m0\[\d+\](\.\w+)?','0',idx))
A=re.compile(r'^(\s*)atomic_fetch_(add|min|max)_explicit\((\(device atomic_(?:float|u?int)\*\)&\(\*spvDescriptorSet0\.cp_s\d+\)\._m0\[(.*?)\]), (.*), memory_order_relaxed\);$',re.M)
C=re.compile(r'^(?P<i>[ ]*)bool (?P<b>_\d+);\n(?P=i)do\n(?P=i)\{\n(?P<body>(?:(?P=i)    .*\n)+?)(?P=i)\} while \((?P=b)\);\n',re.M)
def rewrite(s):
    n=collections.Counter()
    def f(m):
        i,op,p,idx,v=m.groups()
        if not uniform(idx,s): n['place varies']+=1; return m[0]
        n['add']+=1; k=n['add']; fn={'add':'simd_sum','min':'simd_min','max':'simd_max'}[op]
        return f'{i}{{ auto dm_a{k} = {fn}({v}); if (simd_is_first()) atomic_fetch_{op}_explicit({p}, dm_a{k}, memory_order_relaxed); }}'
    s2=A.sub(f,s)
    def g(m):
        b=m['body']; i=m['i']
        x=re.search(r'atomic_compare_exchange_weak_explicit\(\(device atomic_uint\*\)&(\(\*spvDescriptorSet0\.cp_s\d+\)\._m0)\[(.*?)\], &_\d+, as_type<uint>\((_\d+)\)',b)
        if not x or b.count('atomic_compare')!=1 or b.count('_explicit(')!=1: n['loop other']+=1; return m[0]
        a=re.search(r'float '+x[3]+r' = (_\d+) \+ (_\d+);',b)
        if not a: n['loop other']+=1; return m[0]
        l=re.search(r'float '+a[1]+r' = as_type<float>\('+re.escape(x[1])+r'\[(.*?)\]\);',b)
        if not l: n['loop other']+=1; return m[0]
        inner=set(re.findall(r'\b(?:u?int|float|bool) (_\d+)\b',b))|{m['b']}
        rest=s2[:m.start()]+s2[m.end():]
        if a[2] in inner or any(re.search(r'\b'+v+r'\b',rest) for v in inner): n['loop value used later']+=1; return m[0]
        def val(e,d=0):
            if d>12: return e
            y=re.search(r'\b(_\d+)\b',re.sub(r'_m0','XX',e))
            if not y: return e
            z=re.search(r'\b(?:u?int|float) '+y[1]+r' = ([^;]+);',b)
            if not z: return e
            return val(re.sub(r'\b'+y[1]+r'\b','('+z[1]+')',e),d+1)
        p1,p2=val(x[2]),val(l[1])
        if re.sub(r'[()\s]','',p1)!=re.sub(r'[()\s]','',p2) or not uniform(p1,s): n['loop place']+=1; return m[0]
        n['loop']+=1; k=n['loop']
        return f'{i}{{ float dm_c{k} = simd_sum({a[2]}); if (simd_is_first()) atomic_fetch_add_explicit((device atomic_float*)&{x[1]}[{p1}], dm_c{k}, memory_order_relaxed); }}\n'
    s3=C.sub(g,s2)
    return s3,n
if __name__=='__main__':
    out,ks=sys.argv[1:3]; ks=open(ks).read().split()
    os.makedirs(out,exist_ok=True); T=os.environ.get('TMPDIR','/tmp')+'/atom'; os.makedirs(T,exist_ok=True)
    def one(k):
        p=f'msl/{k}_b.metal'
        if not os.path.exists(p): return k,None,'no text'
        s=open(p).read(); r,n=rewrite(s)
        if r==s: return k,n,'same'
        q=f'{T}/{k}.metal'; open(q,'w').write(r)
        c=subprocess.run(['xcrun','-sdk','macosx','metal','-w','-fbracket-depth=1024','-O1','-fpreserve-invariance','-fwrapv','-o',f'{out}/{k}_b.metallib',q],capture_output=True,text=True)
        return k,n,'built' if c.returncode==0 else 'FAILED '+c.stderr[:300]
    R=list(ThreadPoolExecutor(6).map(one,ks)); print(collections.Counter(r[2][:6] for r in R))
    for k,n,w in R:
        if w not in('same','no text') or (n and any(x in n for x in('loop other','loop value used later','loop place'))): print(k,dict(n),w)
