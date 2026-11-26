import sys, ros_dump_module as R
data,index=R.load_npk()
def nm(b):
    try: return b.decode('latin1') if isinstance(b,bytes) else str(b)
    except: return repr(b)
co=R.get_code(data,index,int(sys.argv[1],16))
names=[nm(x) for x in (co.names or [])]
print("attrs:",[a for a in dir(co) if not a.startswith('__')])
raw=None
for a in ['code','co_code','bytecode','raw']:
    if hasattr(co,a):
        raw=getattr(co,a); print("using",a,type(raw)); break
b=raw if isinstance(raw,(bytes,bytearray)) else None
if b is None:
    print("no raw bytes"); sys.exit()
# Python2 bytecode: opcodes. LOAD_NAME=101(0x65), STORE_NAME=90(0x5a), each with 2-byte arg
i=0; pairs=[]
HAVE_ARG=90
import struct
while i < len(b):
    op=b[i]
    if op>=HAVE_ARG:
        arg=b[i+1]|(b[i+2]<<8); i+=3
    else:
        arg=None; i+=1
    pairs.append((op,arg))
# print load/store sequence
last_load=None
for op,arg in pairs:
    if op==101: # LOAD_NAME
        last_load=names[arg] if arg is not None and arg<len(names) else '?'
    elif op==90: # STORE_NAME
        tgt=names[arg] if arg is not None and arg<len(names) else '?'
        print("%s = %s"%(tgt,last_load))
