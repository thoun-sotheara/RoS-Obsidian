import sys, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_script_decrypt as RS
NPK = r'D:/Game/RosOfflineReborn/ros/script.npk'
data = open(NPK, 'rb').read()
cnt = struct.unpack_from('<I', data, 4)[0]
io  = struct.unpack_from('<I', data, 0x14)[0]
want = [s.lower() for s in sys.argv[1:]]
ok = 0; fail = 0
for i in range(cnt):
    b = io + i * 28
    sig, off, ln, oln = struct.unpack_from('<IIII', data, b)
    raw = data[off:off + ln]
    if raw[:2] != b'\x7a\x1c':
        continue
    try:
        co = RS.P(RS.member_marshal(raw)).load()
    except Exception:
        fail += 1; continue
    ok += 1
    fn = co.get('file')
    fn = fn.decode('latin1', 'ignore') if isinstance(fn, bytes) else str(fn)
    low = fn.lower().replace('\\', '/')
    if not want or any(w in low for w in want):
        sys.stdout.write('%08x  %s\n' % (sig, fn))
sys.stderr.write('# decoded_ok=%d decode_fail=%d total=%d\n' % (ok, fail, cnt))
