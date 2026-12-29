import sys,os,re,subprocess,collections,time,json
from concurrent.futures import ThreadPoolExecutor as T
sys.path.insert(0,os.path.join(os.environ['ENGINE'],'dm/gfx/tools')); import cb_extent, fixes
from mkall_guard import guard
from marktest import v
B='    reinterpret_cast<device uchar*>(p->seen)[131072u + i] = 1;'
d='sides/safe/b-7e4dee9d3455'; C=collections.Counter(); rows={}; [os.makedirs(x,exist_ok=True) for x in ('fast','cbfree','t',d)]
def cc(s,src,o):
    open(src,'w').write(s); r=subprocess.run(['nice','xcrun','-sdk','macosx','metal','-w','-fbracket-depth=1024','-O1','-fpreserve-invariance','-fwrapv',src,'-o',o+'.tmp'],capture_output=True,text=True); os.remove(src)
    if r.returncode: C['compile error']+=1; print(src,r.stderr[-160:],flush=True); return
    os.replace(o+'.tmp',o)
def one(k):
    p=f'msl/{k}_b.metal'; dn=f'fast/{k}.ok'
    if not os.path.exists(p): C['no text']+=1; return
    try: rows[k]=cb_extent.row(os.path.abspath(f'msl/{k}_b.json'))
    except Exception as e: C['no size row']+=1; rows[k]=None
    if os.path.exists(dn) or os.path.exists(f'cbfree/{k}_b.metallib'): C['had']+=1; return
    s=open(p).read()
    if not re.search(r'\bfragment\b [^\n(]*main0',s): C['not a pixel shader']+=1; return
    m=v(s,B) if s.count('dm_pool_mark(')>1 else s
    have={int(x) for x in re.findall(r'(?:^|[\sf])(\d+):',(rows[k] or '\t').split('\t',1)[1])}; g=guard(m,have)
    if g!=m:
        for f in fixes.STEPS[1:]: g=f[1](g)[0]
        if '_c25)' in g: C['kept some checks']+=1
    if g!=m: cc(g,f't/{k}.fa.metal',f'cbfree/{k}_b.metallib'); C['fast']+=1
    elif m!=s: cc(m,f't/{k}.fa.metal',f'{d}/{k}_b.metallib'); C['mark only']+=1
    else: C['nothing to do']+=1
    open(dn,'w').close()
ks=[k for f in sys.argv[2:] for k in open(f).read().split() if os.path.exists(f'msl/{k}_b.metal')]; t=time.time(); lim=float(sys.argv[1])
def lt(k):
    if time.time()-t<lim: one(k)
    else: C['left']+=1
list(T(8).map(lt,ks)); print(len(ks),dict(C),round(time.time()-t),'s'); json.dump(rows,open('rows_all.json','w'))
