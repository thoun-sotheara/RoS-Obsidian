import struct, sys
sys.path.insert(0,'.'); sys.path.insert(0,'..')
import ros_script_decrypt as RS
NPK = r'D:/Game/RosOfflineReborn/ros/script.npk'
data = open(NPK,'rb').read()
cnt = struct.unpack_from('<I', data, 4)[0]
io = struct.unpack_from('<I', data, 0x14)[0]

def dec(x):
    if isinstance(x, bytes):
        try: return x.decode('latin1')
        except: return repr(x)
    return x

# Consumer co_consts for updateLocalLeanOffsetTargetByLeanState and playLeanStateModelAppearance
targets = (
    'updateLocalLeanOffsetTargetByLeanState',
    'playLeanStateModelAppearance',
)
for i in range(cnt):
    b=io+i*28
    sig,off,ln,oln=struct.unpack_from('<IIII',data,b)
    raw=data[off:off+ln]
    if raw[:2]!=b'\x7a\x1c': continue
    try: co=RS.P(RS.member_marshal(raw)).load()
    except: continue
    fn=dec(co.get('file'))
    if not isinstance(fn,str): continue
    if 'PlayerFPAppear' not in fn and 'PlayerCommonAppear' not in fn: continue
    stack=[(co,'')]
    while stack:
        c,path=stack.pop()
        nm=dec(c.get('name') or '')
        here=path+'.'+nm if path else nm
        if any(t in here for t in targets) or nm in targets:
            names=[dec(n) for n in (c.get('names') or [])]
            consts=[]
            for k in (c.get('consts') or []):
                if isinstance(k,dict) and 'code' in k: continue
                consts.append(dec(k) if isinstance(k,(bytes,str)) else k)
            print('====', fn, here, 'sig', '%08x'%sig)
            print(' names', names)
            print(' consts', consts)
        for k in (c.get('consts') or []):
            if isinstance(k,dict) and 'code' in k:
                stack.append((k, here))
