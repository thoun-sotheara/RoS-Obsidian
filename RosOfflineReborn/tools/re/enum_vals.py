import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_dump_module as R
# extract integer enum member values by walking the class-body code object:
# pattern in py2 enum/class: LOAD_CONST <int> ; STORE_NAME <member>
# We reconstruct via co_names + co_consts ordering using a light bytecode pass
# but since opcode map is unreliable, just print consts + names of the target code obj.
data,index=R.load_npk()
sig=int(sys.argv[1],16); want=set(sys.argv[2:])
root=R.get_code(data,index,sig); stack=[root]
def nm(b):
    return b.decode('latin1') if isinstance(b,bytes) else str(b)
while stack:
    co=stack.pop(0)
    kids=[c for c in (co.consts or []) if isinstance(c,R.Code)]
    if (not want) or nm(co.name) in want:
        print('=== %s ==='% nm(co.name))
        print('names:', [nm(x) for x in (co.names or [])])
        print('consts:', [ (nm(c.name) if isinstance(c,R.Code) else c) for c in (co.consts or [])])
    stack.extend(kids)
