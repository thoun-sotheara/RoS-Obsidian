import sys, struct
import ros_dump_module as R
# Corrected neox->std opcode map for THIS RoS build, derived by decoding known fns.
N2S = {
 155:116, # LOAD_GLOBAL
 131:131, # CALL_FUNCTION
 93:124,  # LOAD_FAST
 104:125, # STORE_FAST
 74:83,   # RETURN_VALUE
 63:24,   # BINARY_SUBTRACT
 67:23,   # BINARY_ADD
 37:20,   # BINARY_MULTIPLY
 10:21,   # BINARY_DIVIDE
 151:107, # COMPARE_OP
 148:114, # POP_JUMP_IF_FALSE
 96:106,  # LOAD_ATTR
 101:100, # LOAD_CONST
 # extend below as discovered:
 149:115, # POP_JUMP_IF_TRUE (guess, verify)
 156:110, # JUMP_FORWARD (guess)
 137:113, # JUMP_ABSOLUTE (guess)
 135:102, # BUILD_TUPLE (guess)
 90:90,   # STORE_NAME
 145:106,
}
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
143:'SETUP_WITH',145:'SET_ADD',146:'MAP_ADD'}
HAVE_ARG=90
cmp_op=('<','<=','==','!=','>','>=','in','not in','is','is not','exc','BAD')
def nm(b):
    try: return b.decode('latin1') if isinstance(b,bytes) else str(b)
    except: return repr(b)
def cd(c):
    if isinstance(c,R.Code): return '<code %s>'%nm(c.name)
    if isinstance(c,bytes):
        try: return repr(c.decode('utf-8'))
        except: return repr(c)
    if isinstance(c,float):
        b=bytearray(struct.pack('<d',c))
        for k in range(8): b[k]^=((8-1-k)&0xff)
        return '%r'%struct.unpack('<d',bytes(b))[0]
    return repr(c)
def disas(co):
    code=co.code
    names=[nm(x) for x in (co.names or [])]
    varn=[nm(x) for x in (co.varnames or [])]
    consts=list(co.consts or [])
    free=[nm(x) for x in (co.freevars or [])]+[nm(x) for x in (co.cellvars or [])]
    print('--- %s (argc=%d) ---'%(nm(co.name),co.argcount))
    i=0; n=len(code)
    while i<n:
        neox=code[i]; off=i; i+=1
        std=N2S.get(neox)
        if std is None:
            # unknown: assume HAS ARG if next looks like arg; print raw
            print('%4d  ??neox=%d  (next=%d,%d)'%(off,neox,code[i] if i<n else -1, code[i+1] if i+1<n else -1))
            i+=2
            continue
        opn=STD.get(std,'op%d'%std)
        if std<HAVE_ARG:
            print('%4d  %s'%(off,opn))
        else:
            arg=code[i]|(code[i+1]<<8); i+=2
            ex=''
            if opn in('LOAD_GLOBAL','LOAD_NAME','STORE_NAME','LOAD_ATTR','STORE_ATTR','IMPORT_NAME','IMPORT_FROM','STORE_GLOBAL','DELETE_ATTR'):
                ex=names[arg] if arg<len(names) else '?'
            elif opn in('LOAD_FAST','STORE_FAST','DELETE_FAST'):
                ex=varn[arg] if arg<len(varn) else '?'
            elif opn in('LOAD_DEREF','STORE_DEREF','LOAD_CLOSURE'):
                ex=free[arg] if arg<len(free) else '?'
            elif opn=='LOAD_CONST':
                ex=cd(consts[arg]) if arg<len(consts) else '?'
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
