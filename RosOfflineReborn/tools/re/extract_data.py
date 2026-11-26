# extract_data.py -- pull the (zlib, unencrypted) data-table entries out of a NeoX
# .npk by content substring, writing each decompressed entry to a readable file.
import struct, zlib, sys, os

NPK = sys.argv[1] if len(sys.argv) > 1 else r'D:\Game\RosOfflineReborn\ros\assets.npk'
OUT = sys.argv[2] if len(sys.argv) > 2 else r'C:\Users\User\AppData\Local\Temp\claude\C--Users-User-Desktop-RulesOfSurvivalOld\6e587f60-792d-4f69-9971-65cd13822943\scratchpad\assets_data'
if len(sys.argv) > 3:
    TARGETS = [s.encode('utf-8') for s in sys.argv[3:]]
else:
    TARGETS = [b'TAB_INDEX', b'data_mall', b'MallGeneralSupplement', b'MallDiscount', b'MallAdvanced',
               b'MallSupplementWeapon', b'PAY_GOOD', b'data_pay_goods', b'SupplementItem',
               b'types_supplement', b'data_supplement', b'data_dts_gift_package']

os.makedirs(OUT, exist_ok=True)
data = open(NPK, 'rb').read()
cnt = struct.unpack_from('<I', data, 4)[0]
io = struct.unpack_from('<I', data, 0x14)[0]
written = []
for i in range(cnt):
    b = io + i * 28
    sig, off, ln, oln, zcrc, crc, zflag, fflag = struct.unpack_from('<IIIIIIHH', data, b)
    raw = data[off:off + ln]
    dec = raw
    if raw[:2] in (b'\x78\x9c', b'\x78\x01', b'\x78\xda'):
        try: dec = zlib.decompress(raw)
        except Exception: pass
    if not any(t in dec for t in TARGETS):
        continue
    magic = dec[:4]
    if magic[:1] == b'#':      ext = 'py'
    elif magic == b'\x03\xf3\x0d\x0a': ext = 'pyc'
    elif magic[:1] == b'<':    ext = 'xml'
    else:                      ext = 'dat'
    p = os.path.join(OUT, '%08x.%s' % (sig, ext))
    open(p, 'wb').write(dec)
    written.append((os.path.basename(p), len(dec), magic.hex()))

for name, n, m in sorted(written):
    print('%-16s %9d bytes  magic=%s' % (name, n, m))
print('total %d files -> %s' % (len(written), OUT))
