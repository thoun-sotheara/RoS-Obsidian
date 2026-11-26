import sys, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_script_decrypt as RS
NPK = r'D:/Game/RosOfflineReborn/ros/script.npk'
def dec(x):
    if isinstance(x,bytes):
        try: return x.decode('latin1')
        except: return repr(x)
    return x
TARGET=[s for s in sys.argv[1:]]
def is_code(x): return isinstance(x, dict) and 'code' in x and 'names' in x
def walk(co, fn, path='', sig=None):
    nm=dec(co.get('name')) or '?'
    if not isinstance(nm, str):
        nm=repr(nm)
    if not isinstance(path, str):
        path=repr(path)
    here=path+'.'+nm if path else nm
    raw_names=co.get('names') or []
    raw_consts=co.get('consts') or []
    if not isinstance(raw_names, (list, tuple)):
        raw_names=[]
    if not isinstance(raw_consts, (list, tuple)):
        raw_consts=[]
    names=[dec(n) for n in raw_names if isinstance(n,(bytes,str))]
    lits=[dec(c) for c in raw_consts if isinstance(c,bytes)]
    for t in TARGET:
        if t in names or t in lits:
            prefix=('[%08x] ' % sig) if sig is not None else ''
            print('%s%s :: %s  (target=%s names_hit=%s lit_hit=%s)' %
                  (prefix,fn,here,t,t in names,t in lits))
    for c in raw_consts:
        if is_code(c): walk(c, fn, here, sig)
def main():
    data=open(NPK,'rb').read()
    cnt=struct.unpack_from('<I',data,4)[0]; io=struct.unpack_from('<I',data,0x14)[0]
    for i in range(cnt):
        b=io+i*28; sig,off,ln,oln=struct.unpack_from('<IIII',data,b)
        raw=data[off:off+ln]
        if raw[:2]!=b'\x7a\x1c': continue
        try: co=RS.P(RS.member_marshal(raw)).load()
        except: continue
        fn=co.get('file'); fn=fn.decode('latin1','ignore') if isinstance(fn,bytes) else str(fn)
        fn=fn.replace(chr(92),'/').split('/script/')[-1]
        walk(co, fn, sig=sig)
main()
