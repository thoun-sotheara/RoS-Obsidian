import sys, struct, pprint
import ros_script_decrypt as RS

NPK = r"D:/Game/RosOfflineReborn/ros/script.npk"
TARGET_SIGS = {0x3470f3c, 0xaccc31a5, 0xf5566c6f}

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
    if abs(d) < 1000:
        return d
    return ('raw', raw, 'deob', d)

def walk_codes(co, path=''):
    nm = dec(co.get('name')) if isinstance(co.get('name'), (bytes, str)) else '?'
    fn = co.get('file')
    fn = dec(fn) if isinstance(fn, (bytes, str)) else '?'
    here = path + '/' + nm
    yield here, fn, co
    consts = co.get('consts') or []
    if not isinstance(consts, list):
        return
    for c in consts:
        if isinstance(c, dict) and 'code' in c:
            yield from walk_codes(c, here)

data = open(NPK, 'rb').read()
cnt = struct.unpack_from('<I', data, 4)[0]
io = struct.unpack_from('<I', data, 0x14)[0]

for i in range(cnt):
    b = io + i * 28
    sig, off, ln, oln = struct.unpack_from('<IIII', data, b)
    if sig not in TARGET_SIGS:
        continue
    raw = data[off:off+ln]
    print('=' * 70)
    print('SIG', hex(sig), 'ln', ln)
    try:
        co = PF(RS.member_marshal(raw)).load()
    except Exception as e:
        print('parse fail', e)
        continue
    for here, fn, cobj in walk_codes(co):
        names_raw = cobj.get('names') or []
        if not isinstance(names_raw, list):
            continue
        names = [dec(x) for x in names_raw]
        if 'LeanStateParameter' not in names:
            continue
        code = cobj['code']
        if isinstance(code, str):
            code = code.encode('latin1')
        if not isinstance(code, (bytes, bytearray)):
            print('bad code type', type(code), here)
            continue
        consts = list(cobj.get('consts') or [])
        lean_idx = names.index('LeanStateParameter')
        print()
        print('CODEOBJ', here)
        print(' file', fn.replace('\\', '/'))
        print(' LeanStateParameter name_idx', lean_idx)
        print(' lean-related names:', [n for n in names if 'ean' in n or 'cope' in n or n in ('Left','Right','yaw','Idle')])

        ops = []
        i2 = 0
        while i2 < len(code):
            offb = i2
            neox = code[i2]
            i2 += 1
            std = NEOX2STD.get(neox)
            opn = STD_NAME.get(std, '??neox%d' % neox) if std is not None else '??neox%d' % neox
            if neox >= HAVE_ARG:
                arg = code[i2] | (code[i2+1] << 8)
                i2 += 2
            else:
                arg = None
            ops.append((offb, neox, std, opn, arg))

        store_ks = [k for k, o in enumerate(ops) if o[3] in ('STORE_NAME', 'STORE_GLOBAL') and o[4] == lean_idx]
        print(' STORE sites:', [(ops[k][0], ops[k][3]) for k in store_ks])
        if not store_ks:
            for k, o in enumerate(ops):
                if o[4] == lean_idx and o[3] in (
                    'STORE_NAME','STORE_GLOBAL','LOAD_NAME','LOAD_GLOBAL','STORE_ATTR','LOAD_ATTR'
                ):
                    print('  ref', o[0], o[3], 'neox', o[1])
            continue

        for sk in store_ks:
            start = max(0, sk - 100)
            print('--- disasm ---')
            for k in range(start, sk + 1):
                offb, neox, std, opn, arg = ops[k]
                extra = ''
                if opn == 'LOAD_CONST' and arg is not None and arg < len(consts):
                    cv = consts[arg]
                    if isinstance(cv, dict) and 'code' in cv:
                        extra = ' <code %s>' % dec(cv.get('name'))
                    elif isinstance(cv, float):
                        extra = ' raw=%r deob=%r prefer=%r' % (cv, deob_float(cv), prefer_float(cv))
                    elif isinstance(cv, bytes):
                        extra = ' %r' % dec(cv)
                    else:
                        extra = ' %r' % (cv,)
                elif opn in ('LOAD_NAME','STORE_NAME','LOAD_GLOBAL','STORE_GLOBAL','LOAD_ATTR','STORE_ATTR','IMPORT_NAME','IMPORT_FROM') and arg is not None and arg < len(names):
                    extra = ' ' + names[arg]
                elif arg is not None:
                    extra = ' %r' % arg
                print('  %4d %-22s%s%s' % (offb, opn, extra, ' <<<' if k == sk else ''))

            sim_start = 0
            for k in range(sk - 1, -1, -1):
                if ops[k][3] in ('STORE_NAME', 'STORE_GLOBAL'):
                    sim_start = k + 1
                    break
            stack = []
            names_env = {}

            def resolve_const(arg):
                cv = consts[arg]
                if isinstance(cv, dict) and 'code' in cv:
                    return ('code', dec(cv.get('name')))
                if isinstance(cv, float):
                    return prefer_float(cv)
                if isinstance(cv, bytes):
                    return dec(cv)
                return cv

            for k in range(sim_start, sk + 1):
                offb, neox, std, opn, arg = ops[k]
                if opn == 'LOAD_CONST':
                    stack.append(resolve_const(arg))
                elif opn == 'LOAD_NAME':
                    nm = names[arg] if arg < len(names) else '?'
                    stack.append(names_env[nm] if nm in names_env else ('NAME', nm))
                elif opn == 'LOAD_GLOBAL':
                    nm = names[arg] if arg < len(names) else '?'
                    stack.append(names_env.get(nm, ('GLOBAL', nm)))
                elif opn == 'BUILD_MAP':
                    stack.append({})
                elif opn == 'STORE_MAP':
                    val = stack.pop(); key = stack.pop()
                    if not isinstance(stack[-1], dict):
                        print('STORE_MAP bad TOS', stack[-1])
                        break
                    stack[-1][key] = val
                elif opn == 'BUILD_LIST':
                    n = arg or 0
                    stack.append([stack.pop() for _ in range(n)][::-1])
                elif opn == 'BUILD_TUPLE':
                    n = arg or 0
                    stack.append(tuple([stack.pop() for _ in range(n)][::-1]))
                elif opn == 'DUP_TOP':
                    stack.append(stack[-1])
                elif opn == 'POP_TOP':
                    if stack: stack.pop()
                elif opn == 'UNARY_NEGATIVE':
                    v = stack.pop()
                    stack.append(-v if isinstance(v, (int, float)) else ('NEG', v))
                elif opn == 'LOAD_ATTR':
                    base = stack.pop()
                    stack.append(('ATTR', base, names[arg] if arg < len(names) else arg))
                elif opn == 'CALL_FUNCTION':
                    na = arg & 0xff; nk = (arg >> 8) & 0xff
                    for _ in range(nk):
                        stack.pop(); stack.pop()
                    for _ in range(na):
                        stack.pop()
                    stack.pop(); stack.append(('CALL',))
                elif opn in ('STORE_NAME', 'STORE_GLOBAL') and arg == lean_idx:
                    result = stack.pop()
                    print()
                    print('*** RECONSTRUCTED LeanStateParameter ***')
                    pprint.pprint(result, width=140)
                    if isinstance(result, dict):
                        for kk, vv in result.items():
                            print(' key', repr(kk), type(kk).__name__, '->', repr(vv))
                elif opn in ('STORE_NAME', 'STORE_GLOBAL'):
                    val = stack.pop() if stack else None
                    names_env[names[arg] if arg < len(names) else '?'] = val
                elif opn == 'MAKE_FUNCTION':
                    n = arg or 0
                    for _ in range(n):
                        stack.pop()
                    stack.pop(); stack.append(('FUNC',))
                elif opn == 'IMPORT_NAME':
                    if len(stack) >= 2:
                        stack.pop(); stack.pop()
                    stack.append(('IMPORT', names[arg] if arg < len(names) else arg))
                elif opn == 'IMPORT_FROM':
                    stack.append(('FROM', names[arg] if arg < len(names) else arg))
                elif opn in ('BINARY_ADD','BINARY_SUBTRACT','BINARY_MULTIPLY','BINARY_DIVIDE','BINARY_MODULO','BINARY_SUBSCR','COMPARE_OP'):
                    b2 = stack.pop(); a2 = stack.pop(); stack.append((opn, a2, b2))
                elif opn in ('JUMP_FORWARD','JUMP_ABSOLUTE','POP_JUMP_IF_FALSE','POP_JUMP_IF_TRUE',
                             'SETUP_LOOP','SETUP_EXCEPT','SETUP_FINALLY','CONTINUE_LOOP','FOR_ITER',
                             'SETUP_WITH','WITH_CLEANUP','END_FINALLY','POP_BLOCK','BREAK_LOOP'):
                    pass
                elif opn == 'ROT_TWO' and len(stack) >= 2:
                    stack[-1], stack[-2] = stack[-2], stack[-1]
                elif opn == 'ROT_THREE' and len(stack) >= 3:
                    a2 = stack.pop(); b2 = stack.pop(); c2 = stack.pop()
                    stack.extend([a2, c2, b2])
                elif opn == 'BUILD_CLASS':
                    methods = stack.pop() if stack else None
                    bases = stack.pop() if stack else None
                    name = stack.pop() if stack else None
                    stack.append(('CLASS', name, bases, methods))
                elif opn == 'LOAD_LOCALS':
                    stack.append({})
                elif opn == 'STORE_SUBSCR':
                    # TOS = value was already? actually STORE_SUBSCR: TOS=key, TOS1=container? No:
                    # STORE_SUBSCR: TOS is key, TOS1 is container, TOS2 is value. Pops all 3.
                    key = stack.pop(); cont = stack.pop(); val = stack.pop()
                    if isinstance(cont, dict):
                        cont[key] = val
                    stack.append(cont)  # not pushed back in real py - actually doesn't push. fix:
                    # real STORE_SUBSCR does not push. Undo:
                    stack.pop()  # remove wrongly pushed - wait we didn't push cont back correctly
                    # redo properly:
                    # we already popped key, cont, val - nothing should be pushed
                    if isinstance(cont, dict):
                        cont[key] = val
                    # cont may still be referenced if it's the map we care about - but if it was only on stack, we lost it
                    # For dict literal construction STORE_MAP is used, not STORE_SUBSCR
                else:
                    print('  unhandled', opn, 'at', offb, 'depth', len(stack))
