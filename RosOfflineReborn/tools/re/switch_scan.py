# switch_scan.py <module-substr> [NAME ...]
# Recover module-level `NAME = const` pairs (esp booleans) by disassembling the
# module code object. Handles the NeoX permuted opcode table by *inferring* the
# LOAD_CONST and STORE_NAME opcode numbers from structure, no fixed opcode map.
import sys, struct, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_script_decrypt as RS

NPK = r'D:/Game/RosOfflineReborn/ros/script.npk'

def dec(x):
    if isinstance(x, bytes):
        try: return x.decode('latin1')
        except Exception: return repr(x)
    return x

def load_module(msub):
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
            return fn, co
    return None, None

def main():
    msub = sys.argv[1].lower()
    want = set(sys.argv[2:])
    fn, co = load_module(msub)
    if co is None:
        print('module not found'); return
    code = co['code']
    if isinstance(code, str):
        code = code.encode('latin1')
    consts = co['consts']
    names = [dec(n) for n in co['names']]
    print('### %s  code_len=%d nconsts=%d nnames=%d' % (fn, len(code), len(consts), len(names)))
    b = bytearray(code)
    # For every opcode byte value, gather the 2-byte-LE arg that would follow if it
    # is a HAVE_ARGUMENT opcode. Find which opcode's args index most consistently
    # into names (STORE_NAME) vs consts hitting 'T'/'F' (LOAD_CONST) -- try both raw
    # and deob'd code, pick the interpretation that yields the most valid pairs.
    def score(buf):
        # linear parse assuming HAVE_ARGUMENT threshold t: try common thresholds
        best = None
        for t in (90,):
            # tally (op)->how many args land in-range for names
            pairs = []
            seq = []
            i = 0; n = len(buf)
            while i < n:
                op = buf[i]
                if op >= t:
                    if i+2 >= n: break
                    arg = buf[i+1] | (buf[i+2] << 8); i += 3
                    seq.append((op, arg))
                else:
                    seq.append((op, None)); i += 1
            # find LOAD_CONST op = op whose args frequently == idx('T')/idx('F')
            try:
                idxT = consts.index('T');
            except ValueError:
                idxT = -1
            try:
                idxF = consts.index('F')
            except ValueError:
                idxF = -1
            cnt = collections.Counter()
            for op, arg in seq:
                if arg is not None and arg in (idxT, idxF):
                    cnt[op] += 1
            if not cnt:
                return []
            load_op = cnt.most_common(1)[0][0]
            # STORE_NAME op = the op that most often immediately follows load_op
            follow = collections.Counter()
            for j in range(len(seq)-1):
                if seq[j][0] == load_op and seq[j][1] is not None and 0 <= seq[j][1] < len(consts):
                    nop, narg = seq[j+1]
                    if narg is not None and 0 <= narg < len(names):
                        follow[nop] += 1
            if not follow:
                return []
            store_op = follow.most_common(1)[0][0]
            for j in range(len(seq)-1):
                op, arg = seq[j]
                op2, arg2 = seq[j+1]
                if op == load_op and op2 == store_op and arg is not None and arg2 is not None:
                    if 0 <= arg < len(consts) and 0 <= arg2 < len(names):
                        pairs.append((names[arg2], consts[arg]))
            return pairs
    pairs_raw = score(b)
    bd = bytearray(RS.deob(bytes(b)))
    pairs_deob = score(bd)
    pairs = pairs_raw if len(pairs_raw) >= len(pairs_deob) else pairs_deob
    which = 'raw' if len(pairs_raw) >= len(pairs_deob) else 'deob'
    print('# interpretation=%s pairs=%d (raw=%d deob=%d)' % (which, len(pairs), len(pairs_raw), len(pairs_deob)))
    d = {}
    for nm, val in pairs:
        d.setdefault(nm, val)
    def show(v):
        return {'T': 'True', 'F': 'False'}.get(v, repr(v))
    if want:
        for w in sys.argv[2:]:
            print('  %-45s = %s' % (w, show(d.get(w, '<not found>'))))
    else:
        for nm, val in pairs[:60]:
            print('  %-45s = %s' % (nm, show(val)))

if __name__ == '__main__':
    main()
