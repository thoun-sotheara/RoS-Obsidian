import sys, struct
import ros_dump_module as R
# neox byte -> std opcode (verified map from dis3.py)
ENC = {0:0,1:38,2:46,3:37,4:66,5:12,10:35,11:67,12:81,13:32,15:9,19:63,20:70,21:44,22:36,
23:39,24:57,25:10,26:52,27:13,28:49,30:86,31:87,32:88,33:89,40:24,41:25,42:26,43:27,50:14,
51:15,52:16,53:17,54:8,55:21,56:55,57:82,58:34,59:22,60:65,61:6,62:58,63:71,64:43,65:30,
66:19,67:5,68:60,71:53,72:42,73:3,74:48,75:84,76:77,77:78,78:85,79:47,80:51,81:54,82:50,
83:83,84:74,85:64,86:31,87:72,88:45,89:33,90:145,91:159,92:125,93:149,94:157,95:132,96:95,
97:113,98:111,99:138,100:153,101:101,102:135,103:90,104:99,105:151,106:96,107:114,108:134,
109:116,110:156,111:105,112:130,113:137,114:148,115:172,116:155,119:103,120:158,121:128,
122:110,124:97,125:104,126:118,130:93,131:131,132:136,133:115,134:100,135:120,136:129,
137:102,140:140,141:141,142:142,143:94,173:173,146:109,147:123}
# std opcode -> (name, has_arg)  ; we need the REAL cpython std op meanings
STD = {0:'STOP_CODE',1:'POP_TOP',2:'ROT_TWO',3:'ROT_THREE',4:'DUP_TOP',5:'ROT_FOUR',9:'NOP',
10:'UNARY_POSITIVE',11:'UNARY_NEGATIVE',12:'UNARY_NOT',13:'UNARY_CONVERT',15:'UNARY_INVERT',
19:'BINARY_POWER',20:'BINARY_MULTIPLY',21:'BINARY_DIVIDE',22:'BINARY_MODULO',23:'BINARY_ADD',
24:'BINARY_SUBTRACT',25:'BINARY_SUBSCR',26:'BINARY_FLOOR_DIVIDE',27:'BINARY_TRUE_DIVIDE',
28:'INPLACE_FLOOR_DIVIDE',29:'INPLACE_TRUE_DIVIDE',30:'SLICE+0',31:'SLICE+1',32:'SLICE+2',
33:'SLICE+3',54:'STORE_MAP',55:'INPLACE_ADD',56:'INPLACE_SUBTRACT',57:'INPLACE_MULTIPLY',
59:'INPLACE_MODULO',60:'STORE_SUBSCR',61:'DELETE_SUBSCR',62:'BINARY_LSHIFT',63:'BINARY_RSHIFT',
64:'BINARY_AND',65:'BINARY_XOR',66:'BINARY_OR',68:'GET_ITER',71:'PRINT_ITEM',72:'PRINT_NEWLINE',
80:'BREAK_LOOP',81:'WITH_CLEANUP',83:'RETURN_VALUE',84:'IMPORT_STAR',85:'EXEC_STMT',
86:'YIELD_VALUE',87:'POP_BLOCK',88:'END_FINALLY',89:'BUILD_CLASS',90:'STORE_NAME',
91:'DELETE_NAME',92:'UNPACK_SEQUENCE',93:'FOR_ITER',94:'LIST_APPEND',95:'STORE_ATTR',
96:'DELETE_ATTR',97:'STORE_GLOBAL',98:'DELETE_GLOBAL',99:'DUP_TOPX',100:'LOAD_CONST',
101:'LOAD_NAME',102:'BUILD_TUPLE',103:'BUILD_LIST',104:'BUILD_SET',105:'BUILD_MAP',
106:'LOAD_ATTR',107:'COMPARE_OP',108:'IMPORT_NAME',109:'IMPORT_FROM',110:'JUMP_FORWARD',
111:'JUMP_IF_FALSE_OR_POP',112:'JUMP_IF_TRUE_OR_POP',113:'JUMP_ABSOLUTE',114:'POP_JUMP_IF_FALSE',
115:'POP_JUMP_IF_TRUE',116:'LOAD_GLOBAL',119:'CONTINUE_LOOP',120:'SETUP_LOOP',121:'SETUP_EXCEPT',
122:'SETUP_FINALLY',124:'LOAD_FAST',125:'STORE_FAST',126:'DELETE_FAST',130:'RAISE_VARARGS',
131:'CALL_FUNCTION',132:'MAKE_FUNCTION',133:'BUILD_SLICE',134:'MAKE_CLOSURE',135:'LOAD_CLOSURE',
136:'LOAD_DEREF',137:'STORE_DEREF',140:'CALL_FUNCTION_VAR',141:'CALL_FUNCTION_KW',
142:'CALL_FUNCTION_VAR_KW',143:'SETUP_WITH',145:'SET_ADD',146:'MAP_ADD',147:'EXTENDED_ARG',
148:'?148',151:'?151',153:'?153',155:'?155',157:'?157',159:'?159',172:'?172',173:'?173',
149:'?149',150:'?150',156:'?156',158:'?158',172:'?172'}
HAVE_ARG=90
cmp_op=('<','<=','==','!=','>','>=','in','not in','is','is not','exc','BAD')
def nm(b):
    try: return b.decode('latin1') if isinstance(b,bytes) else str(b)
    except: return repr(b)
