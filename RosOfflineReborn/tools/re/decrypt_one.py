#!/usr/bin/env python3
# decrypt_one.py -- decode ONE script.npk member by sig and recursively dump every string const + co_name
# (reveals widget paths, format strings, label keys) for a target module. Usage: python decrypt_one.py <sighex>
import struct, sys
sys.path.insert(0, r"D:/Game/RosOfflineReborn/tools")
import ros_script_decrypt as R

def walk(co, depth=0, out=None, seen=None):
    if out is None: out = []
    if seen is None: seen = set()
    if not isinstance(co, dict): return out
    pad = "  " * depth
    nm = co.get('name'); nm = nm.decode('latin1','ignore') if isinstance(nm, bytes) else str(nm)
    out.append("%s== code: %s ==" % (pad, nm))
    names = [x.decode('latin1','ignore') for x in co.get('names', []) if isinstance(x, bytes)]
    if names: out.append("%s  names: %r" % (pad, names))
    strs = []
    for c in co.get('consts', []):
        if isinstance(c, bytes):
            try: s = c.decode('latin1','ignore')
            except Exception: s = repr(c)
            strs.append(s)
    if strs: out.append("%s  str-consts: %r" % (pad, strs))
    for c in co.get('consts', []):
        if isinstance(c, dict):
            walk(c, depth+1, out, seen)
    return out

def main():
    sig = int(sys.argv[1], 16)
    data = open(r'D:/Game/RosOfflineReborn/ros/script.npk','rb').read()
    cnt = struct.unpack_from('<I', data, 4)[0]; io = struct.unpack_from('<I', data, 0x14)[0]
    for i in range(cnt):
        b = io + i*28; s, off, ln, oln = struct.unpack_from('<IIII', data, b)
        if s != sig: continue
        raw = data[off:off+ln]
        co = R.P(R.member_marshal(raw)).load()
        fn = co['file'].decode('latin1','ignore') if isinstance(co['file'], bytes) else str(co['file'])
        print("FILE:", fn)
        print("\n".join(walk(co)))
        return
    print("sig %08x not found" % sig)

if __name__ == '__main__':
    main()
