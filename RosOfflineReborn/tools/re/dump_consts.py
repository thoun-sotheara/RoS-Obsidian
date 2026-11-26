# dump varnames/names/consts for specific functions in a module (reliable marshal data)
import sys, struct
import ros_dump_module as R

def deob_float(v):
    # NeoX obfuscates binary doubles: byte k XOR (7-k)&0xff  (same rule as strings, L=8)
    b=bytearray(struct.pack('<d', v))
    for k in range(8): b[k]^=((8-1-k)&0xff)
    return struct.unpack('<d', bytes(b))[0]

def nm(b):
    try: return b.decode('latin1') if isinstance(b,bytes) else str(b)
    except: return repr(b)

def cdisp(c):
    if isinstance(c,R.Code): return '<code %s argc=%d>'%(nm(c.name),c.argcount)
    if isinstance(c,bytes):
        try: return repr(c.decode('utf-8'))
        except: return repr(c)
    if isinstance(c,float): return '%r  (deob=%r)'%(c, deob_float(c))
    return repr(c)

data,index=R.load_npk()
sig=int(sys.argv[1],16)
want=set(sys.argv[2:])
root=R.get_code(data,index,sig)
stack=[root]
while stack:
    co=stack.pop(0)
    kids=[c for c in (co.consts or []) if isinstance(c,R.Code)]
    if (not want) or nm(co.name) in want:
        print('==== %s (argc=%d) ===='%(nm(co.name),co.argcount))
        print('  VARNAMES:',[nm(x) for x in (co.varnames or [])])
        print('  NAMES   :',[nm(x) for x in (co.names or [])])
        print('  CONSTS  :')
        for j,c in enumerate(co.consts or []):
            print('     [%d] %s'%(j,cdisp(c)))
        print()
    stack.extend(kids)
