import ros_dump_module as R, struct, sys
data,index=R.load_npk()
co=R.get_code(data,index,0xa447c736)
def nm(b): return b.decode('latin1') if isinstance(b,bytes) else str(b)
def deob(v):
    b=bytearray(struct.pack('<d',v))
    for k in range(8): b[k]^=((7-k)&0xff)
    return struct.unpack('<d',bytes(b))[0]
def cv(c):
    if isinstance(c,R.Code): return '<%s>'%nm(c.name)
    if isinstance(c,float): return '%g'%deob(c)
    if isinstance(c,bytes):
        try:return repr(c.decode('utf-8'))
        except:return repr(c)
    return repr(c)
names=[nm(x) for x in (co.names or [])]
consts=list(co.consts or [])
OPN={101:'CONST',157:'STORE',153:'NAME',147:'BUILDMAP',104:'BUILDLIST',100:'?100'}
code=bytes(co.code);i=0;n=len(code);trace=[]
while i<n:
    op=code[i]
    if op>=90: arg=code[i+1]|(code[i+2]<<8);i+=3
    else: arg=None;i+=1
    if op==101: trace.append(('C',cv(consts[arg]) if arg<len(consts) else '?'))
    elif op==153: trace.append(('N',names[arg] if arg<len(names) else '?'))
    elif op==157: trace.append(('S',names[arg] if arg<len(names) else '?'))
    else: trace.append((op,arg))
# print window around a STORE target
tgt=sys.argv[1]
idxs=[j for j,t in enumerate(trace) if t[0]=='S' and t[1]==tgt]
for ix in idxs:
    print('=== store %s at %d ==='%(tgt,ix))
    for t in trace[max(0,ix-60):ix+1]:
        print('  ',t)
