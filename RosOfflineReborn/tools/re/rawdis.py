import sys
import ros_dump_module as R
data,index=R.load_npk()
sig=int(sys.argv[1],16)
want=sys.argv[2] if len(sys.argv)>2 else None
root=R.get_code(data,index,sig); stack=[root]
def nm(b):
    try: return b.decode('latin1') if isinstance(b,bytes) else str(b)
    except: return repr(b)
while stack:
    co=stack.pop(0)
    stack.extend([c for c in (co.consts or []) if isinstance(c,R.Code)])
    if want and nm(co.name)!=want: continue
    print("=== %s argc=%d ==="%(nm(co.name),co.argcount))
    print("RAW:", list(co.code))
