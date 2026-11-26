import sys, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_script_decrypt as RS

NPK = r'D:/Game/RosOfflineReborn/ros/script.npk'

class PF:
    def __init__(s,b): s.b=b; s.i=0; s.refs=[]
    def i32(s):
        v=struct.unpack_from('<i',s.b,s.i)[0]; s.i+=4; return v
    def load(s):
        t=s.b[s.i]&0x7f; s.i+=1; c=chr(t)
        if c=='c':
            for _ in range(4): s.i32()
            code=s.load(); consts=s.load(); names=s.load(); varnames=s.load()
            free=s.load(); cell=s.load(); fn=s.load(); nm=s.load(); s.i32(); ln=s.load()
            return {'code':code,'consts':consts,'names':names,'varnames':varnames,'file':fn,'name':nm}
        if c in ('s','t','u'):
            n=s.i32(); v=RS.deob(s.b[s.i:s.i+n]); s.i+=n
            if c=='t': s.refs.append(v)
            return v
        if c=='R':
            idx=s.i32(); return s.refs[idx] if 0<=idx<len(s.refs) else b''
        if c in('(','[','<','>'):
            n=s.i32(); return [s.load() for _ in range(n)]
        if c=='N': return None
        if c in('T','F','.'): return c
        if c=='i': return s.i32()
        if c=='I':
            v=struct.unpack_from('<q',s.b,s.i)[0]; s.i+=8; return v
        if c=='l':
            n=s.i32(); val=0; sh=0
            for _ in range(abs(n)):
                d=struct.unpack_from('<H',s.b,s.i)[0]; s.i+=2; val|=(d<<sh); sh+=15
            return -val if n<0 else val
        if c=='g':
            v=struct.unpack_from('<d',s.b,s.i)[0]; s.i+=8; return v
        if c=='f':
            n=s.b[s.i]; s.i+=1; raw=s.b[s.i:s.i+n]; s.i+=n
            try: return float(raw.decode('latin1'))
            except: return None
        return None

def dec(x): return x.decode('latin1') if isinstance(x,bytes) else x

def get_module(pathsub):
    data=open(NPK,'rb').read()
    cnt=struct.unpack_from('<I',data,4)[0]; io=struct.unpack_from('<I',data,0x14)[0]
    for i in range(cnt):
        b=io+i*28; sig,off,ln,oln=struct.unpack_from('<IIII',data,b)
        raw=data[off:off+ln]
        if raw[:2]!=b'\x7a\x1c': continue
        try: co=PF(RS.member_marshal(raw)).load()
        except Exception: continue
        fn=co.get('file'); fn=fn.decode('latin1','ignore') if isinstance(fn,bytes) else str(fn)
        if pathsub in fn.replace('\\','/'): return co
    return None

co = get_module('/common/const.py')
code=co['code']; code=code.encode('latin1') if isinstance(code,str) else code
names=[dec(x) for x in co.get('names',[])]; consts=co.get('consts',[])
WANT=set(['NORMAL_JUMP_HEIGHT','ZOMBIE_JUMP_HEIGHT','DEFAULT_PLAYER_SPEED','RUN_FACTOR','WALK_FACTOR',
    'SQUAT_RUN_FACTOR','SQUAT_WALK_FACTOR','CRAWL_MOVE_FACTOR','SWIM_MOVE_FACTOR','DYING_MOVE_FACTOR',
    'FALL_FACTOR','PARACHUTE_FACTOR'])
HAVE_ARG=90; ops=[]; i=0; n=len(code)
while i<n:
    op=code[i]; i+=1
    if op>=HAVE_ARG:
        arg=code[i]|(code[i+1]<<8); i+=2; ops.append((op,arg))
    else: ops.append((op,None))
print('=== const.py movement scalars ===')
for k,(op,arg) in enumerate(ops):
    if op==157 and arg is not None and arg<len(names) and names[arg] in WANT:
        prev=ops[k-1]; val='?'
        if prev[0]==101 and prev[1] is not None and prev[1]<len(consts):
            v=consts[prev[1]]
            if not isinstance(v,dict): val=v
        print('  %-22s = %r'%(names[arg],val))

def walk(c):
    nm=dec(c.get('name'))
    if nm in ('AvatarCharacterParams','ZombieCharacterParams','getPoseMaxSpeed'):
        print('\n=== class %s const pool ==='%nm)
        for idx,x in enumerate(c.get('consts',[])):
            if isinstance(x,dict): print('  c[%d]=<code %s>'%(idx,dec(x.get('name'))))
            else: print('  c[%d]=%r'%(idx,x))
    for x in c.get('consts',[]):
        if isinstance(x,dict) and 'code' in x: walk(x)
walk(co)
