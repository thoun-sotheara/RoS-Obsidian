# Extract Python string constants from the decrypted patch code objects in the heap
# snapshot, to recover the DES key and the version-check format (no decompilation needed).
import struct, mmap, os, bisect
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
data = mmap.mmap(os.open(os.path.join(HERE, 'dump.bin'), os.O_RDONLY), 0, access=mmap.ACCESS_READ)
regs = []
for line in open(os.path.join(HERE, 'dump.idx')):
    b, s, o = (int(x, 16) for x in line.split()); regs.append((b, s, o))
regs.sort(); bases = [b for b, _, _ in regs]
_os2 = sorted(regs, key=lambda r: r[2]); _ok = [r[2] for r in _os2]
def va2fo(va):
    i = bisect.bisect_right(bases, va) - 1
    if i < 0: return None
    b, s, o = regs[i]; return o + (va - b) if b <= va < b + s else None
def fo2va(fo):
    i = bisect.bisect_right(_ok, fo) - 1
    if i < 0: return None
    b, s, o = _os2[i]; return b + (fo - o) if o <= fo < o + s else None
def u32(va):
    fo = va2fo(va); return struct.unpack('<I', data[fo:fo + 4])[0] if fo is not None else None
def pystr(va):
    if not va: return None
    n = u32(va + 8)
    if n is None or not (0 <= n < 65536): return None
    fo = va2fo(va + 0x14); return data[fo:fo + n] if fo is not None else None

# bootstrap types
cand = Counter()
for ident in (b'append', b'join', b'read', b'split', b'format', b'update', b'keys', b'encode'):
    needle = b'\x00' + ident + b'\x00'; st = 0
    while True:
        i = data.find(needle, st)
        if i < 0: break
        st = i + 1; va = fo2va(i + 1)
        if va and u32(va - 0xC) == len(ident):
            t = u32(va - 0x10)
            if t: cand[t] += 1
PyString_Type = cand.most_common(1)[0][0]
PyType_Type = u32(PyString_Type + 4)
def find_type(name):
    s = 0
    while True:
        i = data.find(name + b'\x00', s)
        if i < 0: return None
        s = i + 1; ca = fo2va(i)
        if not ca: continue
        p = struct.pack('<I', ca); h = data.find(p)
        while h >= 0:
            tva = fo2va(h - 0xC)
            if tva and u32(tva + 4) == PyType_Type: return tva
            h = data.find(p, h + 1)
PyCode_Type = find_type(b'code')
PyTuple_Type = find_type(b'tuple')
print('PyString=0x%x PyCode=0x%x PyTuple=0x%x' % (PyString_Type, PyCode_Type, PyTuple_Type))
def is_pystr(va): return bool(va) and u32(va + 4) == PyString_Type

def tuple_strs(va, depth=0):
    out = []
    if not va or u32(va + 4) != PyTuple_Type or depth > 3: return out
    n = u32(va + 8)
    if n is None or n > 4000: return out
    for k in range(n):
        it = u32(va + 0xC + 4 * k)
        if is_pystr(it):
            ss = pystr(it)
            if ss is not None: out.append(ss)
        elif it and u32(it + 4) == PyTuple_Type:
            out += tuple_strs(it, depth + 1)
    return out

# enumerate heap code objects
tp = struct.pack('<I', PyCode_Type); s = 0; objs = []
while True:
    i = data.find(tp, s)
    if i < 0: break
    s = i + 1; obj = fo2va(i - 4)
    if obj is None or obj < 0x2e71000: continue
    rc = u32(obj)
    if not rc or rc > 0x1000000: continue
    if is_pystr(u32(obj + 0x0C)) and is_pystr(u32(obj + 0x3C)):
        objs.append(obj)

TARGET = (b'Headcode', b'\\utils', b'tags', b'antihijack', b'pyDes', b'redirect.py')
keylen = {8, 16, 24}; keycands = set()
for obj in objs:
    fl = pystr(u32(obj + 0x0C)) or b''; nm = pystr(u32(obj + 0x3C)) or b''
    if not any(t in fl for t in TARGET): continue
    strs = []
    for off in range(8, 0x48, 4):
        v = u32(obj + off)
        if v and u32(v + 4) == PyTuple_Type:
            strs += tuple_strs(v)
    interesting = [c for c in strs if c and 1 <= len(c) <= 200 and not c.startswith(b'D:/')]
    for c in strs:
        if len(c) in keylen: keycands.add(c)
    if interesting:
        short = fl.split(b'\\')[-1] if b'\\' in fl else fl
        print('\n=== %s :: %s ===' % (short.decode('latin1'), nm.decode('latin1')))
        for c in interesting[:60]:
            print('   %r' % c)
print('\n\n############ candidate DES keys (8/16/24-byte constants in patch) ############')
for c in sorted(keycands):
    print('   len=%d  %r  hex=%s' % (len(c), c, c.hex()))
