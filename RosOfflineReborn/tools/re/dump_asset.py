# dump_asset.py -- dump PLAINTEXT data-table entries out of a NeoX .npk by their
# NXPK signature (the u32 "sign" in the index). assets.npk stores data_*.py
# tables uncompressed/unencrypted, so a sig is all you need to recover a table.
# Usage: python dump_asset.py <npk> <sig-hex...>
#   e.g. python dump_asset.py ../../ros/assets.npk 871c6483 58ed3c82
# Each matching entry is printed (magic + size) and written next to this script
# as <sig>.py so it can be diffed / grepped. Read-only w.r.t. the game.
import struct, zlib, sys, os

def main():
    if len(sys.argv) < 3:
        print("usage: python dump_asset.py <npk> <sig-hex...>")
        return 2
    npk = sys.argv[1]
    want = set(int(s, 16) for s in sys.argv[2:])
    outdir = os.path.dirname(os.path.abspath(__file__))
    data = open(npk, "rb").read()
    cnt = struct.unpack_from("<I", data, 4)[0]
    io = struct.unpack_from("<I", data, 0x14)[0]
    found = 0
    for i in range(cnt):
        b = io + i * 28
        sig, off, ln, oln, zcrc, crc, zflag, fflag = struct.unpack_from("<IIIIIIHH", data, b)
        if sig not in want:
            continue
        raw = data[off:off + ln]
        dec = raw
        if raw[:2] in (b"\x78\x9c", b"\x78\x01", b"\x78\xda"):
            try:
                dec = zlib.decompress(raw)
            except Exception:
                pass
        magic = dec[:4]
        ext = "py" if magic[:1] == b"#" else "dat"
        p = os.path.join(outdir, "%08x.%s" % (sig, ext))
        open(p, "wb").write(dec)
        found += 1
        print("%08x  %9d bytes  magic=%s  -> %s" % (sig, len(dec), magic.hex(), p))
    print("found %d/%d requested sigs" % (found, len(want)))
    return 0 if found else 1

if __name__ == "__main__":
    sys.exit(main())
