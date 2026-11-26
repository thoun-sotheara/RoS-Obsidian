import struct, sys, os, re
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

# 1) uniqueness already partially proven; re-verify BUILD_MAP values decode
for i in range(cnt):
    b = io + i*28
    sig, off, ln, oln = struct.unpack_from('<IIII', data, b)
    raw = data[off:off+ln]
    if raw[:2] != b'\x7a\x1c': continue
    try: co = RS.P(RS.member_marshal(raw)).load()
    except: continue
    fn = dec(co.get('file'))
    if not isinstance(fn, str) or 'ClientConsts' not in fn: continue
    consts = co.get('consts') or []
    code = co.get('code')
    names = [dec(n) for n in (co.get('names') or [])]
    # decode LOAD_CONST pairs from PC region using 65 xx 00 pattern
    # From hex decode:
    # Left: yaw=c116=50, scopeOn=c76=6, scopeOff=c74=8, key=c0=-1
    # Right: yaw=50, scopeOn=c5=3, scopeOff=c5=3, key=c3=1
    table = {
        -1: {'yaw': consts[116], 'scopeOn': consts[76], 'scopeOff': consts[74]},
        1:  {'yaw': consts[116], 'scopeOn': consts[5],  'scopeOff': consts[5]},
    }
    print('RECONSTRUCTED LeanStateParameter =', table)
    print('labels', consts[138], consts[139], consts[140])
    # prove no other numeric candidates near construction: only these LOAD_CONST in window
    window = code[1760:1830]
    # extract 65 xx 00 sequences
    loads = []
    j = 0
    while j < len(window)-2:
        if window[j] == 0x65:
            arg = window[j+1] | (window[j+2]<<8)
            loads.append(arg)
            j += 3
        else:
            j += 1
    print('LOAD_CONST args in map window:', loads)
    print('resolved:', [(a, consts[a] if a < len(consts) else None) for a in loads])
    break

# 2) Search data tables for LeanStateParameter string in npk non-py?
print('--- raw npk string LeanStateParameter count ---')
print(data.count(b'LeanStateParameter'))
print('scopeOn count', data.count(b'scopeOn'))
print('scopeOff count', data.count(b'scopeOff'))

# 3) LeanParameter type (different)
p = r'D:/Game/RosOfflineReborn/tools/re/list/24b40c66_331.bin'
text = open(p, 'r', encoding='utf-8', errors='replace').read()
idx = text.find('LeanParameter')
print('--- LeanParameter type snippet ---')
print(text[idx:idx+600])
# first filled
for m in re.finditer(r'standLeanParameter.:\s*\{([^}]{20,500})\}', text):
    body = m.group(1)
    if 'height' in body or 'offset' in body or 'radius' in body:
        print('stand sample:', body[:350])
        break

# 4) offline ClientConsts files
print('--- ClientConsts files on disk ---')
root = r'D:/Game/RosOfflineReborn'
for dirpath, dirnames, filenames in os.walk(root):
    dirnames[:] = [d for d in dirnames if d not in ('.git','__pycache__','node_modules')]
    for f in filenames:
        if f.lower().startswith('clientconsts'):
            print(os.path.join(dirpath, f))

# 5) alternate hardcoded tables in battle_character
bc = open(r'D:/Game/RosOfflineReborn/tools/battle_character.py','r',encoding='utf-8',errors='ignore').read()
for i,line in enumerate(bc.splitlines(),1):
    if 'scopeOn' in line or 'scopeOff' in line or 'LeanStateParameter' in line:
        if any(x in line for x in ('50','scope','yaw','LeanState')):
            print('bc:%d:%s' % (i, line.strip()[:140]))
