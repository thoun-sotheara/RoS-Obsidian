import sys, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_script_decrypt as RS
NPK = r'D:/Game/RosOfflineReborn/ros/script.npk'

WANT = ['VAULT_TEST_HEIGHT','VAULT_TEST_WALL_TEST_LENGTH','VAULT_TEST_PATH_LENGTH',
        'VAULT_HEIGHT_CORRECTION_TIMER','VAULT_END_TIMER','VAULT_DEBUG_DRAW',
        'CLIMB_HEIGHT','MIN_DELTA_MOVE_DIR','MIN_DELTA_YAW','DEFAULT_COLLIDE_RADIUS',
        'AVATAR_TOP_SPEED','MOVE_RUN','MOVE_WALK','MOVE_STILL']

def dec(x):
    return x.decode('latin1') if isinstance(x,bytes) else x

def scan(co, modname):
    code = co['code']
    if isinstance(code,str): code=code.encode('latin1')
    names=[dec(n) for n in co.get('names',[])]
    consts=co.get('consts',[])
    # walk ops; track last LOAD_CONST value; on STORE_NAME target in WANT print
    i=0; n=len(code); last=None
    HAVE_ARG=90
    while i<n:
        op=code[i] if isinstance(code[i],int) else ord(code[i]); i+=1
        if op>=HAVE_ARG:
            b0=code[i] if isinstance(code[i],int) else ord(code[i])
            b1=code[i+1] if isinstance(code[i+1],int) else ord(code[i+1])
            arg=b0|(b1<<8); i+=2
            # heuristic: opcode that indexes consts (LOAD_CONST) vs names (STORE_NAME)
            # We don't know neox mapping precisely; print any STORE where name in WANT
            if arg < len(names) and names[arg] in WANT:
                print('%-32s <- prevConstIdxGuess' % names[arg])
        # no reliable op decode; fallback below

# simpler: just dump consts pool and names pool of the module, plus a raw pairing pass
def main():
    data=open(NPK,'rb').read()
    cnt=struct.unpack_from('<I',data,4)[0]; io=struct.unpack_from('<I',data,0x14)[0]
    for i in range(cnt):
        b=io+i*28; sig,off,ln,oln=struct.unpack_from('<IIII',data,b)
        raw=data[off:off+ln]
        if raw[:2]!=b'\x7a\x1c': continue
        try: co=RS.P(RS.member_marshal(raw)).load()
        except: continue
        fn=co.get('file'); fn=fn.decode('latin1','ignore') if isinstance(fn,bytes) else str(fn)
        if 'ClientConsts' not in fn: continue
        code=co['code']
        if isinstance(code,str): code=code.encode('latin1')
        names=[dec(x) for x in co.get('names',[])]
        consts=co.get('consts',[])
        # Print raw stream around each WANT name store, showing preceding 2-byte-arg op's const
        HAVE_ARG=90
        ops=[]
        i=0; n=len(code)
        while i<n:
            op=code[i] if isinstance(code[i],int) else ord(code[i]); off_=i; i+=1
            if op>=HAVE_ARG:
                b0=code[i] if isinstance(code[i],int) else ord(code[i])
                b1=code[i+1] if isinstance(code[i+1],int) else ord(code[i+1])
                arg=b0|(b1<<8); i+=2
                ops.append((off_,op,arg))
            else:
                ops.append((off_,op,None))
        # find STORE ops for WANT: a STORE_NAME uses names[arg]; the value pushed is prev op if LOAD_CONST (consts[arg])
        for k,(off_,op,arg) in enumerate(ops):
            if arg is not None and arg < len(names) and names[arg] in WANT:
                # look back for the op that produced the value
                prev = ops[k-1] if k>0 else None
                pc = None
                if prev and prev[2] is not None and prev[2] < len(consts):
                    pv = consts[prev[2]]
                    if not isinstance(pv, dict):
                        pc = pv
                print('name=%-30s storeOp=%d arg=%d | prevOp=%s prevArg=%s prevConst=%r' % (
                    names[arg], op, arg, prev[1] if prev else None, prev[2] if prev else None, pc))
        # also dump the full consts pool with indices for manual mapping
        print('--- consts pool (non-code) ---')
        for idx,c in enumerate(consts):
            if not isinstance(c, dict):
                print('  c[%d] = %r' % (idx, c))
        return
main()
