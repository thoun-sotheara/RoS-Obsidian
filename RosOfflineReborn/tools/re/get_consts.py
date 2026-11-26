# Dump raw co_consts (in order) and co_names for named code objects in a module.
# Usage: python get_consts.py <sig_hex> [name1 name2 ...]
import sys
import ros_dump_module as R

def nm(b):
    try: return b.decode('latin1') if isinstance(b, bytes) else str(b)
    except Exception: return repr(b)

def cdisp(c):
    if isinstance(c, R.Code): return '<code %s>' % nm(c.name)
    if isinstance(c, bytes):
        try: return repr(c.decode('utf-8'))
        except Exception: return repr(c)
    return repr(c)

data, index = R.load_npk()
sig = int(sys.argv[1], 16)
want = set(sys.argv[2:])
root = R.get_code(data, index, sig)
stack = [root]
while stack:
    co = stack.pop()
    kids = [c for c in (co.consts or []) if isinstance(c, R.Code)]
    if (not want) or nm(co.name) in want:
        print('=== %s ===' % nm(co.name))
        print('NAMES:', [nm(x) for x in (co.names or [])])
        print('CONSTS:')
        for i, c in enumerate(co.consts or []):
            print('  [%d] %s' % (i, cdisp(c)))
        print()
    stack.extend(kids)
