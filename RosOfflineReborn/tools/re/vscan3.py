import ros_dump_module as R, struct
data,index=R.load_npk()
co=R.get_code(data,index,0xa447c736)
def nm(b): return b.decode('latin1') if isinstance(b,bytes) else str(b)
def deob(v):
    b=bytearray(struct.pack('<d',v))
    for k in range(8): b[k]^=((7-k)&0xff)
    return struct.unpack('<d',bytes(b))[0]
def cv(c):
    if isinstance(c,R.Code): return '<%s>'%nm(c.name)
    if isinstance(c,float): return '%g(=%g)'%(c,deob(c))
    if isinstance(c,bytes):
        try:return repr(c.decode('utf-8'))
        except:return repr(c)
    return repr(c)
ARGOPS=set(range(90,256))
def scan(co,label):
    names=[nm(x) for x in (co.names or [])]
    consts=list(co.consts or [])
    code=bytes(co.code); i=0;n=len(code);lc=None;out=[]
    while i<n:
        op=code[i]
        if op>=90: arg=code[i+1]|(code[i+2]<<8);i+=3
        else: arg=None;i+=1
        if op==101: lc=arg
        if op==157:
            val=cv(consts[lc]) if lc is not None and lc<len(consts) else '?'
            tgt=names[arg] if arg<len(names) else '?'
            out.append((tgt,val)); lc=None
    return out
FILT=['FACTOR','JUMP_HEIGHT','_SPEED','gravity','radius','height','stepHeight','maxFall','parachuteFall','maxJump','jumpSpeed','FALLTHRESHOLD','TOP_SPEED','NORMAL_JUMP','ZOMBIE_JUMP','CLIMB']
def rec(co,lab):
    for t,v in scan(co,lab):
        if any(k in t for k in FILT):
            print('%-28s %-26s = %s'%(lab,t,v))
    for c in (co.consts or []):
        if isinstance(c,R.Code): rec(c,nm(c.name))
rec(co,'<mod>')
