import struct, pprint
import ros_script_decrypt as RS

NPK = r"D:/Game/RosOfflineReborn/ros/script.npk"
SIG = 0xf5566c6f
HAVE_ARG = 90

# Empirical raw co_code opcodes for THIS RoS script.npk build (ClientConsts):
# Frequency of module-level assignments: (101,157) pairs dominate.
LOAD_CONST = 101
LOAD_NAME = 153
STORE_NAME = 157
BUILD_MAP = 114   # appears as op114 <n> immediately before dict fills
STORE_MAP = 77    # no-arg; stack order is VALUE then KEY (key on TOS)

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
consts = list(co['consts'])
lean_idx = names.index('LeanStateParameter')

ops = []
i = 0
while i < len(code):
    off = i
    op = code[i]; i += 1
    if op >= HAVE_ARG:
        arg = code[i] | (code[i+1] << 8); i += 2
    else:
        arg = None
    ops.append((off, op, arg))

sk = next(k for k,o in enumerate(ops) if o[1] == STORE_NAME and o[2] == lean_idx)
# start after previous STORE_NAME
sim_start = 0
for k in range(sk - 1, -1, -1):
    if ops[k][1] == STORE_NAME:
        sim_start = k + 1
        break

print('module', dec(co['file']).replace('\\\\', '/'))
print('sig 0x%08x' % SIG)
print('STORE LeanStateParameter at byte off', ops[sk][0])
print('sim ops[%d..%d]' % (sim_start, sk))
print()

# Show annotated disasm of dict construction only (from first BUILD_MAP)
first_bm = None
for k in range(sim_start, sk + 1):
    if ops[k][1] == BUILD_MAP:
        first_bm = k
        break
print('--- annotated disasm ---')
for k in range(first_bm, sk + 1):
    off, op, arg = ops[k]
    if op == LOAD_CONST:
        cv = consts[arg]
        if isinstance(cv, bytes):
            print('%4d  LOAD_CONST %r' % (off, dec(cv)))
        else:
            print('%4d  LOAD_CONST %r' % (off, cv))
    elif op == BUILD_MAP:
        print('%4d  BUILD_MAP %r' % (off, arg))
    elif op == STORE_MAP:
        print('%4d  STORE_MAP   # pop key, pop value; map[key]=value (key on TOS)' % off)
    elif op == STORE_NAME:
        print('%4d  STORE_NAME %s' % (off, names[arg] if arg < len(names) else arg))
    else:
        print('%4d  op%d %r' % (off, op, arg))

stack = []
for k in range(first_bm, sk + 1):
    off, op, arg = ops[k]
    if op == LOAD_CONST:
        cv = consts[arg]
        if isinstance(cv, bytes):
            stack.append(dec(cv))
        else:
            stack.append(cv)
    elif op == BUILD_MAP:
        stack.append({})
    elif op == STORE_MAP:
        # VALUE then KEY were pushed; key is TOS
        key = stack.pop()
        val = stack.pop()
        m = stack[-1]
        m[key] = val
    elif op == STORE_NAME and arg == lean_idx:
        result = stack.pop()
        print()
        print('*** RECONSTRUCTED LeanStateParameter ***')
        pprint.pprint(result, width=100)
        print()
        # Stable pretty form
        print('Python-literal form:')
        # sort keys for display
        items = []
        for kk in sorted(result.keys(), key=lambda x: (isinstance(x, str), x)):
            vv = result[kk]
            if isinstance(vv, dict):
                # preserve logical field order
                ordered = {}
                for fld in ('yaw', 'scopeOn', 'scopeOff'):
                    if fld in vv:
                        ordered[fld] = vv[fld]
                for fld, v2 in vv.items():
                    if fld not in ordered:
                        ordered[fld] = v2
                items.append((kk, ordered))
            else:
                items.append((kk, vv))
        print('{')
        for kk, vv in items:
            print('  %r: %r,' % (kk, vv))
        print('}')
        print()
        print('remaining stack', stack)
    else:
        raise SystemExit('unexpected op %d at %d' % (op, off))

# Also dump raw const indices used
print('const sources:')
print('  -1 = consts[0] =', consts[0], type(consts[0]))
print('   1 = consts[3] =', consts[3], type(consts[3]))
print('   3 = consts[5] =', consts[5], type(consts[5]))
print('   8 = consts[74] =', consts[74], type(consts[74]))
print('   6 = consts[76] =', consts[76], type(consts[76]))
print('  50 = consts[116] =', consts[116], type(consts[116]))
print(' yaw = consts[138] =', dec(consts[138]))
print(' scopeOn = consts[139] =', dec(consts[139]))
print(' scopeOff = consts[140] =', dec(consts[140]))
