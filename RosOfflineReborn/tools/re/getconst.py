import sys, struct
import ros_dump_module as R
data,index=R.load_npk()
sig=int(sys.argv[1],16); idx=int(sys.argv[2])
co=R.get_code(data,index,sig)
c=co.consts[idx]
def deob(f):
    b=bytearray(struct.pack('<d',f))
    for k in range(8): b[k]^=((8-1-k)&0xff)
    return struct.unpack('<d',bytes(b))[0]
print("const[%d] type=%s val=%r"%(idx,type(c).__name__,c))
if isinstance(c,float): print("  deob=",deob(c))
