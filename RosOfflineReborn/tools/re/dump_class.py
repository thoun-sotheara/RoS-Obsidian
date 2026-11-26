# dump_class.py <module-substr> <ClassName> [ClassName2 ...]
# Prints the FULL (unfiltered) names + consts of the named class code object(s),
# in order, ints and short strings included -- to recover enum member=value pairs.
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

def find_codes(co, targets, results, path=''):
    nm = dec(co.get('name')) or '?'
    here = (path + '.' + nm) if path else nm
    if nm in targets:
        results.append((here, co))
    for c in co.get('consts', []):
        if is_code(c):
            find_codes(c, targets, results, here)

def show(co, depth=0):
    ind = '  ' * depth
    names = [dec(n) for n in co.get('names', [])]
    print('%snames(%d): %s' % (ind, len(names), names))
    consts = co.get('consts', [])
    flat = []
    nested = []
    for c in consts:
        if is_code(c):
            nested.append(c)
            flat.append('<code:%s>' % dec(c.get('name')))
        else:
            flat.append(dec(c))
    print('%sconsts(%d): %s' % (ind, len(consts), flat))
    for c in nested:
        print('%s-- nested %s --' % (ind, dec(c.get('name'))))
        show(c, depth+1)

def main():
    msub = sys.argv[1].lower()
    targets = set(sys.argv[2:])
    data = open(NPK, 'rb').read()
    cnt = struct.unpack_from('<I', data, 4)[0]
    io = struct.unpack_from('<I', data, 0x14)[0]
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
        if msub in fn.lower().replace('\\', '/'):
            results = []
            find_codes(co, targets, results)
            if results:
                print('### %s' % fn)
                for here, c in results:
                    print('== %s ==' % here)
                    show(c)
                    print()

if __name__ == '__main__':
    main()
