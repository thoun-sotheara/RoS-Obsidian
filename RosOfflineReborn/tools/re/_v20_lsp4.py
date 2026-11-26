import struct, pprint
from collections import Counter
import ros_script_decrypt as RS

NPK = r"D:/Game/RosOfflineReborn/ros/script.npk"
SIG = 0xf5566c6f

# Empirical raw opcodes used by this repo's extract_named/extract_floats (verified by
# frequency of module-level LOAD/STORE pairs in ClientConsts co_code).
# Cross-check against pyc_decryptor later if needed; for THIS build co_code:
OP = {
    101: 'LOAD_CONST',   # extract_named
    153: 'LOAD_NAME',    # extract_named
    157: 'STORE_NAME',   # extract_named
    # candidates to discover:
}
HAVE_ARG = 90

class PF:
    def __init__(s, b):
        s.b = b; s.i = 0; s.refs = []
    def i32(s):
        v = struct.unpack_from('<i', s.b, s.i)[0]; s.i += 4; return v
    def load(s):
        t = s.b[s.i] & 0x7f; s.i += 1; c = chr(t)
        if c == 'c':
            for _ in range(4): s.i32()
            code = s.load(); consts = s.load(); names = s.load(); varnames = s.load()
            free = s.load(); cell = s.load(); fn = s.load(); nm = s.load(); s.i32(); ln = s.load()
            return {'code': code, 'consts': consts, 'names': names, 'varnames': varnames, 'file': fn, 'name': nm}
        if c in ('s', 't', 'u'):
            n = s.i32(); v = RS.deob(s.b[s.i:s.i+n]); s.i += n
            if c == 't': s.refs.append(v)
            return v
        if c == 'R':
            idx = s.i32(); return s.refs[idx] if 0 <= idx < len(s.refs) else b''
        if c in ('(', '[', '<', '>'):
            n = s.i32(); return [s.load() for _ in range(n)]
        if c == 'N': return None
        if c == 'T': return True
        if c == 'F': return False
        if c == '.': return c
        if c == 'i': return s.i32()
        if c == 'I':
            v = struct.unpack_from('<q', s.b, s.i)[0]; s.i += 8; return v
        if c == 'l':
            n = s.i32(); val = 0; sh = 0
            for _ in range(abs(n)):
                d = struct.unpack_from('<H', s.b, s.i)[0]; s.i += 2
                val |= (d << sh); sh += 15
            return -val if n < 0 else val
        if c == 'g':
            v = struct.unpack_from('<d', s.b, s.i)[0]; s.i += 8; return v
        if c == 'f':
            n = s.b[s.i]; s.i += 1
            raw = s.b[s.i:s.i+n]; s.i += n
            try: return float(raw.decode('latin1'))
            except: return None
        return None

def dec(x):
    if isinstance(x, bytes):
        try: return x.decode('latin1')
        except: return repr(x)
    return x

def deob_float(v):
    b = bytearray(struct.pack('<d', v))
    for k in range(8):
        b[k] ^= (7 - k)
    return struct.unpack('<d', bytes(b))[0]

def prefer_num(v):
    if isinstance(v, int):
        return v
    if isinstance(v, float):
        d = deob_float(v)
        for x in (d, v):
            if abs(x - round(x)) < 1e-9 and abs(x) < 1e6:
                return int(round(x))
        if abs(d) < 1000:
            return d
        return v
    if isinstance(v, bytes):
        return dec(v)
    return v

data = open(NPK, 'rb').read()
cnt = struct.unpack_from('<I', data, 4)[0]
io = struct.unpack_from('<I', data, 0x14)[0]
for i in range(cnt):
    b = io + i * 28
    sig, off, ln, oln = struct.unpack_from('<IIII', data, b)
    if sig != SIG:
        continue
    co = PF(RS.member_marshal(data[off:off+ln])).load()
    break

code = co['code']
if isinstance(code, str):
    code = code.encode('latin1')
names = [dec(x) for x in co['names']]
consts = [prefer_num(c) if not (isinstance(c, dict) and 'code' in c) else c for c in co['consts']]
# keep raw consts too
raw_consts = list(co['consts'])
lean_idx = names.index('LeanStateParameter')

# Parse with HAVE_ARG=90 on raw bytes
ops = []  # (off, op, arg)
i = 0
while i < len(code):
    off = i
    op = code[i]; i += 1
    if op >= HAVE_ARG:
        arg = code[i] | (code[i+1] << 8); i += 2
    else:
        arg = None
    ops.append((off, op, arg))

print('n_ops', len(ops), 'lean_idx', lean_idx)
store_ks = [k for k,o in enumerate(ops) if o[1]==157 and o[2]==lean_idx]
print('STORE_NAME(157) LeanStateParameter sites:', [ops[k][0] for k in store_ks])

