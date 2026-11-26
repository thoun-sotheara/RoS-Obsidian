# Faithful Python 3 port of CPython 2.x Modules/rotormodule.c (Lance Ellinghouse, 1994).
# Byte-compatible with the original `rotor` module (validated vs the documented test
# vector newrotor('key',12).encrypt('bar') == b'\xab\x34\xf3'). Used to brute-force the
# NeoX script rotor key for the RoS revival research project.
import math

def _cmod(a, b):   # C truncated-toward-zero modulo
    r = abs(a) % abs(b)
    return r if a >= 0 else -r
def _cdiv(a, b):   # C truncated-toward-zero division
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q
def _s16(v):
    v &= 0xffff
    return v - 0x10000 if v >= 0x8000 else v

class Rotor:
    def __init__(self, key, num_rotors=6):
        if isinstance(key, str):
            key = key.encode('latin1', 'ignore')
        self.size = 256
        self.rotors = num_rotors
        self.e_rotor = bytearray(num_rotors * 256)
        self.d_rotor = bytearray(num_rotors * 256)
        self.positions = [0] * num_rotors
        self.advances = [0] * num_rotors
        self.seed = [0, 0, 0]
        self._set_key(key)

    def _set_key(self, key):
        k1, k2, k3, k4, k5 = 995, 576, 767, 671, 463
        for ch in key:
            ki = ch & 0xff
            k1 = (((k1 << 3 | k1 >> 13) + ki) & 65535)
            k2 = (((k2 << 3 | k2 >> 13) ^ ki) & 65535)
            k3 = (((k3 << 3 | k3 >> 13) - ki) & 65535)
            k4 = ((ki - (k4 << 3 | k4 >> 13)) & 65535)
            k5 = (((k5 << 3 | k5 >> 13) ^ (0xFFFF ^ ki)) & 65535)
        self.key = [_s16(k1), _s16(k2 | 1), _s16(k3), _s16(k4), _s16(k5)]
        self._set_seed()

    def _set_seed(self):
        self.seed = [self.key[0], self.key[1], self.key[2]]

    def _r_random(self):
        x, y, z = self.seed
        x = 171 * _cmod(x, 177) - 2 * _cdiv(x, 177)
        y = 172 * _cmod(y, 176) - 35 * _cdiv(y, 176)
        z = 170 * _cmod(z, 178) - 63 * _cdiv(z, 178)
        if x < 0: x += 30269
        if y < 0: y += 30307
        if z < 0: z += 30323
        self.seed = [x, y, z]
        term = (x / 30269.0) + (y / 30307.0) + (z / 30323.0)
        val = term - math.floor(term)
        return 0.0 if val >= 1.0 else val

    def _r_rand(self, s):
        return int(self._r_random() * s) % s

    def _init(self):
        self._set_seed()
        ident = bytes(range(256))
        for i in range(self.rotors):
            self.e_rotor[i * 256:(i + 1) * 256] = ident
            self.d_rotor[i * 256:(i + 1) * 256] = ident
            self.positions[i] = 1
            self.advances[i] = 1
        for i in range(self.rotors):
            base = i * 256
            self.positions[i] = self._r_rand(256)
            self.advances[i] = 1 + 2 * self._r_rand(128)
            e = self.e_rotor; d = self.d_rotor
            ii = 256
            while 2 <= ii:
                q = self._r_rand(ii)
                ii -= 1
                j = e[base + q]
                e[base + q] = e[base + ii]
                e[base + ii] = j
                d[base + j] = ii
            d[base + e[base]] = 0

    def _advance(self):
        for i in range(self.rotors):
            temp = self.positions[i] + self.advances[i]
            self.positions[i] = temp % 256
            if temp >= 256 and i < self.rotors - 1:
                self.positions[i + 1] = 1 + self.positions[i + 1]

    def decrypt(self, data):
        self._init()
        out = bytearray(len(data))
        pos = self.positions; dr = self.d_rotor; R = self.rotors
        for n, c in enumerate(data):
            tc = c
            i = R - 1
            while 0 <= i:
                tc = (pos[i] ^ dr[i * 256 + tc]) % 256
                i -= 1
            out[n] = tc
            self._advance()
        return bytes(out)

    def encrypt(self, data):
        if isinstance(data, str):
            data = data.encode('latin1')
        self._init()
        out = bytearray(len(data))
        pos = self.positions; er = self.e_rotor; R = self.rotors
        for n, p in enumerate(data):
            tp = p
            for i in range(R):
                tp = er[i * 256 + ((pos[i] ^ tp) % 256)]
            out[n] = tp
            self._advance()
        return bytes(out)

def newrotor(key, num_rotors=6):
    return Rotor(key, num_rotors)

if __name__ == '__main__':
    got = newrotor('key', 12).encrypt('bar')
    print('encrypt(bar) =', got.hex(), '  expected = ab34f3', '  MATCH' if got == b'\xab\x34\xf3' else '  *** MISMATCH ***')
    # round-trip
    rt = newrotor('mykey', 6)
    ct = rt.encrypt(b'hello world')
    print('roundtrip:', newrotor('mykey', 6).decrypt(ct))
