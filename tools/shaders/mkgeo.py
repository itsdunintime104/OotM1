import sys,os,re,subprocess,collections,time
from concurrent.futures import ThreadPoolExecutor as T
from mkall_guard import guard
ext={l.split('\t',1)[0]:l.split('\t',1)[1] for l in open('dmt/cb_extent.tsv') if l[0]!='#' and '\t' in l}
C=collections.Counter(); D='sides/geo/b-7e4dee9d3455'; [os.makedirs(x,exist_ok=True) for x in ('msl_gf',D)]
def one(k):
    p=f'msl/{k}_b.metal'
    if not os.path.exists(p): C['no text']+=1; return
    s=open(p).read()
    if k not in ext: C['no size row']+=1; return
    have={int(x) for x in re.findall(r'(?:^|[\sf])(\d+):',ext[k])}; g=guard(s,have)
    if g==s: C['nothing']+=1; return
    if '_c25)' in g: C['kept some']+=1
    q=f'msl_gf/{k}_b.metal'; open(q,'w').write(g); o=f'{D}/{k}_b.metallib'
    if os.path.exists(o+'.gf'): C['had']+=1; return
    r=subprocess.run(['nice','xcrun','-sdk','macosx','metal','-w','-fbracket-depth=1024','-O1','-fpreserve-invariance','-fwrapv',q,'-o',o+'.tmp'],capture_output=True,text=True)
    if r.returncode: C['error']+=1; print(k,r.stderr[-200:]); return
    if os.path.exists(o): os.remove(o)
    os.replace(o+'.tmp',o); open(o+'.gf','w').close(); C['built']+=1
t=time.time(); ks=sys.argv[1:]
list(T(8).map(one,ks)); print(len(ks),dict(C),round(time.time()-t),'s')