def cd(c):
    if isinstance(c,R.Code): return '<code %s>'%nm(c.name)
    if isinstance(c,bytes):
        try: return repr(c.decode('latin1'))
        except: return repr(c)
    return repr(c)
def disas(co):
    code=co.code
    if isinstance(code,str): code=code.encode('latin1')
    names=[nm(x) for x in (co.names or [])]
    varn=[nm(x) for x in (co.varnames or [])]
    consts=list(co.consts or [])
    free=[nm(x) for x in (co.freevars or [])]+[nm(x) for x in (co.cellvars or [])]
    print('--- %s (argc=%d) ---'%(nm(co.name),co.argcount))
    i=0; n=len(code)
    while i<n:
        neox=code[i]; off=i; i+=1
        std=ENC.get(neox)
        if std is None:
            print('%4d  ??neox=%d'%(off,neox)); continue
        opn=STD.get(std,'op%d'%std)
        if std<HAVE_ARG:
            print('%4d  %s'%(off,opn))
        else:
            if i+1>=n: break
            arg=code[i]|(code[i+1]<<8); i+=2
            ex=''
            if opn in('LOAD_GLOBAL','LOAD_NAME','STORE_NAME','LOAD_ATTR','STORE_ATTR','IMPORT_NAME','IMPORT_FROM','STORE_GLOBAL','DELETE_ATTR'):
                ex=names[arg] if arg<len(names) else '?n%d'%arg
            elif opn in('LOAD_FAST','STORE_FAST','DELETE_FAST'):
                ex=varn[arg] if arg<len(varn) else '?v%d'%arg
            elif opn in('LOAD_DEREF','STORE_DEREF','LOAD_CLOSURE'):
                ex=free[arg] if arg<len(free) else '?'
            elif opn=='LOAD_CONST':
                ex=cd(consts[arg]) if arg<len(consts) else '?c%d'%arg
            elif opn=='COMPARE_OP':
                ex=cmp_op[arg] if arg<len(cmp_op) else '?'
            elif opn.startswith('CALL_FUNCTION'):
                ex='pos=%d kw=%d'%(arg&0xff,(arg>>8)&0xff)
            else:
                ex=str(arg)
            print('%4d  %-20s %d  (%s)'%(off,opn,arg,ex))
    print()
if __name__=='__main__':
    data,index=R.load_npk()
    sig=int(sys.argv[1],16); want=set(sys.argv[2:])
    root=R.get_code(data,index,sig); stack=[root]
    while stack:
        co=stack.pop(0)
        kids=[c for c in (co.consts or []) if isinstance(c,R.Code)]
        if (not want) or nm(co.name) in want: disas(co)
        stack.extend(kids)
