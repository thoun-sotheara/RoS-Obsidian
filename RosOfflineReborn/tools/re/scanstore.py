import sys
import ros_dump_module as R
data,index=R.load_npk()
sig=int(sys.argv[1],16); target=sys.argv[2]
root=R.get_code(data,index,sig)
def nm(b):
    try: return b.decode('latin1') if isinstance(b,bytes) else str(b)
    except: return repr(b)
# only module-level
co=root
names=[nm(x) for x in (co.names or [])]
consts=list(co.consts or [])
if target not in names:
    print("target not in module names"); sys.exit()
ti=names.index(target)
code=co.code; n=len(code); i=0
# scan for any 3-byte op whose arg==ti and opcode in store-ish set, print prev 2 ops raw
hist=[]
while i<n:
    op=code[i]
    if op>=90:
        arg=code[i+1]|(code[i+2]<<8); ln=3
    else:
        arg=None; ln=1
    hist.append((i,op,arg))
    if arg==ti and op in (90,97,95):  # STORE_NAME/GLOBAL/ATTR
        # print window
        w=hist[-6:]
        print("--- store %s (op=%d) at %d ---"%(target,op,i))
        for (o2,op2,a2) in w:
            extra=''
            if op2==100 and a2 is not None and a2<len(consts):
                c=consts[a2]
                extra='CONST=%r'%(c if not isinstance(c,R.Code) else '<code>')
            print("  %4d op=%d arg=%s %s"%(o2,op2,a2,extra))
    i+=ln
