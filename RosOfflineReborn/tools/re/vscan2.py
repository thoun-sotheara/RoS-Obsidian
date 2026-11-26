import ros_dump_module as R, struct
data,index=R.load_npk()
co=R.get_code(data,index,0xf5566c6f)
def nm(b): return b.decode('latin1') if isinstance(b,bytes) else str(b)
names=[nm(x) for x in (co.names or [])]
consts=list(co.consts or [])
def deob(v):
    b=bytearray(struct.pack('<d',v))
    for k in range(8): b[k]^=((7-k)&0xff)
    return struct.unpack('<d',bytes(b))[0]
def cv(c):
    if isinstance(c,R.Code): return '<%s>'%nm(c.name)
    if isinstance(c,float): return '%g(deob=%g)'%(c,deob(c))
    if isinstance(c,bytes):
        try:return repr(c.decode('utf-8'))
        except:return repr(c)
    return repr(c)
code=bytes(co.code)
# NeoX opcodes (verified): LOAD_CONST=101, STORE_NAME=157, LOAD_NAME=153
HAVE_ARG=90  # in std py2 opcodes>=90 have arg; but NeoX shuffled. We'll treat specific known opcodes.
# We only need to walk: find STORE_NAME(157) and look back for immediately preceding LOAD_CONST(101).
# Need arg sizes: assume 2-byte little-endian arg for opcodes that take args.
# Determine which opcodes have args by NeoX map? Simplest: linear scan assuming every opcode with code in argset has 2-byte arg.
ARGOPS=set([101,157,153,90,131,124,100,116,106,102,103,104,105,107,108,109,110,111,112,113,114,115,120,121,125,126,127,130,132,133,134,135,136,137,140,141,142,143,145,146,147,148,149,151,155,156,158,159,172,173,93,94,95,96,97,99])
i=0;n=len(code);last_const=None
out=[]
while i<n:
    op=code[i]
    if op>=90 or op in ARGOPS:
        arg=code[i+1]|(code[i+2]<<8); i+=3
    else:
        arg=None; i+=1
    if op==101: last_const=arg
    if op==157:
        val = cv(consts[last_const]) if last_const is not None and last_const<len(consts) else '?'
        tgt = names[arg] if arg<len(names) else '?'
        out.append((tgt,val))
        last_const=None
for t,v in out:
    if any(k in t for k in ['VAULT','CLIMB','CAMERA_ROTATE','COLLIDE','ROTATE_RATIO']):
        print('%-34s = %s'%(t,v))
print('---ALL count',len(out))
