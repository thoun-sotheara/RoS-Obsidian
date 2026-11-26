# scan_npk.py -- find .py members inside ANY NeoX .npk by filename substring,
# reusing the recovered rotor key. Encrypted py members start with 0x7a1c BEFORE
# decryption, so we cheaply detect them and only rotor-decrypt those.
#   usage: python scan_npk.py <pack.npk> <substr> [substr...]        (list matches)
#          python scan_npk.py <pack.npk> --list                      (list ALL py paths)
import struct, zlib, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_script_decrypt as RS

NPK = sys.argv[1]
args = sys.argv[2:]
list_all = ('--list' in args)
subs = [s.lower() for s in args if s != '--list']

data = open(NPK, 'rb').read()
assert data[:4] == b'NXPK', 'not NXPK: %r' % data[:4]
cnt = struct.unpack_from('<I', data, 4)[0]
io = struct.unpack_from('<I', data, 0x14)[0]

try:
    import lz4.block as lz4block
    HAVE_LZ4 = True
except Exception:
    HAVE_LZ4 = False

def decompress_entry(raw, zflag, olen):
    # return the pack-layer-decompressed bytes (by magic, not just zflag)
    if raw[:2] in (b'\x78\x9c', b'\x78\x01', b'\x78\xda'):
        try: return zlib.decompress(raw)
        except Exception: pass
    if zflag == 2 and HAVE_LZ4:
        try: return lz4block.decompress(raw, uncompressed_size=olen)
        except Exception: pass
    if zflag == 1:
        try: return zlib.decompress(raw)
        except Exception: pass
    return raw

def marshal_bytes(dec):
    return dec if dec[:2] == b'\x7a\x1c' else None

total = cnt
py = 0
errs = 0
matches = []          # py members matched by filename
content_hits = []     # any decompressed entry whose bytes contain a query substr
ext_hist = {}
subs_b = [s.encode('utf-8') for s in subs]
for i in range(cnt):
    b = io + i * 28
    sig, off, ln, oln, zcrc, crc, zflag, fflag = struct.unpack_from('<IIIIIIHH', data, b)
    raw = data[off:off + ln]
    dec = decompress_entry(raw, zflag, oln)
    mb = marshal_bytes(dec)
    if mb is not None:
        try:
            co = RS.P(RS.member_marshal(mb)).load()
            py += 1
            fn = co.get('file')
            fn = fn.decode('latin1', 'ignore') if isinstance(fn, bytes) else str(fn)
            low = fn.lower().replace('\\', '/')
            if list_all or any(s in low for s in subs):
                matches.append((sig, fn))
            continue
        except Exception:
            errs += 1
    else:
        ext_hist[dec[:4].hex()] = ext_hist.get(dec[:4].hex(), 0) + 1
    # content-grep fallback (for unencrypted xml/plist/py-source/pyc)
    dlow = dec.lower()
    for s in subs_b:
        if s in dlow:
            j = dlow.find(s)
            snip = dec[max(0, j - 12): j + 40]
            content_hits.append((sig, dec[:4].hex(), repr(snip)))
            break

print('pack=%s  entries=%d  py_members=%d  decrypt_errs=%d' % (os.path.basename(NPK), total, py, errs))
if not py:
    print('no encrypted-py members; top decompressed magics:', sorted(ext_hist.items(), key=lambda kv: -kv[1])[:8])
print('--- filename matches (%d) ---' % len(matches))
for sig, fn in sorted(matches, key=lambda x: x[1].lower()):
    print('  %08x  %s' % (sig, fn))
print('--- content hits (%d) ---' % len(content_hits))
for sig, mg, snip in content_hits[:40]:
    print('  %08x [%s]  %s' % (sig, mg, snip))
