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
# raw byte listing 378..462
print("bytes 378..462:")
for p in range(378,462):
    print(p, code[p])
