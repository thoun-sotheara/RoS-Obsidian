# -*- coding: utf-8 -*-
import struct, sys
import ros_dump_module as R
import disas_one as D  # reuse ENC/DEC/STD tables

def deob_float(v):
    b=bytearray(struct.pack('<d', v))
    for k in range(8): b[k]^=((8-1-k)&0xff)
    return struct.unpack('<d', bytes(b))[0]

def nm(b):
    try: return b.decode('latin1') if isinstance(b,bytes) else str(b)
    except: return repr(b)

def cdisp(c):
    if isinstance(c,R.Code): return '<code %s>'%nm(c.name)
    if isinstance(c,bytes):
        try: return repr(c.decode('utf-8'))
        except: return repr(c)
    if isinstance(c,float): return '%r(deob=%r)'%(c,deob_float(c))
    return repr(c)

data,index=R.load_npk()
sig=int(sys.argv[1],16)
target=sys.argv[2] if len(sys.argv)>2 else 'CAPSULE_PARAMS'
co=R.get_code(data,index,sig)  # module code
names=[nm(x) for x in (co.names or [])]
consts=list(co.consts or [])
code=co.code
HAVE=90
# decode all ops
ops=[]
i=0;n=len(code)
while i<n:
    neox=code[i];off=i;i+=1
    std=D.DEC.get(neox)
    if std is None:
        ops.append((off,'??%d'%neox,None));continue
    opn=D.STD.get(std,'op%d'%std)
    if std<HAVE:
        ops.append((off,opn,None))
    else:
        arg=code[i]|(code[i+1]<<8);i+=2
        ops.append((off,opn,arg))
# find STORE_NAME target
idxs=[j for j,(o,opn,a) in enumerate(ops) if opn=='STORE_NAME' and a is not None and a<len(names) and names[a]==target]
print('store idxs',idxs)
for si in idxs:
    lo=max(0,si-260)
    for j in range(lo,si+1):
        o,opn,a=ops[j]
        ex=''
        if a is not None:
            if opn in('LOAD_NAME','STORE_NAME','LOAD_GLOBAL','LOAD_ATTR','STORE_ATTR'):
                ex=names[a] if a<len(names) else '?'
            elif opn=='LOAD_CONST':
                ex=cdisp(consts[a]) if a<len(consts) else '?'
            else:
                ex=str(a)
        print('%5d %-20s %s'%(o,opn,ex))
    print('==== end %s ===='%target)
