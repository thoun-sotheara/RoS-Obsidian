# -*- coding: utf-8 -*-
# Disassemble specific code objects from a script.npk module using the recovered
# NeoX opcode-deshuffle map. Static only (reads D:/Game/RosOfflineReborn/ros/script.npk).
import struct, sys
import ros_dump_module as R   # reuse rotor+marshal pipeline (Code, P, get_code, load_npk)

# NeoX -> standard py2.7 opcode (from neox-tools pyc_decryptor.opcode_encrypt_map inverted)
ENC = {0:0,1:38,2:46,3:37,4:66,5:12,10:35,11:67,12:81,13:32,15:9,19:63,20:70,21:44,22:36,
23:39,24:57,25:10,26:52,27:13,28:49,30:86,31:87,32:88,33:89,40:24,41:25,42:26,43:27,50:14,
51:15,52:16,53:17,54:8,55:21,56:55,57:82,58:34,59:22,60:65,61:6,62:58,63:71,64:43,65:30,
66:19,67:5,68:60,71:53,72:42,73:3,74:48,75:84,76:77,77:78,78:85,79:47,80:51,81:54,82:50,
83:83,84:74,85:64,86:31,87:72,88:45,89:33,90:145,91:159,92:125,93:149,94:157,95:132,96:95,
97:113,98:111,99:138,100:153,101:101,102:135,103:90,104:99,105:151,106:96,107:114,108:134,
109:116,110:156,111:105,112:130,113:137,114:148,115:172,116:155,119:103,120:158,121:128,
122:110,124:97,125:104,126:118,130:93,131:131,132:136,133:115,134:100,135:120,136:129,
137:102,140:140,141:141,142:142,143:94,173:173,146:109,147:123}
DEC = {v:k for k,v in ENC.items()}  # standard -> neox

# standard py2.7 opname table (subset sufficient here; fill rest as op<N>)
STD = {0:'STOP_CODE',1:'POP_TOP',2:'ROT_TWO',3:'ROT_THREE',4:'DUP_TOP',5:'ROT_FOUR',9:'NOP',
10:'UNARY_POSITIVE',11:'UNARY_NEGATIVE',12:'UNARY_NOT',13:'UNARY_CONVERT',15:'UNARY_INVERT',
19:'BINARY_POWER',20:'BINARY_MULTIPLY',21:'BINARY_DIVIDE',22:'BINARY_MODULO',23:'BINARY_ADD',
24:'BINARY_SUBTRACT',25:'BINARY_SUBSCR',26:'BINARY_FLOOR_DIVIDE',27:'BINARY_TRUE_DIVIDE',
28:'INPLACE_FLOOR_DIVIDE',29:'INPLACE_TRUE_DIVIDE',30:'SLICE+0',31:'SLICE+1',32:'SLICE+2',
33:'SLICE+3',40:'STORE_SLICE+0',54:'STORE_MAP',55:'INPLACE_ADD',56:'INPLACE_SUBTRACT',
57:'INPLACE_MULTIPLY',59:'INPLACE_MODULO',60:'STORE_SUBSCR',61:'DELETE_SUBSCR',
62:'BINARY_LSHIFT',63:'BINARY_RSHIFT',64:'BINARY_AND',65:'BINARY_XOR',66:'BINARY_OR',
68:'GET_ITER',71:'PRINT_ITEM',72:'PRINT_NEWLINE',80:'BREAK_LOOP',81:'WITH_CLEANUP',
83:'RETURN_VALUE',84:'IMPORT_STAR',85:'EXEC_STMT',86:'YIELD_VALUE',87:'POP_BLOCK',
88:'END_FINALLY',89:'BUILD_CLASS',90:'STORE_NAME',91:'DELETE_NAME',92:'UNPACK_SEQUENCE',
93:'FOR_ITER',94:'LIST_APPEND',95:'STORE_ATTR',96:'DELETE_ATTR',97:'STORE_GLOBAL',
98:'DELETE_GLOBAL',99:'DUP_TOPX',100:'LOAD_CONST',101:'LOAD_NAME',102:'BUILD_TUPLE',
103:'BUILD_LIST',104:'BUILD_SET',105:'BUILD_MAP',106:'LOAD_ATTR',107:'COMPARE_OP',
108:'IMPORT_NAME',109:'IMPORT_FROM',110:'JUMP_FORWARD',111:'JUMP_IF_FALSE_OR_POP',
112:'JUMP_IF_TRUE_OR_POP',113:'JUMP_ABSOLUTE',114:'POP_JUMP_IF_FALSE',115:'POP_JUMP_IF_TRUE',
116:'LOAD_GLOBAL',119:'CONTINUE_LOOP',120:'SETUP_LOOP',121:'SETUP_EXCEPT',122:'SETUP_FINALLY',
124:'LOAD_FAST',125:'STORE_FAST',126:'DELETE_FAST',130:'RAISE_VARARGS',131:'CALL_FUNCTION',
132:'MAKE_FUNCTION',133:'BUILD_SLICE',134:'MAKE_CLOSURE',135:'LOAD_CLOSURE',136:'LOAD_DEREF',
137:'STORE_DEREF',140:'CALL_FUNCTION_VAR',141:'CALL_FUNCTION_KW',142:'CALL_FUNCTION_VAR_KW',
143:'SETUP_WITH',146:'SET_ADD',147:'MAP_ADD'}
HAVE_ARG=90
cmp_op=('<','<=','==','!=','>','>=','in','not in','is','is not','exc match','BAD')

