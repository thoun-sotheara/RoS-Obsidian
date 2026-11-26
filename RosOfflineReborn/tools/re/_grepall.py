import sys, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_script_decrypt as RS
NPK = r'D:/Game/RosOfflineReborn/ros/script.npk'
data = open(NPK, 'rb').read()
cnt = struct.unpack_from('<I', data, 4)[0]
io  = struct.unpack_from('<I', data, 0x14)[0]
want = [s for s in sys.argv[1:]]

def is_code(x):
    return isinstance(x, dict) and 'code' in x and 'names' in x

def dec(x):
    if isinstance(x, bytes):
        try: return x.decode('latin1')
        except Exception: return repr(x)
    return str(x)

def tokens(co, acc):
    if not isinstance(co, dict):
        return
    for n in co.get('names', []):
        acc.append(dec(n))
    for c in co.get('consts', []):
        if is_code(c):
            tokens(c, acc)
        else:
            acc.append(dec(c))

for i in range(cnt):
    b = io + i * 28
    sig, off, ln, oln = struct.unpack_from('<IIII', data, b)
    raw = data[off:off + ln]
    if raw[:2] != b'\x7a\x1c':
        continue
    try:
        co = RS.P(RS.member_marshal(raw)).load()
    except Exception:
        continue
    acc = []
    try:
        tokens(co, acc)
    except Exception:
        pass
    blob = '\n'.join(acc)
    if all(w in blob for w in want):
        fn = co.get('file')
        fn = fn.decode('latin1', 'ignore') if isinstance(fn, bytes) else str(fn)
        sys.stdout.write('%08x  %s\n' % (sig, fn))
