# Extract ALL constants from redirect.py (NeoX's script-DECRYPTION routine) in the heap
# snapshot. Constants read fine despite the obfuscated bytecode -> recover the cipher key/params.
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
    if n is None or not (0 <= n < 200000): return None
    fo = va2fo(va + 0x14); return data[fo:fo + n] if fo is not None else None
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
PyString_Type = cand.most_common(1)[0][0]; PyType_Type = u32(PyString_Type + 4)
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
PyCode_Type = find_type(b'code'); PyTuple_Type = find_type(b'tuple')
def is_pystr(va): return bool(va) and u32(va + 4) == PyString_Type
def is_tuple(va): return bool(va) and u32(va + 4) == PyTuple_Type
def tuple_items(va, depth=0):
    out = []
    if depth > 3 or not is_tuple(va): return out
    n = u32(va + 8)
    if n is None or n > 5000: return out
    for k in range(n):
        it = u32(va + 0xC + 4 * k)
        if is_pystr(it):
            out.append(pystr(it))
        elif is_tuple(it):
            out += tuple_items(it, depth + 1)
    return out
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
print('scanning %d code objects for redirect.py ...' % len(objs))
allstr = []
for obj in objs:
    fl = pystr(u32(obj + 0x0C)) or b''
    if b'redirect' not in fl.lower(): continue
    nm = pystr(u32(obj + 0x3C)) or b''
    cs = []
    for off in range(8, 0x48, 4):
        v = u32(obj + off)
        if is_tuple(v): cs += tuple_items(v)
        elif is_pystr(v): cs.append(pystr(v))
    cs = [c for c in cs if c is not None]
    allstr += cs
    print('\n=== redirect.py :: co_name=%r ===' % nm)
    for c in cs:
        if c is None or c.startswith(b'D:/'): continue
        printable = sum(32 <= x < 127 for x in c) >= 0.85 * max(1, len(c))
        if printable and len(c) < 300:
            print('   const: %r' % c)
        elif len(c) <= 64:
            print('   BINARY const len=%d hex=%s' % (len(c), c.hex()))
print('\n############ key-length constants across redirect.py ############')
for c in sorted(set(allstr), key=lambda x: (len(x), x)):
    if c and len(c) in (8, 16, 24, 32) :
        print('   len=%d  %r  hex=%s' % (len(c), c, c.hex()))