def nm(b):
    try: return b.decode('latin1') if isinstance(b,bytes) else str(b)
    except: return repr(b)
def const_disp(c):
    if isinstance(c,R.Code): return '<code %s>'%nm(c.name)
    if isinstance(c,bytes):
        try: return repr(c.decode('utf-8'))
        except: return repr(c)
    return repr(c)

def disas(co):
    code=co.code
    names=[nm(x) for x in (co.names or [])]
    varnames=[nm(x) for x in (co.varnames or [])]
    consts=list(co.consts or [])
    free=[nm(x) for x in (co.freevars or [])]+[nm(x) for x in (co.cellvars or [])]
    print('--- %s (argc=%d) ---'%(nm(co.name),co.argcount))
    print('VARNAMES',varnames)
    print('NAMES   ',names)
    i=0; n=len(code)
    while i<n:
        neox=code[i]; off=i; i+=1
        std=DEC.get(neox)
        if std is None:
            print('%4d  ??neox=%d'%(off,neox)); continue
        opn=STD.get(std,'op%d'%std)
        # Argument width belongs to the decoded CPython opcode.  The encrypted
        # NeoX opcode number has no relationship to HAVE_ARGUMENT.
        if std<HAVE_ARG:
            print('%4d  %s'%(off,opn))
        else:
            arg=code[i]|(code[i+1]<<8); i+=2
            extra=''
            if opn in('LOAD_GLOBAL','LOAD_NAME','STORE_NAME','LOAD_ATTR','STORE_ATTR','IMPORT_NAME','IMPORT_FROM','STORE_GLOBAL'):
                extra=names[arg] if arg<len(names) else '?'
            elif opn in('LOAD_FAST','STORE_FAST'):
                extra=varnames[arg] if arg<len(varnames) else '?'
            elif opn in('LOAD_DEREF','STORE_DEREF','LOAD_CLOSURE'):
                extra=free[arg] if arg<len(free) else '?'
            elif opn=='LOAD_CONST':
                extra=const_disp(consts[arg]) if arg<len(consts) else '?'
            elif opn=='COMPARE_OP':
                extra=cmp_op[arg] if arg<len(cmp_op) else '?'
            elif opn=='CALL_FUNCTION' or opn.startswith('CALL_FUNCTION_'):
                extra='pos=%d kw=%d'%(arg&0xff,(arg>>8)&0xff)
            else:
                extra=str(arg)
            print('%4d  %-22s %d  (%s)'%(off,opn,arg,extra))

if __name__=='__main__':
    data,index=R.load_npk()
    sig=int(sys.argv[1],16)
    want=set(sys.argv[2:])
    root=R.get_code(data,index,sig)
    stack=[root]
    while stack:
        co=stack.pop()
        kids=[c for c in (co.consts or []) if isinstance(c,R.Code)]
        if (not want) or nm(co.name) in want:
            disas(co)
            print()
        stack.extend(kids)
