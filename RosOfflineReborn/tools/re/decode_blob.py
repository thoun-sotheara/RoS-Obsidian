# Grab the obfuscated constant from Headcode.verifyHotfixCode and try to break its encoding.
import struct, mmap, os, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
data = mmap.mmap(os.open(os.path.join(HERE, 'dump.bin'), os.O_RDONLY), 0, access=mmap.ACCESS_READ)
regs = []
for line in open(os.path.join(HERE, 'dump.idx')):
    b, s, o = (int(x, 16) for x in line.split()); regs.append((b, s, o))
regs.sort(); bases = [b for b, _, _ in regs]
def va2fo(va):
    i = bisect.bisect_right(bases, va) - 1
    if i < 0: return None
    b, s, o = regs[i]; return o + (va - b) if b <= va < b + s else None
_os2 = sorted(regs, key=lambda r: r[2]); _ok = [r[2] for r in _os2]
def fo2va(fo):
    i = bisect.bisect_right(_ok, fo) - 1
    if i < 0: return None
    b, s, o = _os2[i]; return b + (fo - o) if o <= fo < o + s else None
def u32(va):
    fo = va2fo(va); return struct.unpack('<I', data[fo:fo + 4])[0] if fo is not None else None

i = data.find(b'zxp+3uexi')
va = fo2va(i)
n = u32(va - 0xC)               # ob_size of the PyStringObject (chars at va)
blob = bytes(data[va2fo(va):va2fo(va) + n])
print('blob length =', n)
print('blob head   =', blob[:100])
print('blob tail   =', blob[-60:])

KW = (b'def ', b'import', b'http', b'md5', b'self', b'class', b'return', b'hotfix',
      b'version', b'verify', b'lambda', b'exec', b'__', b'urllib', b'netease')
def score(b):
    return sum(b.count(k) for k in KW) + (sum(32 <= c < 127 for c in b) / max(1, len(b)))

results = []
# single-byte XOR
for k in range(256):
    t = bytes(c ^ k for c in blob)
    results.append(('xor %02x' % k, score(t), t))
# caesar add/sub
for sh in range(1, 95):
    results.append(('sub %d' % sh, score(bytes((c - sh) % 256 for c in blob)), bytes((c - sh) % 256 for c in blob)))
    results.append(('add %d' % sh, score(bytes((c + sh) % 256 for c in blob)), bytes((c + sh) % 256 for c in blob)))
# reverse + xor
rev = blob[::-1]
for k in range(256):
    t = bytes(c ^ k for c in rev)
    results.append(('rev^xor %02x' % k, score(t), t))
results.sort(key=lambda r: -r[1])
print('\n=== top decode candidates ===')
for name, sc, t in results[:8]:
    print('  %-12s score=%.1f : %r' % (name, sc, t[:90]))
