# Recover NeoX's REMAPPED CPython-2.7 opcode map from the decrypted code objects in dump.bin.
# Strategy: structural invariants of real bytecode (no live server, no cipher needed).
#   - Identify co_code among the scrambled PyCodeObject fields: it's the PyString field (not
#     co_filename@+0x0C / co_name@+0x3C) whose LAST byte is near-constant across all functions
#     == RETURN_VALUE (opcode, no argument).
#   - From there, anchor more opcodes by position/frequency.
import struct, mmap, os, bisect
from collections import Counter, defaultdict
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

# enumerate code objects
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
print('code objects:', len(objs))

# For each code object, collect candidate PyString fields (excluding co_filename@0x0C, co_name@0x3C).
# co_code is the one whose last byte is most consistent across objects.
laststats = defaultdict(Counter)   # offset -> Counter(last_byte)
lenstats  = defaultdict(list)
fields_by_off = defaultdict(int)
for obj in objs:
    for off in range(0x08, 0x48, 4):
        if off in (0x0C, 0x3C): continue
        v = u32(obj + off)
        if is_pystr(v):
            b = pystr(v)
            if b is not None and len(b) >= 1:
                laststats[off][b[-1]] += 1
                lenstats[off].append(len(b))
                fields_by_off[off] += 1

print('\n=== PyString fields per offset (candidate co_code / co_lnotab) ===')
for off in sorted(laststats):
    c = laststats[off]; total = sum(c.values()); top, n = c.most_common(1)[0]
    avg = sum(lenstats[off]) / max(1, len(lenstats[off]))
    print('  +0x%02x  count=%-4d  last-byte consistency=%5.1f%% (0x%02x)  avg_len=%.1f'
          % (off, total, 100.0 * n / total, top, avg))

# Pick co_code offset = the PyString field with the highest last-byte consistency & decent length.
best = max(laststats, key=lambda o: (laststats[o].most_common(1)[0][1] / sum(laststats[o].values()),
                                     sum(lenstats[o]) / max(1, len(lenstats[o]))))
RET = laststats[best].most_common(1)[0][0]
print('\n>>> co_code offset = +0x%02x ;  RETURN_VALUE opcode = 0x%02x (%d)' % (best, RET, RET))
print('    (standard CPython 2.7 RETURN_VALUE = 0x53/83 — compare to detect remap)')
