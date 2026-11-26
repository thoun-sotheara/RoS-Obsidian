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
# empirically: 153=LOAD_NAME,157=STORE_NAME,94=LOAD_CONST. find import ops by scanning.
# print any 3-byte instr whose name arg == a switches_* module, plus opcode
i=0; n=len(code)
seq=[]
while i+2 < n:
    op=code[i]; arg=code[i+1]|(code[i+2]<<8); i+=3
    seq.append((i-3,op,arg))
# Build reverse: show ops referencing switches_publish/switches_pc/switches_beta/switches_trunk
targ={}
for idx,nmn in enumerate(names):
    if nmn.startswith('switches_'): targ[idx]=nmn
for off,op,arg in seq:
    label=''
    if op in (153,157,106,108,109) and arg in targ:  # name-ish ops
        label=targ[arg]
        print("off%4d op=%d arg=%d %s"%(off,op,arg,label))
