import sys, struct, pprint
import ros_script_decrypt as RS

NPK = r"D:/Game/RosOfflineReborn/ros/script.npk"
SIG = 0xf5566c6f

# pyc_decryptor: std->neox
STD2NEOX = {
    0:0,1:38,2:46,3:37,4:66,5:12,10:35,11:67,12:81,13:32,15:9,19:63,20:70,21:44,22:36,
    23:39,24:57,25:10,26:52,27:13,28:49,30:86,31:87,32:88,33:89,40:24,41:25,42:26,43:27,50:14,
    51:15,52:16,53:17,54:8,55:21,56:55,57:82,58:34,59:22,60:65,61:6,62:58,63:71,64:43,65:30,
    66:19,67:5,68:60,71:53,72:42,73:3,74:48,75:84,76:77,77:78,78:85,79:47,80:51,81:54,82:50,
    83:83,84:74,85:64,86:31,87:72,88:45,89:33,90:145,91:159,92:125,93:149,94:157,95:132,96:95,
    97:113,98:111,99:138,100:153,101:101,102:135,103:90,104:99,105:151,106:96,107:114,108:134,
    109:116,110:156,111:105,112:130,113:137,114:148,115:172,116:155,119:103,120:158,121:128,
    122:110,124:97,125:104,126:118,130:93,131:131,132:136,133:115,134:100,135:120,136:129,
    137:102,140:140,141:141,142:142,143:94,146:109,147:123,173:173
}
NEOX2STD = {v: k for k, v in STD2NEOX.items()}
STD_NAME = {
0:'STOP_CODE',1:'POP_TOP',2:'ROT_TWO',3:'ROT_THREE',4:'DUP_TOP',5:'ROT_FOUR',9:'NOP',
10:'UNARY_POSITIVE',11:'UNARY_NEGATIVE',12:'UNARY_NOT',13:'UNARY_CONVERT',15:'UNARY_INVERT',
19:'BINARY_POWER',20:'BINARY_MULTIPLY',21:'BINARY_DIVIDE',22:'BINARY_MODULO',23:'BINARY_ADD',
24:'BINARY_SUBTRACT',25:'BINARY_SUBSCR',26:'BINARY_FLOOR_DIVIDE',27:'BINARY_TRUE_DIVIDE',
28:'INPLACE_FLOOR_DIVIDE',54:'STORE_MAP',55:'INPLACE_ADD',56:'INPLACE_SUBTRACT',
57:'INPLACE_MULTIPLY',59:'INPLACE_MODULO',60:'STORE_SUBSCR',61:'DELETE_SUBSCR',
62:'BINARY_LSHIFT',63:'BINARY_RSHIFT',64:'BINARY_AND',65:'BINARY_XOR',66:'BINARY_OR',
68:'GET_ITER',71:'PRINT_ITEM',72:'PRINT_NEWLINE',80:'BREAK_LOOP',81:'WITH_CLEANUP',
82:'LOAD_LOCALS',83:'RETURN_VALUE',84:'IMPORT_STAR',85:'EXEC_STMT',86:'YIELD_VALUE',
87:'POP_BLOCK',88:'END_FINALLY',89:'BUILD_CLASS',90:'STORE_NAME',91:'DELETE_NAME',
92:'UNPACK_SEQUENCE',93:'FOR_ITER',94:'LIST_APPEND',95:'STORE_ATTR',96:'DELETE_ATTR',
97:'STORE_GLOBAL',98:'DELETE_GLOBAL',99:'DUP_TOPX',100:'LOAD_CONST',101:'LOAD_NAME',
102:'BUILD_TUPLE',103:'BUILD_LIST',104:'BUILD_SET',105:'BUILD_MAP',106:'LOAD_ATTR',
107:'COMPARE_OP',108:'IMPORT_NAME',109:'IMPORT_FROM',110:'JUMP_FORWARD',
111:'JUMP_IF_FALSE_OR_POP',112:'JUMP_IF_TRUE_OR_POP',113:'JUMP_ABSOLUTE',
114:'POP_JUMP_IF_FALSE',115:'POP_JUMP_IF_TRUE',116:'LOAD_GLOBAL',119:'CONTINUE_LOOP',
120:'SETUP_LOOP',121:'SETUP_EXCEPT',122:'SETUP_FINALLY',124:'LOAD_FAST',125:'STORE_FAST',
126:'DELETE_FAST',130:'RAISE_VARARGS',131:'CALL_FUNCTION',132:'MAKE_FUNCTION',
133:'BUILD_SLICE',134:'MAKE_CLOSURE',135:'LOAD_CLOSURE',136:'LOAD_DEREF',137:'STORE_DEREF',
140:'CALL_FUNCTION_VAR',141:'CALL_FUNCTION_KW',142:'CALL_FUNCTION_VAR_KW',143:'SETUP_WITH',
146:'SET_ADD',147:'MAP_ADD'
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

def prefer_float(raw):
    if not isinstance(raw, float):
        return raw
    d = deob_float(raw)
    for x in (d, raw):
        if abs(x - round(x)) < 1e-9 and abs(x) < 1e6:
            return int(round(x))
    if 0 < abs(d) < 1000:
        return d
    return ('raw', raw, 'deob', d)

data = open(NPK, 'rb').read()
cnt = struct.unpack_from('<I', data, 4)[0]
io = struct.unpack_from('<I', data, 0x14)[0]
co = None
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
print('file', dec(co['file']))
print('LeanStateParameter idx', lean_idx)
print('code len', len(code), 'n_names', len(names), 'n_consts', len(consts))

# Show string consts of interest
for j, c in enumerate(consts):
    if isinstance(c, bytes):
        s = dec(c)
        if any(k in s for k in ('yaw', 'scope', 'Lean', 'lean')):
            print('const[%d] str %r' % (j, s))
    elif isinstance(c, (int, float)) and c in (-1, 1, 3, 6, 8, 50, -50, 3.0, 6.0, 8.0, 50.0):
        print('const[%d] num %r deob_if_float=%r' % (j, c, deob_float(c) if isinstance(c, float) else None))

# Find interesting floats that deob to 3,6,8,50
print('--- floats that deob to small ints ---')
for j, c in enumerate(consts):
    if isinstance(c, float):
        d = deob_float(c)
        if abs(d - round(d)) < 1e-9 and abs(round(d)) in (3, 6, 8, 50, -50, 1, -1, 0, 15, 30):
            print('const[%d] raw=%r deob=%r' % (j, c, d))
        elif abs(c - round(c)) < 1e-9 and abs(round(c)) in (3, 6, 8, 50, -50):
            print('const[%d] clean raw=%r' % (j, c))

# Parse ops with correct map
ops = []
i = 0
while i < len(code):
    off = i
    neox = code[i]; i += 1
    std = NEOX2STD.get(neox)
    opn = STD_NAME.get(std, '??%d' % neox) if std is not None else '??%d' % neox
    if neox >= HAVE_ARG:
        arg = code[i] | (code[i+1] << 8); i += 2
    else:
        arg = None
    ops.append((off, neox, std, opn, arg))

print('total ops', len(ops))
# All ops with arg==lean_idx
print('--- ops with arg==lean_idx under correct decode ---')
for off, neox, std, opn, arg in ops:
    if arg == lean_idx:
        print(' off', off, 'neox', neox, 'std', std, opn)

# Search raw for little-endian lean_idx after any have_arg opcode
print('--- raw scan: byte pairs == lean_idx ---')
le = bytes([lean_idx & 0xff, (lean_idx >> 8) & 0xff])
positions = [p for p in range(len(code)-1) if code[p:p+2] == le]
print('count', len(positions), 'first20', positions[:20])
for p in positions:
    # previous byte is likely opcode
    if p == 0: continue
    op = code[p-1]
    std = NEOX2STD.get(op)
    opn = STD_NAME.get(std, '?') if std is not None else '?'
    # context bytes
    ctx = code[max(0,p-20):p+4]
    print('  at', p-1, 'op_neox', op, 'as_std', opn, 'ctx', ctx.hex())

# Alternative: extract_named mapping treats raw ops as if:
# STORE_NAME=157, LOAD_CONST=101, LOAD_NAME=153 without deshuffle
# That would mean they think the code is ALREADY in a different encoding.
# Let's try interpreting raw neox values as IF they were already standard (no map)
print()
print('=== Try interpreting NeoX bytes as if ALREADY standard py2.7 opcodes ===')
ops2 = []
i = 0
while i < len(code):
    off = i
    op = code[i]; i += 1
    opn = STD_NAME.get(op, '??%d' % op)
    if op >= HAVE_ARG:
        arg = code[i] | (code[i+1] << 8); i += 2
    else:
        arg = None
    ops2.append((off, op, opn, arg))

store_ks = [k for k,o in enumerate(ops2) if o[2] in ('STORE_NAME','STORE_GLOBAL') and o[3]==lean_idx]
print('STORE sites (raw-as-std):', [(ops2[k][0], ops2[k][2]) for k in store_ks])
# Also extract_named: STORE=157
store157 = [k for k,o in enumerate(ops2) if o[1]==157 and o[3]==lean_idx]
print('neox/raw 157 with lean_idx:', [(ops2[k][0], ops2[k][2]) for k in store157])

# Third interpretation: use DEC map but inverted wrong? Try NEOX values from extract tools:
# STORE_NAME=157, LOAD_CONST=101, LOAD_NAME=153, BUILD_MAP=?
# extract_named uses those as RAW bytes without conversion.
print()
print('=== extract_named raw-opcode convention ===')
# Map of interest:
RAW = {
    157: 'STORE_NAME',  # as extract tools claim
    101: 'LOAD_CONST',
    153: 'LOAD_NAME',
    151: 'BUILD_MAP?',  # if following std->neox of BUILD_MAP=105->151, raw 151 is BUILD_MAP under correct map... 
}
# Under CORRECT map: STORE_NAME neox=145, LOAD_CONST neox=153, LOAD_NAME neox=101, BUILD_MAP neox=151, STORE_MAP neox=8
# extract tools have LOAD_CONST/LOAD_NAME SWAPPED relative to correct map, and STORE_NAME=157 which is LIST_APPEND

# Maybe this build uses a DIFFERENT shuffle. Let's recover STORE_NAME by looking at
# pattern: many sequential STORE_NAME at module level after LOAD_CONST.

# Heuristic: module-level constants assignment is the most common pattern:
# LOAD_CONST x / STORE_NAME y  repeated
# Count which (neox_a, neox_b) pairs of form: opA argX, opB argY appear most, with opA loading from consts domain

from collections import Counter
pair_counts = Counter()
for k in range(len(ops)-1):
    a = ops[k]; b = ops[k+1]
    if a[4] is not None and b[4] is not None:
        # a loads const index?, b stores name index?
        if a[4] < len(consts) and b[4] < len(names):
            pair_counts[(a[1], b[1])] += 1
print('top neox pairs (possible LOAD_CONST+STORE_NAME):')
for p,c in pair_counts.most_common(15):
    print(' ', p, c, 'as_std', STD_NAME.get(NEOX2STD.get(p[0])), STD_NAME.get(NEOX2STD.get(p[1])))

# Find ops where arg is lean_idx with ANY have_arg neox
print()
print('All have_arg ops with arg=lean_idx (from correct-length parse):')
for off, neox, std, opn, arg in ops:
    if arg == lean_idx:
        # print surrounding
        pass

# Re-parse with correct map and print window around first BUILD_MAP that might be LSP
# Search for const strings yaw near STORE patterns

# Find const indices for key strings
yaw_idxs = [j for j,c in enumerate(consts) if isinstance(c, bytes) and dec(c)=='yaw']
scopeOn_idxs = [j for j,c in enumerate(consts) if isinstance(c, bytes) and dec(c)=='scopeOn']
scopeOff_idxs = [j for j,c in enumerate(consts) if isinstance(c, bytes) and dec(c)=='scopeOff']
print('yaw const idx', yaw_idxs)
print('scopeOn const idx', scopeOn_idxs)
print('scopeOff const idx', scopeOff_idxs)

# Also try without deob for strings - wait PF already deobs

# Find LOAD_CONST of yaw in ops
for label, idxs in [('yaw', yaw_idxs), ('scopeOn', scopeOn_idxs), ('scopeOff', scopeOff_idxs)]:
    for idx in idxs:
        hits = [o for o in ops if o[3]=='LOAD_CONST' and o[4]==idx]
        print(label, 'LOAD_CONST hits', len(hits), 'offs', [h[0] for h in hits[:10]])
