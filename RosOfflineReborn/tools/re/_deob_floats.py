import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_dump_module as R

def deob_float(f):
    if not isinstance(f, float): return f
    b = bytearray(struct.pack('<d', f))
    for k in range(8): b[k]^=(7-k)
    try: return struct.unpack('<d', bytes(b))[0]
    except: return f

def name(b):
    return b.decode('latin1') if isinstance(b, bytes) else str(b)

def find(co, target, path=''):
    res=[]
    here = path + '.' + name(co.name)
    if name(co.name)==target:
        res.append((here, co))
    for c in (co.consts or []):
        if isinstance(c, R.Code):
            res += find(c, target, here)
    return res

data, index = R.load_npk()

def show(sig_s, meths, filt=None):
    sig=int(sig_s,16); root=R.get_code(data,index,sig)
    for meth in meths:
        for pth, co in find(root, meth):
            if filt and filt not in pth: continue
            out=[]
            for c in (co.consts or []):
                if isinstance(c, R.Code): continue
                if isinstance(c, float):
                    out.append('%r->DEOB=%r' % (c, deob_float(c)))
                else:
                    out.append(R.s_disp(c))
            print('%-60s %s' % (pth, out))

print('=== rail.py getShootInterval ===')
show('ac509658', ['getShootInterval'], 'GunRail')
print('=== MechanicalEvaluator Awake / _settingFinish / doSetRail / getScatter / getActScatter / getMaxVRecoil ===')
show('1bfb1a8c', ['Awake','_settingFinish','doSetRail','getScatter','getActScatter','getMaxVRecoil','getHRecoilRange'], 'MechanicalEvaluator')
print('=== DamageCalculater calc_final_damage2 / _calc_block_factor / _calc_critical_factor ===')
show('39be9cc5', ['calc_final_damage2','_calc_block_factor','_calc_critical_factor','calc_block_factor'])
print('=== CameraAffector __init__ ===')
show('1bfb1a8c', ['__init__'], 'CameraAffector')
print('=== Segment __init__ ===')
show('1bfb1a8c', ['__init__'], 'Segment')
