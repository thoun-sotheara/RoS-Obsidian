import sys, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_script_decrypt as RS

NPK = r'D:/Game/RosOfflineReborn/ros/script.npk'

# Float-aware reimplementation of the Py2.7 unmarshaller (fixes 'g','f','I','l').
class PF:
    def __init__(s, b): s.b=b; s.i=0; s.refs=[]
    def i32(s):
        v=struct.unpack_from('<i', s.b, s.i)[0]; s.i+=4; return v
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
            v=struct.unpack_from('<q', s.b, s.i)[0]; s.i+=8; return v
        if c=='l':
            n=s.i32(); val=0; sh=0
            for _ in range(abs(n)):
                d=struct.unpack_from('<H', s.b, s.i)[0]; s.i+=2
                val |= (d<<sh); sh+=15
            return -val if n<0 else val
        if c=='g':
            v=struct.unpack_from('<d', s.b, s.i)[0]; s.i+=8; return v
        if c=='f':
            n=s.b[s.i]; s.i+=1
            raw=s.b[s.i:s.i+n]; s.i+=n
            try: return float(raw.decode('latin1'))
            except: return None
        return None

def dec(x): return x.decode('latin1') if isinstance(x,bytes) else x

def get_module(namesub):
    data=open(NPK,'rb').read()
    cnt=struct.unpack_from('<I',data,4)[0]; io=struct.unpack_from('<I',data,0x14)[0]
    for i in range(cnt):
        b=io+i*28; sig,off,ln,oln=struct.unpack_from('<IIII',data,b)
        raw=data[off:off+ln]
        if raw[:2]!=b'\x7a\x1c': continue
        try: co=PF(RS.member_marshal(raw)).load()
        except Exception: continue
        fn=co.get('file'); fn=fn.decode('latin1','ignore') if isinstance(fn,bytes) else str(fn)
        if namesub in fn: return co
    return None

def find(co, target, res, path=''):
    nm=dec(co.get('name')); here=path+'.'+nm if path else nm
    if nm in target: res.append((here,co))
    for c in co.get('consts',[]):
        if isinstance(c,dict) and 'code' in c: find(c,target,res,here)

def show_func_consts(co):
    consts=co.get('consts',[])
    out=[]
    for idx,c in enumerate(consts):
        if isinstance(c,dict): out.append('  c[%d]=<code %s>'%(idx,dec(c.get('name'))))
        else: out.append('  c[%d]=%r'%(idx,c))
    return '\n'.join(out)

# 1) ClientConsts module-level float values
print('=== ClientConsts VAULT / movement consts ===')
cc=get_module('ClientConsts')
code=cc['code'];  code=code.encode('latin1') if isinstance(code,str) else code
names=[dec(x) for x in cc.get('names',[])]; consts=cc.get('consts',[])
WANT=['VAULT_TEST_HEIGHT','VAULT_TEST_WALL_TEST_LENGTH','VAULT_TEST_PATH_LENGTH',
      'VAULT_HEIGHT_CORRECTION_TIMER','VAULT_END_TIMER','VAULT_DEBUG_DRAW','CLIMB_HEIGHT',
      'MIN_DELTA_MOVE_DIR','MIN_DELTA_YAW','DEFAULT_COLLIDE_RADIUS']
HAVE_ARG=90; ops=[]; i=0; n=len(code)
while i<n:
    op=code[i]; off_=i; i+=1
    if op>=HAVE_ARG:
        arg=code[i]|(code[i+1]<<8); i+=2; ops.append((op,arg))
    else: ops.append((op,None))
for k,(op,arg) in enumerate(ops):
    if op==157 and arg is not None and arg<len(names) and names[arg] in WANT:  # STORE_NAME
        prev=ops[k-1]
        val=None
        if prev[0]==101 and prev[1] is not None and prev[1]<len(consts):  # LOAD_CONST
            val=consts[prev[1]]
        elif prev[0]==153:  # LOAD_NAME (e.g. False)
            val='<name %s>'%(names[prev[1]] if prev[1]<len(names) else '?')
        print('  %-32s = %r' % (names[arg], val))

# 2) Gating-function local consts (SphereCast radii etc.)
print('\n=== PlayerAvatarController gating-function consts ===')
pac=get_module('PlayerAvatarController')
res=[]; find(pac, set(['canStand','canSquat','canCrawl','tryVault']), res)
for name,co in res:
    print('--- %s (varnames=%s) ---' % (name, [dec(v) for v in co.get('varnames',[])]))
    print(show_func_consts(co))
