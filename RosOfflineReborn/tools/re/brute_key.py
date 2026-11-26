# Brute-force the NeoX script rotor key against every string in the memory dump.
# Tests several (header-offset, num_rotors) layouts, since the uniform 7a1c prefix
# could be rotor(789c) at offset 0, OR a 2-byte file magic with the rotor stream at offset 2.
import sys, os, zlib, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from rotorpy import newrotor

ENC_DIR = os.path.join(ROOT, 'extracted', 'script_out')
MEM = os.path.join(HERE, 'mem_strings.txt')
ZMAG = {b'\x78\x9c', b'\x78\x01', b'\x78\xda', b'\x78\x5e'}

encfiles = sorted(os.listdir(ENC_DIR))
fullbytes = open(os.path.join(ENC_DIR, encfiles[0]), 'rb').read()

cands = set()
dn, dt, df = 'j2h56ogodh3se', '=dziaq.', '|os=5v7!"-234'
cands.add((dn * 4 + (dt + dn + df) * 5 + '!' + '#' + dt * 7 + df * 2 + '*' + '&' + "'").encode('latin1'))
with open(MEM, 'rb') as f:
    for line in f:
        s = line.rstrip(b'\r\n')
        if 4 <= len(s) <= 1024:
            cands.add(s)
cands = sorted(cands, key=len, reverse=True)
print('candidates:', len(cands), '| probe:', encfiles[0], flush=True)

def check(key, rotors, off):
    try:
        if newrotor(key, rotors).decrypt(fullbytes[off:off + 24])[:2] not in ZMAG:
            return False
        return len(zlib.decompress(newrotor(key, rotors).decrypt(fullbytes[off:]))) > 16
    except Exception:
        return False

# (offset, rotors) layouts to try, most likely first. offset0/rotors6 already ruled out.
combos = [(2, 6), (4, 6), (2, 8), (0, 8), (4, 8), (0, 12), (2, 12), (0, 4)]
found = None
t0 = time.time()
for off, rotors in combos:
    print('--- offset=%d num_rotors=%d (%.0fs) ---' % (off, rotors, time.time() - t0), flush=True)
    for i, key in enumerate(cands):
        if check(key, rotors, off):
            found = (key, rotors, off); break
        if i % 40000 == 0 and i:
            print('  %d/%d (%.0fs)' % (i, len(cands), time.time() - t0), flush=True)
        if time.time() - t0 > 1400:
            break
    if found or time.time() - t0 > 1400:
        break

if found:
    key, rotors, off = found
    dec = newrotor(key, rotors).decrypt(fullbytes[off:])
    dz = zlib.decompress(dec)
    print('\n*** KEY FOUND ***  offset=%d rotors=%d' % (off, rotors), flush=True)
    print('key (repr) =', repr(key))
    print('key (hex)  =', key.hex())
    print('decompressed %d bytes, head = %r' % (len(dz), dz[:80]), flush=True)
    open(os.path.join(HERE, 'ROTOR_KEY.txt'), 'wb').write(
        b'offset=%d\nrotors=%d\nkey=%s\nhex=%s\n' % (off, rotors, key, key.hex().encode()))
else:
    print('\nno key found (offset/rotor variants exhausted within time cap)', flush=True)
