# Minimal NXPK extractor for NetEase NeoX .npk packages.
# Self-contained: stdlib + optional lz4. Auto-detects the index layout, then
# unpacks every entry (zlib / lz4 / raw), writes them out, and reports what
# the files look like. Read-only w.r.t. the original game (never executes it).
import struct, os, sys, zlib

try:
    import lz4.block as lz4block
    HAVE_LZ4 = True
except Exception:
    HAVE_LZ4 = False

NPK = sys.argv[1] if len(sys.argv) > 1 else r'D:\Game\RosOfflineReborn\ros-revival\extracted\app\script.npk'
OUT = sys.argv[2] if len(sys.argv) > 2 else r'D:\Game\RosOfflineReborn\ros-revival\extracted\script_out'

data = open(NPK, 'rb').read()
fsz = len(data)
assert data[:4] == b'NXPK', ('not NXPK: %r' % data[:4])
count = struct.unpack_from('<I', data, 4)[0]
io14 = struct.unpack_from('<I', data, 0x14)[0]
print('file_count=%d  index_off@0x14=0x%x  filesize=0x%x  lz4=%s' % (count, io14, fsz, HAVE_LZ4))

# Entry layout (standard NXPK, 28 bytes):
#   u32 sign, u32 offset, u32 length, u32 orig_len, u32 zcrc, u32 crc, u16 zip_flag, u16 file_flag
ESZ = 28
def index_score(idx_off):
    if idx_off < 0 or idx_off + count * ESZ > fsz:
        return -1
    good = 0
    for i in range(count):
        b = idx_off + i * ESZ
        off, length = struct.unpack_from('<II', data, b + 4)
        if 0x18 <= off <= fsz and length <= fsz and off + length <= fsz:
            good += 1
    return good

# Hypotheses for where the index table starts.
cands = []
for idx_off in {io14, fsz - count * ESZ, fsz - count * ESZ - io14 if (fsz - count*ESZ - io14) > 0 else -1}:
    cands.append((index_score(idx_off), idx_off))
cands.sort(reverse=True)
print('index candidates (score, offset):', [(s, hex(o)) for s, o in cands])
best_score, idx_off = cands[0]
if best_score < count * 0.9:
    print('!! No clean index hypothesis (best %d/%d). Dumping header for inspection.' % (best_score, count))
    print('header bytes:', data[:0x40].hex())
    sys.exit(2)
print('Using index_off=0x%x (%d/%d entries valid)' % (idx_off, best_score, count))

os.makedirs(OUT, exist_ok=True)
zflag_hist = {}
fflag_hist = {}
magic_hist = {}
written = 0
errors = 0
for i in range(count):
    b = idx_off + i * ESZ
    sign, off, length, olen, zcrc, crc, zflag, fflag = struct.unpack_from('<IIIIIIHH', data, b)
    zflag_hist[zflag] = zflag_hist.get(zflag, 0) + 1
    fflag_hist[fflag] = fflag_hist.get(fflag, 0) + 1
    raw = data[off:off + length]
    out = raw
    try:
        if zflag == 1:
            out = zlib.decompress(raw)
        elif zflag == 2:
            out = lz4block.decompress(raw, uncompressed_size=olen) if HAVE_LZ4 else raw
        else:
            # unknown/none: try zlib opportunistically
            if raw[:2] == b'\x78\x9c' or raw[:2] == b'\x78\x01' or raw[:2] == b'\x78\xda':
                try: out = zlib.decompress(raw)
                except Exception: out = raw
    except Exception:
        errors += 1
        out = raw
    magic_hist[out[:4]] = magic_hist.get(out[:4], 0) + 1
    with open(os.path.join(OUT, '%08x_%d.bin' % (sign, i)), 'wb') as f:
        f.write(out)
    written += 1

print('written=%d errors=%d' % (written, errors))
print('zip_flag histogram:', zflag_hist)
print('file_flag histogram (nonzero => encrypted):', {k: v for k, v in fflag_hist.items()})
top_magic = sorted(magic_hist.items(), key=lambda kv: -kv[1])[:8]
print('top output magics:', [(m.hex(), n) for m, n in top_magic])
