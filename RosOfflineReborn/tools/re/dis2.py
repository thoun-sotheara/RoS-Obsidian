# Corrected NeoX disassembler. ENC maps neox_opcode -> standard py2.7 opcode.
import sys, struct, dis, opcode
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

OPNAME = opcode.opname  # standard py2.7-ish names via host; fallback table below
HAVE_ARG_STD = 90
cmp_op = opcode.cmp_op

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
        std=ENC.get(neox)
        if std is None:
            print('%4d  ??neox=%d'%(off,neox)); continue
        opn=OPNAME[std] if std<len(OPNAME) else 'op%d'%std
        if std<HAVE_ARG_STD:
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
    sig=int(sys.argv[1],16)
    want=set(sys.argv[2:])
    root=R.get_code(data,index,sig)
    stack=[root]
    while stack:
        co=stack.pop(0)
        kids=[c for c in (co.consts or []) if isinstance(c,R.Code)]
        if (not want) or nm(co.name) in want:
            disas(co)
        stack.extend(kids)
