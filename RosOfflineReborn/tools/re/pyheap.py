# Walk the CPython 2.7 heap in a full memory snapshot (dump.bin/dump.idx) to find the
# version-check code object. Auto-discovers PyString_Type/PyCode_Type/PyTuple_Type,
# validates real code objects, then flags ones whose name/file/consts touch the check.
import struct, mmap, os, bisect, re
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
data = mmap.mmap(os.open(os.path.join(HERE, 'dump.bin'), os.O_RDONLY), 0, access=mmap.ACCESS_READ)
regs = []
for line in open(os.path.join(HERE, 'dump.idx')):
    b, s, o = (int(x, 16) for x in line.split()); regs.append((b, s, o))
regs.sort()
bases = [b for b, _, _ in regs]
_off_sorted = sorted(regs, key=lambda r: r[2]); _off_keys = [r[2] for r in _off_sorted]
def va2fo(va):
    i = bisect.bisect_right(bases, va) - 1
    if i < 0: return None
    b, s, o = regs[i]; return o + (va - b) if b <= va < b + s else None
def fo2va(fo):
    i = bisect.bisect_right(_off_keys, fo) - 1
    if i < 0: return None
    b, s, o = _off_sorted[i]; return b + (fo - o) if o <= fo < o + s else None
def read(va, n):
    fo = va2fo(va); return data[fo:fo + n] if fo is not None else b''
def u32(va):
    d = read(va, 4); return struct.unpack('<I', d)[0] if len(d) == 4 else None
def pystr(va):
    if not va: return None
    n = u32(va + 8)
    if n is None or not (0 <= n < 8192): return None
    return read(va + 0x14, n)

# 1) PyString_Type via interned identifiers
cand = Counter()
for ident in (b'append', b'join', b'read', b'write', b'split', b'format', b'update', b'keys', b'items', b'encode'):
    needle = b'\x00' + ident + b'\x00'; start = 0
    while True:
        i = data.find(needle, start)
        if i < 0: break
        start = i + 1; va = fo2va(i + 1)
        if va and u32(va - 0xC) == len(ident):
            t = u32(va - 0x10)
            if t: cand[t] += 1
PyString_Type = cand.most_common(1)[0][0]
PyType_Type = u32(PyString_Type + 4)
print('PyString_Type=0x%x  PyType_Type=0x%x' % (PyString_Type, PyType_Type))
def is_pystr(va): return bool(va) and u32(va + 4) == PyString_Type

# 2) PyCode_Type via a type whose tp_name == "code"
PyCode_Type = None; s = 0
while True:
    i = data.find(b'code\x00', s)
    if i < 0: break
    s = i + 1; ca = fo2va(i)
    if not ca: continue
    p = struct.pack('<I', ca); h = data.find(p)
    while h >= 0:
        tva = fo2va(h - 0xC)
        if tva and u32(tva + 4) == PyType_Type:
            PyCode_Type = tva; break
        h = data.find(p, h + 1)
    if PyCode_Type: break
print('PyCode_Type=0x%x' % PyCode_Type if PyCode_Type else 'PyCode_Type NOT FOUND')

# 3) enumerate & VALIDATE real code objects
found = []; tp = struct.pack('<I', PyCode_Type); s = 0
while True:
    i = data.find(tp, s)
    if i < 0: break
    s = i + 1; obj = fo2va(i - 4)
    if obj is None: continue
    if 0x400000 <= obj < 0x2e71000: continue          # skip image region (push immediates)
    rc = u32(obj)
    if rc is None or not (1 <= rc <= 0x1000000): continue   # sane refcount
    ac = u32(obj + 8)
    if ac is None or ac > 255: continue
    if is_pystr(u32(obj + 0x18)) and is_pystr(u32(obj + 0x34)):   # co_code + co_name are strings
        found.append(obj)
print('VALID code objects:', len(found))

tc = Counter()
for obj in found:
    cva = u32(obj + 0x1C)
    if cva:
        t = u32(cva + 4)
        if t: tc[t] += 1
PyTuple_Type = tc.most_common(1)[0][0]
print('PyTuple_Type=0x%x' % PyTuple_Type)
def consts_strings(obj):
    cva = u32(obj + 0x1C)
    if not cva or u32(cva + 4) != PyTuple_Type: return []
    n = u32(cva + 8); out = []
    if n and 0 < n < 5000:
        for k in range(n):
            it = u32(cva + 0xC + 4 * k)
            if is_pystr(it):
                ss = pystr(it)
                if ss: out.append(ss)
    return out

with open(os.path.join(HERE, 'pyheap_codeobjs.txt'), 'w', encoding='latin1') as f:
    for obj in found:
        nm = (pystr(u32(obj + 0x34)) or b'').decode('latin1')
        fl = (pystr(u32(obj + 0x30)) or b'').decode('latin1')
        f.write('0x%x  %-28s %s\n' % (obj, nm, fl))

KW = re.compile(rb'npk_version|h45na|/pl/|41006|update\.netease|retriev|min_client_version|getServerVersion|check.?ver', re.I)
print('=== code objects touching the version check ===')
for obj in found:
    nm = pystr(u32(obj + 0x34)) or b''; fl = pystr(u32(obj + 0x30)) or b''
    cs = consts_strings(obj)
    if KW.search(nm) or KW.search(fl) or any(KW.search(c) for c in cs):
        print('\n  >>> 0x%x  name=%s  file=%s' % (obj, nm.decode('latin1'), fl.decode('latin1')[:70]))
        for c in cs:
            if 1 < len(c) < 100: print('       const: %r' % c)
