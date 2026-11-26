import sys, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_script_decrypt as RS

NPK = r'D:/Game/RosOfflineReborn/ros/script.npk'
needles = [s for s in sys.argv[1:]]

def is_code(x):
    return isinstance(x, dict) and 'code' in x and 'names' in x

def dec(x):
    if isinstance(x, bytes):
        try: return x.decode('latin1')
        except Exception: return repr(x)
    return x

def walk(co, fn, hits):
    cs = co.get('consts')
    if not isinstance(cs, (list, tuple)):
        cs = []
    for c in cs:
        if is_code(c):
            walk(c, fn, hits)
        elif isinstance(c, bytes):
            try: s = c.decode('latin1','ignore')
            except: continue
            for n in needles:
                if n.lower() in s.lower():
                    hits.append((fn, dec(co.get('name')), s))
        elif isinstance(c, int):
            for n in needles:
                if n.isdigit() and int(n)==c:
                    hits.append((fn, dec(co.get('name')), str(c)))
    # also names
    nms = co.get('names')
    if not isinstance(nms, (list, tuple)):
        nms = []
    for nm in nms:
        if isinstance(nm, bytes):
            s = nm.decode('latin1','ignore')
            for n in needles:
                if n.lower() in s.lower():
                    hits.append((fn, dec(co.get('name')), 'NAME:'+s))

data = open(NPK,'rb').read()
cnt = struct.unpack_from('<I', data, 4)[0]
io = struct.unpack_from('<I', data, 0x14)[0]
allhits=[]
for i in range(cnt):
    b = io + i*28
    sig, off, ln, oln = struct.unpack_from('<IIII', data, b)
    raw = data[off:off+ln]
    if raw[:2] != b'\x7a\x1c':
        continue
    try:
        co = RS.P(RS.member_marshal(raw)).load()
    except Exception:
        continue
    fn = co.get('file')
    fn = fn.decode('latin1','ignore') if isinstance(fn,bytes) else str(fn)
    walk(co, fn, allhits)
seen=set()
for fn,scope,s in allhits:
    k=(fn,s)
    if k in seen: continue
    seen.add(k)
    print("%s :: [%s] %s" % (fn, scope, s))
print("# total %d hits" % len(seen))
