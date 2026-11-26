# dump_module.py -- decrypt ONE (or few) ui module(s) from script.npk and print a
# structural view: every class/method (nested code object) with its referenced
# names (attrs/globals/RPCs) and its string/number literals (labels, .csb paths,
# event ids). This is GROUND TRUTH lifted from the client's own bytecode.
#
# Usage:  python dump_module.py <path-substring> [more-substrings...]
#   e.g.  python dump_module.py ui/main/UIModes.py
#         python dump_module.py UIMallController UIChat
import sys, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_script_decrypt as RS

NPK = r'D:/Game/RosOfflineReborn/ros/script.npk'

def is_code(x):
    return isinstance(x, dict) and 'code' in x and 'names' in x

def dec(x):
    if isinstance(x, bytes):
        try: return x.decode('latin1')
        except Exception: return repr(x)
    return x

def printable_str(b):
    if not isinstance(b, bytes): return None
    if len(b) < 2 or len(b) > 200: return None
    s = b.decode('latin1', 'ignore')
    # keep human-ish strings: labels, paths, event names, rpc names
    ok = sum(1 for ch in s if 32 <= ord(ch) < 127)
    if ok < len(s) * 0.9: return None
    return s

def walk(co, out, depth=0, path=''):
    nm = dec(co.get('name')) or '?'
    ind = '  ' * depth
    here = (path + '.' + nm) if path else nm
    out.append('%s== %s ==' % (ind, here))
    # referenced names (attributes / globals / called funcs / RPCs)
    names = [dec(n) for n in co.get('names', []) if isinstance(n, bytes)]
    names = [n for n in dict.fromkeys(names) if n]
    if names:
        out.append('%s  refs: %s' % (ind, ', '.join(names)))
    # string / number literals (labels, csb paths, event ids)
    lits = []
    nested = []
    for c in co.get('consts', []):
        if is_code(c):
            nested.append(c)
        else:
            s = printable_str(c)
            if s is not None:
                lits.append(s)
            elif isinstance(c, int) and c not in (0, 1, -1):
                lits.append(str(c))
    lits = [l for l in dict.fromkeys(lits)]
    if lits:
        out.append('%s  literals: %s' % (ind, ' | '.join(lits[:120])))
    for c in nested:
        walk(c, out, depth + 1, here)

def main():
    subs = [s.lower() for s in sys.argv[1:]]
    if not subs:
        print('usage: python dump_module.py <path-substring> [more...]'); return
    data = open(NPK, 'rb').read()
    cnt = struct.unpack_from('<I', data, 4)[0]
    io = struct.unpack_from('<I', data, 0x14)[0]
    hits = 0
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
        fn = co.get('file')
        fn = fn.decode('latin1', 'ignore') if isinstance(fn, bytes) else str(fn)
        low = fn.lower().replace('\\', '/')
        if any(s in low for s in subs):
            hits += 1
            out = []
            out.append('################################################################')
            out.append('# MODULE: %s   (sig %08x)' % (fn, sig))
            out.append('################################################################')
            walk(co, out)
            print('\n'.join(out))
            print()
    if not hits:
        print('no module matched: %s' % subs)

if __name__ == '__main__':
    main()
