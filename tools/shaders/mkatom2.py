"""mkatom2.py <out side> <keys...>: second form of mkatom: the sums are gathered in threadgroup memory (one slot per SIMD group), then one atomic add per workgroup."""
import re,sys,os,subprocess
from mkatom import A,uniform
def split(p):
    o=[];d=0;c=''
    for ch in p:
        if ch in '([<': d+=1
        if ch in ')]>': d-=1
        if ch==',' and d==0: o.append(c.strip()); c=''
        else: c+=ch
    return o+[c.strip()]
def rewrite(s):
    i=s.rindex('kernel void main0('); j=s.index('\n{',i); head=s[i:j]; ps=split(head[len('kernel void main0('):-1]); P=[]
    def f(m):
        ind,op,p,idx,v=m.groups()
        if op!='add' or 'atomic_float' not in p or not uniform(idx,s): return m[0]
        P.append(p); k=len(P)-1
        return f'{ind}{{ float dm_a{k} = simd_sum({v}); if (simd_is_first()) dm_tg[dm_sg][{k}] += dm_a{k}; }}'
    body=A.sub(f,s[j+1:]); n=len(P)
    if not n or any(re.search(r'\b_\d+\b',re.sub(r'\b_m0\b|device|_\d+(?=\))','',p)) for p in P): return None,n
    if 'threadgroup_barrier' in body: return None,n
    names=[re.search(r'(\w+)\s*(?:\[\[|$)',x)[1] for x in ps]; plain=[re.sub(r'\s*\[\[.*?\]\]','',x) for x in ps]
    sg=next((x for x in ps if 'simdgroup_index_in_threadgroup' in x),None); lid=next((x for x in ps if 'thread_index_in_threadgroup' in x),None)
    extra=[]; sgn=re.search(r'(\w+)\s*\[\[',sg)[1] if sg else 'dm_sgi'; ln=re.search(r'(\w+)\s*\[\[',lid)[1] if lid else 'dm_ti'
    if not sg: extra.append('uint dm_sgi [[simdgroup_index_in_threadgroup]]')
    if not lid: extra.append('uint dm_ti [[thread_index_in_threadgroup]]')
    S=64
    r=s[:i]+f'static inline __attribute__((always_inline)) void dm_body_cs({", ".join(plain)}, threadgroup float (&dm_tg)[{S}][{n}], uint dm_sg)\n'+body.rstrip()+'\n\n'
    r+=f'kernel void main0({", ".join(ps+extra)}, uint dm_nsg [[simdgroups_per_threadgroup]])\n{{\n    threadgroup float dm_tg[{S}][{n}];\n    if (simd_is_first()) for (uint k = 0; k < {n}; k++) dm_tg[{sgn}][k] = 0.0;\n    simdgroup_barrier(mem_flags::mem_threadgroup);\n'
    r+=f'    dm_body_cs({", ".join(names)}, dm_tg, {sgn});\n    threadgroup_barrier(mem_flags::mem_threadgroup);\n    if ({ln} == 0)\n    {{\n        float t[{n}] = {{}};\n        for (uint g = 0; g < min(dm_nsg, {S}u); g++) for (uint k = 0; k < {n}; k++) t[k] += dm_tg[g][k];\n'
    for k,p in enumerate(P): r+=f'        atomic_fetch_add_explicit({p}, t[{k}], memory_order_relaxed);\n'
    return r+'    }\n}\n',n
if __name__=='__main__':
    out=sys.argv[1]; T=os.environ.get('TMPDIR','/tmp')+'/atom'; os.makedirs(T,exist_ok=True); os.makedirs(out,exist_ok=True)
    for k in sys.argv[2:]:
        r,n=rewrite(open(f'msl/{k}_b.metal').read())
        if not r: print(k,'not possible',n); continue
        q=f'{T}/{k}.2.metal'; open(q,'w').write(r)
        c=subprocess.run(['xcrun','-sdk','macosx','metal','-w','-fbracket-depth=1024','-O1','-fpreserve-invariance','-fwrapv','-o',f'{out}/{k}_b.metallib',q],capture_output=True,text=True); print(k,n,'built' if not c.returncode else c.stderr[:900])
