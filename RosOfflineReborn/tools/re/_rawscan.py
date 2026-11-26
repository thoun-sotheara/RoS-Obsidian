import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_dump_module as R
def nm(b):
    try: return b.decode('latin1') if isinstance(b,bytes) else str(b)
    except: return repr(b)
data,index=R.load_npk()
co=R.get_code(data,index,int('65449d76',16))
code=bytes(co.code)
names=[nm(x) for x in (co.names or [])]
consts=list(co.consts or [])
# find every LOAD_CONST (op 101) of a const index in 40..66 and print op-triple + following triple
print("names 40..50:", {i:names[i] for i in range(40,51)})
i=0; n=len(code)
# scan for byte 101 as opcode at 3-aligned-ish positions by brute: check every position
for p in range(n-5):
    if code[p]==101:
        ci = code[p+1]|(code[p+2]<<8)
        if 40 <= ci <= 66:
            nxt_op = code[p+3]; na = code[p+4]|(code[p+5]<<8)
            nmn = names[na] if na < len(names) else '?'
            cval = consts[ci] if ci < len(consts) else None
            print("pos=%d LOAD_CONST[%d]=%r  THEN op=%d arg=%d name=%s" % (p, ci, cval, nxt_op, na, nmn))
