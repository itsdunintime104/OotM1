import re
def body(s): return re.search(r'uint dm_pool_mark\(constant P\* p, uint i\)\n\{.*?\n\}',s,re.S)[0]
def v(s,b): return s.replace(body(s),'uint dm_pool_mark(constant P* p, uint i)\n{\n'+b+'\n    return i;\n}')
