import ros_dump_module as R
data,index=R.load_npk()
co=R.get_code(data,index,0xf5566c6f)
def nm(b): return b.decode('latin1') if isinstance(b,bytes) else str(b)
names=[nm(x) for x in (co.names or [])]
consts=list(co.consts or [])
import struct
def deob(v):
    b=bytearray(struct.pack('<d',v))
    for k in range(8): b[k]^=((7-k)&0xff)
    return struct.unpack('<d',bytes(b))[0]
def cd(c):
    if isinstance(c,R.Code): return '<code %s>'%nm(c.name)
    if isinstance(c,float): return '%r(deob=%r)'%(c,deob(c))
    if isinstance(c,bytes):
        try:return repr(c.decode('utf-8'))
        except:return repr(c)
    return repr(c)
code=co.code if hasattr(co,'code') else None
# get raw bytecode
raw=getattr(co,'co_code',None) or getattr(co,'code',None) or getattr(co,'bytecode',None)
print('attrs',[a for a in dir(co) if not a.startswith('__')])
