import sys, ros_dump_module as R
data,index=R.load_npk()
def nm(b):
    try: return b.decode('latin1') if isinstance(b,bytes) else str(b)
    except: return repr(b)
co=R.get_code(data,index,int(sys.argv[1],16))
names=[nm(x) for x in (co.names or [])]
code=co.code
if isinstance(code,str): code=code.encode('latin1')
print("NAMES:",list(enumerate(names)))
print("len code",len(code))
print("bytes:",list(code))
