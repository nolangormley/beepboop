import re
def tokenize(s):
    return re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', s)
def parse(s):
    toks=tokenize(s); pos=0; stack=[[]]
    for t in toks:
        if t=='(':
            stack.append([])
        elif t==')':
            x=stack.pop(); stack[-1].append(x)
        else:
            stack[-1].append(t)
    return stack[0]
def unq(t): return t[1:-1].replace('\\"','"') if t.startswith('"') else t
def dump(x):
    if isinstance(x,list): return '('+' '.join(dump(i) for i in x)+')'
    return x
def get(lst,key):
    for i in lst:
        if isinstance(i,list) and i and i[0]==key: return i
def getall(lst,key):
    return [i for i in lst if isinstance(i,list) and i and i[0]==key]
LIB='/usr/share/kicad/symbols/'
_cache={}
def load_lib(lib):
    if lib not in _cache:
        _cache[lib]=parse(open(LIB+lib+'.kicad_sym').read())[0]
    return _cache[lib]
def find_sym(libid):
    lib,name=libid.split(':')
    L=load_lib(lib)
    for s in getall(L,'symbol'):
        if unq(s[1])==name:
            ext=get(s,'extends')
            if ext:
                base=find_sym(lib+':'+unq(ext[1]))
                import copy; b=copy.deepcopy(base); b[1]='"'+name+'"'
                # override properties
                props={unq(p[1]):p for p in getall(s,'property')}
                nb=[]
                for i in b:
                    if isinstance(i,list) and i[0]=='property' and unq(i[1]) in props: nb.append(props.pop(unq(i[1])))
                    elif isinstance(i,list) and i[0]=='symbol':
                        i=copy.deepcopy(i); i[1]=i[1].replace(unq(ext[1]),name); nb.append(i)
                    else: nb.append(i)
                # properties only the derived symbol has go after the last property
                last=max(k for k,i in enumerate(nb) if isinstance(i,list) and i and i[0]=='property')
                nb=nb[:last+1]+list(props.values())+nb[last+1:]
                return nb
            return s
    raise KeyError(libid)
def pins(sym):
    out=[]
    def walk(x,unit):
        for i in x:
            if isinstance(i,list):
                if i[0]=='symbol':
                    m=re.search(r'_(\d+)_(\d+)"$',i[1]); walk(i,int(m.group(1)) if m else unit)
                elif i[0]=='pin':
                    at=get(i,'at'); nm=unq(get(i,'name')[1]); num=unq(get(i,'number')[1])
                    ln=float(get(i,'length')[1])
                    out.append(dict(type=i[1],shape=i[2],x=float(at[1]),y=float(at[2]),rot=float(at[3]) if len(at)>3 else 0,name=nm,num=num,unit=unit,len=ln,hide='hide' in i))
    walk(sym,0)
    return out
