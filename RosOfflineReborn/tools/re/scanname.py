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
def walk(co, fn, path=''):
    if not isinstance(co,dict): return
    nm=dec(co.get('name')) or '?'
    if not isinstance(nm,str): nm=repr(nm)
    here=path+'.'+nm if path else nm
    raw_names=co.get('names')
    raw_consts=co.get('consts')
    names=[dec(n) for n in raw_names] if isinstance(raw_names,(list,tuple)) else []
    consts=raw_consts if isinstance(raw_consts,(list,tuple)) else []
    lits=[dec(c) for c in consts if isinstance(c,bytes)]
    for t in TARGET:
        if t in names or t in lits:
            print('%s :: %s  (names_hit=%s lit_hit=%s)'%(fn,here,t in names,t in lits))
    for c in consts:
        if isinstance(c,dict) and 'code' in c: walk(c, fn, here)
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
        try: walk(co, fn)
        except (TypeError, ValueError, AttributeError): continue
main()
