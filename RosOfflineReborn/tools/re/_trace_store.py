import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_dump_module as R

def nm(b):
    try: return b.decode('latin1') if isinstance(b,bytes) else str(b)
    except: return repr(b)

data,index=R.load_npk()
sig=int('65449d76',16)
co=R.get_code(data,index,sig)
code=co.code
names=[nm(x) for x in (co.names or [])]
consts=list(co.consts or [])
for i,n in enumerate(names):
    if 'CAM_OFFSET' in n or n=='ROBOT_DEFAULT_OFFSET':
        print('NAME[%d] = %s'%(i,n))
print('----- STORE trace -----')
i=0; n=len(code); last_const=None
while i < n:
    op=code[i]; lo=code[i+1] if i+1<n else 0; hi=code[i+2] if i+2<n else 0
    arg=lo|(hi<<8)
    if op==101:
        last_const=arg
    elif op==157:
        nmn = names[arg] if arg<len(names) else '?'
        if 'CAM_OFFSET' in nmn or nmn=='ROBOT_DEFAULT_OFFSET':
            c = consts[last_const] if (last_const is not None and last_const<len(consts)) else None
            print('off=%d STORE name[%d]=%s  <- LOAD_CONST[%s]=%r'%(i,arg,nmn,last_const,c))
    i+=3