# Dump window of 40 ops before store with interpretation
def fmt_op(off, op, arg):
    if op == 101 and arg is not None and arg < len(raw_consts):
        cv = raw_consts[arg]
        if isinstance(cv, dict) and 'code' in cv:
            return 'LOAD_CONST <code %s>' % dec(cv.get('name'))
        if isinstance(cv, float):
            return 'LOAD_CONST[%d] raw=%r prefer=%r' % (arg, cv, prefer_num(cv))
        if isinstance(cv, bytes):
            return 'LOAD_CONST[%d] %r' % (arg, dec(cv))
        return 'LOAD_CONST[%d] %r' % (arg, cv)
    if op == 153 and arg is not None and arg < len(names):
        return 'LOAD_NAME %s' % names[arg]
    if op == 157 and arg is not None and arg < len(names):
        return 'STORE_NAME %s' % names[arg]
    if arg is not None:
        return 'op%d %r' % (op, arg)
    return 'op%d' % op

for sk in store_ks:
    start = max(0, sk - 50)
    print('--- window before STORE LeanStateParameter ---')
    for k in range(start, sk+1):
        off, op, arg = ops[k]
        print('  %4d  %s' % (off, fmt_op(off, op, arg)))

# Discover BUILD_MAP / STORE_MAP by looking at known nested dict construction pattern
# Expected shape around yaw/scope:
# BUILD_MAP n
# LOAD_CONST key / LOAD_CONST val / STORE_MAP  (x n)
# For outer with Left/Right keys

# Count no-arg ops appearing between LOAD_CONST of string keys and numbers
print()
print('--- opcode histogram in window ---')
for sk in store_ks:
    start = max(0, sk - 40)
    ctr = Counter(ops[k][1] for k in range(start, sk+1))
    print(ctr)

# Try full module sim with candidate opcode sets.
# From pyc_decryptor (std->neox), if extract has STORE=157 not 145, maybe this build
# uses std opcodes that got a partial different map.
# Let's try mapping recovered empirically:
# LOAD_CONST=101, STORE_NAME=157, LOAD_NAME=153
# For BUILD_MAP: in pyc map neox=151. Check if 151 appears in window.
# STORE_MAP: pyc map neox=8.

print()
print('Known pyc-neox candidates in window:')
for sk in store_ks:
    start = max(0, sk - 40)
    for k in range(start, sk+1):
        off, op, arg = ops[k]
        tag = {
            151: 'BUILD_MAP?',
            8: 'STORE_MAP?',
            145: 'STORE_NAME_pyc?',
            153: 'LOAD_CONST_pyc / LOAD_NAME_extract',
            101: 'LOAD_NAME_pyc / LOAD_CONST_extract',
            157: 'LIST_APPEND_pyc / STORE_NAME_extract',
            135: 'BUILD_TUPLE?',
            90: 'BUILD_LIST?',
            99: 'BUILD_SET?',
            54: 'WITH_CLEANUP / STORE_MAP_std?',
        }.get(op, '')
        if tag or op in (101,153,157,151,8,145):
            print('  %4d op=%3d arg=%r %s | %s' % (off, op, arg, tag, fmt_op(off,op,arg)))

# Stack simulate with extract LOAD/STORE + pyc BUILD_MAP=151 STORE_MAP=8
print()
print('=== Stack sim: LOAD_CONST=101 STORE_NAME=157 LOAD_NAME=153 BUILD_MAP=151 STORE_MAP=8 ===')
for sk in store_ks:
    sim_start = 0
    for k in range(sk-1, -1, -1):
        if ops[k][1] == 157:  # prior STORE_NAME
            sim_start = k + 1
            break
    stack = []
    env = {}
    def lc(arg):
        cv = raw_consts[arg]
        if isinstance(cv, dict) and 'code' in cv:
            return ('code', dec(cv.get('name')))
        return prefer_num(cv) if not isinstance(cv, dict) else cv
    for k in range(sim_start, sk+1):
        off, op, arg = ops[k]
        if op == 101:  # LOAD_CONST
            stack.append(lc(arg))
        elif op == 153:  # LOAD_NAME
            nm = names[arg] if arg < len(names) else '?'
            stack.append(env.get(nm, ('NAME', nm)))
        elif op == 151:  # BUILD_MAP
            stack.append({})
        elif op == 8:  # STORE_MAP
            val = stack.pop(); key = stack.pop(); stack[-1][key] = val
        elif op == 157 and arg == lean_idx:
            result = stack.pop() if stack else None
            print('RESULT:', pprint.pformat(result, width=140))
            if isinstance(result, dict):
                for kk, vv in result.items():
                    print(' ', repr(kk), '->', repr(vv))
        elif op == 157:
            val = stack.pop() if stack else None
            env[names[arg] if arg < len(names) else '?'] = val
        elif op == 135:  # BUILD_TUPLE pyc
            n = arg or 0
            stack.append(tuple(stack.pop() for _ in range(n))[::-1] if n else ())
            # fix order
        elif op == 90:  # BUILD_LIST pyc
            n = arg or 0
            items = [stack.pop() for _ in range(n)][::-1]
            stack.append(items)
        elif op == 11 or op == 67:  # possible UNARY_NEGATIVE
            v = stack.pop()
            stack.append(-v if isinstance(v, (int, float)) else ('NEG', v))
        elif op == 1 or op == 38:  # POP_TOP variants
            if stack: stack.pop()
        elif op == 83:  # RETURN
            pass
        else:
            # track unhandled in this region
            if k >= sk - 40:
                print('  unhandled op', op, 'arg', arg, 'at', off, 'depth', len(stack))
