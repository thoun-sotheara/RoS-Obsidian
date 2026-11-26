# Corrected NeoX disassembler. ENC maps neox_byte -> std_opcode (per neox-tools).
# Extracts module-level `NAME = const` pairs. Usage:
#   python disas2.py <sig_hex> [codeobj_name]           # full disasm
#   python disas2.py <sig_hex> --assign <NAME substr>   # print NAME=value assignments matching substr
import sys
import ros_dump_module as R

ENC = {0:0,1:38,2:46,3:37,4:66,5:12,10:35,11:67,12:81,13:32,15:9,19:63,20:70,21:44,22:36,
23:39,24:57,25:10,26:52,27:13,28:49,30:86,31:87,32:88,33:89,40:24,41:25,42:26,43:27,50:14,
51:15,52:16,53:17,54:8,55:21,56:55,57:82,58:34,59:22,60:65,61:6,62:58,63:71,64:43,65:30,
66:19,67:5,68:60,71:53,72:42,73:3,74:48,75:84,76:77,77:78,78:85,79:47,80:51,81:54,82:50,
83:83,84:74,85:64,86:31,87:72,88:45,89:33,90:145,91:159,92:125,93:149,94:157,95:132,96:95,
97:113,98:111,99:138,100:153,101:101,102:135,103:90,104:99,105:151,106:96,107:114,108:134,
109:116,110:156,111:105,112:130,113:137,114:148,115:172,116:155,119:103,120:158,121:128,
122:110,124:97,125:104,126:118,130:93,131:131,132:136,133:115,134:100,135:120,136:129,
137:102,140:140,141:141,142:142,143:94,173:173,146:109,147:123}
STD = {1:'POP_TOP',3:'ROT_THREE',4:'DUP_TOP',68:'GET_ITER',83:'RETURN_VALUE',
84:'IMPORT_STAR',87:'POP_BLOCK',88:'END_FINALLY',89:'BUILD_CLASS',90:'STORE_NAME',
95:'STORE_ATTR',97:'STORE_GLOBAL',100:'LOAD_CONST',101:'LOAD_NAME',102:'BUILD_TUPLE',
103:'BUILD_LIST',105:'BUILD_MAP',106:'LOAD_ATTR',107:'COMPARE_OP',108:'IMPORT_NAME',
109:'IMPORT_FROM',110:'JUMP_FORWARD',113:'JUMP_ABSOLUTE',116:'LOAD_GLOBAL',
120:'SETUP_LOOP',124:'LOAD_FAST',125:'STORE_FAST',131:'CALL_FUNCTION',
132:'MAKE_FUNCTION',140:'CALL_FUNCTION_VAR',20:'BINARY_MULTIPLY',23:'BINARY_ADD',
24:'BINARY_SUBTRACT',21:'BINARY_DIVIDE'}
HAVE_ARG = 90

def nm(b):
    try: return b.decode('latin1') if isinstance(b, bytes) else str(b)
    except Exception: return repr(b)
def cdisp(c):
    if isinstance(c, R.Code): return '<code %s>' % nm(c.name)
    if isinstance(c, bytes):
        try: return repr(c.decode('utf-8'))
        except Exception: return repr(c)
    return repr(c)

def decode(co):
    code = co.code
    names = [nm(x) for x in (co.names or [])]
    consts = list(co.consts or [])
    ops = []
    i = 0; n = len(code)
    while i < n:
        neox = code[i]; off = i; i += 1
        std = ENC.get(neox)
        if std is None:
            ops.append((off, 'BAD_%d' % neox, None)); continue
        opn = STD.get(std, 'op%d' % std)
        if std >= HAVE_ARG:
            arg = code[i] | (code[i+1] << 8); i += 2
            ops.append((off, opn, arg))
        else:
            ops.append((off, opn, None))
    return ops, names, consts

def main():
    data, index = R.load_npk()
    sig = int(sys.argv[1], 16)
    root = R.get_code(data, index, sig)
    if len(sys.argv) > 2 and sys.argv[2] == '--assign':
        sub = sys.argv[3] if len(sys.argv) > 3 else ''
        stack = [root]
        while stack:
            co = stack.pop()
            stack.extend([c for c in (co.consts or []) if isinstance(c, R.Code)])
            ops, names, consts = decode(co)
            # scan for LOAD_CONST k ; STORE_NAME j   (and LOAD_NAME/LOAD_ATTR chains ignored)
            for a in range(len(ops)-1):
                o0, op0, arg0 = ops[a]
                o1, op1, arg1 = ops[a+1]
                if op1 == 'STORE_NAME' and arg1 is not None and arg1 < len(names):
                    nam = names[arg1]
                    if sub and sub.lower() not in nam.lower(): continue
                    if op0 == 'LOAD_CONST' and arg0 is not None and arg0 < len(consts):
                        print('%s = %s' % (nam, cdisp(consts[arg0])))
                    elif op0 in ('BUILD_MAP','BUILD_LIST','BUILD_TUPLE'):
                        print('%s = <%s>' % (nam, op0))
        return
    want = set(sys.argv[2:])
    stack = [root]
    while stack:
        co = stack.pop()
        stack.extend([c for c in (co.consts or []) if isinstance(c, R.Code)])
        if want and nm(co.name) not in want: continue
        ops, names, consts = decode(co)
        print('--- %s ---' % nm(co.name))
        print('NAMES:', names)
        for off, opn, arg in ops:
            if arg is None: print('%4d  %s' % (off, opn))
            else:
                extra = ''
                if opn in ('STORE_NAME','LOAD_NAME','LOAD_GLOBAL','STORE_GLOBAL','LOAD_ATTR','STORE_ATTR','IMPORT_NAME','IMPORT_FROM'):
                    extra = names[arg] if arg < len(names) else '?'
                elif opn == 'LOAD_CONST':
                    extra = cdisp(consts[arg]) if arg < len(consts) else '?'
                print('%4d  %-20s %d  (%s)' % (off, opn, arg, extra))
        print()

main()
