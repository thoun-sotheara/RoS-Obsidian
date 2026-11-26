import sys, ros_dump_module as R
data,index=R.load_npk()
def nm(b):
    try: return b.decode('latin1') if isinstance(b,bytes) else str(b)
    except: return repr(b)
co=R.get_code(data,index,int(sys.argv[1],16))
names=[nm(x) for x in (co.names or [])]
consts=list(co.consts or [])
code=co.code
if isinstance(code,str): code=code.encode('latin1')
want=set(sys.argv[2:])
i=0; n=len(code); lastload=None
while i+2 < n or i < n:
    if i+2>=n: break
    op=code[i]; arg=code[i+1]|(code[i+2]<<8); i+=3
    if op==153: # LOAD_NAME
        lastload=('NAME',names[arg] if arg<len(names) else '?%d'%arg)
    elif op==94: # LOAD_CONST (guess)
        c=consts[arg] if arg<len(consts) else '?'
        lastload=('CONST', nm(c) if isinstance(c,(bytes,)) else c)
    elif op==157: # STORE_NAME
        tgt=names[arg] if arg<len(names) else '?%d'%arg
        if (not want) or tgt in want:
            print("%s = %s"%(tgt, lastload))
