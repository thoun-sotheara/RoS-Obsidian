# Stitch the dumped Mercury region chunks into one blob + disassemble a given function.
import capstone, glob, os, sys, re
FNDIR = r"D:\Game\RosOfflineReborn\tools\logs\fndump"
# load all region chunks (ros64_0x1d2000_at_0x1d2000.bin etc.), stitch by start addr
chunks = {}
for f in glob.glob(os.path.join(FNDIR, "ros64_0x1d?000_at_*.bin")) + glob.glob(os.path.join(FNDIR, "ros64_0x1d????_at_*.bin")):
    m = re.search(r"_at_(0x[0-9a-f]+)\.bin", f)
    if m: chunks[int(m.group(1),16)] = open(f,"rb").read()
if not chunks:
    print("no region chunks found"); raise SystemExit
lo = min(chunks); blob = bytearray()
cur = lo
for a in sorted(chunks):
    if a != cur:  # gap
        blob += b"\x00"*(a-cur)
        cur = a
    blob += chunks[a]; cur += len(chunks[a])
print("stitched region: +%x .. +%x (%d bytes)" % (lo, lo+len(blob), len(blob)))
tgt = int(sys.argv[1],16) if len(sys.argv)>1 else 0x1d26f0
count = int(sys.argv[2]) if len(sys.argv)>2 else 90
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64); md.detail=True
off = tgt - lo
base = tgt + 0x140000000
print("\n===== fn +%x =====" % tgt)
n=0
for insn in md.disasm(bytes(blob[off:]), base):
    rva=insn.address-0x140000000; note=""
    if insn.mnemonic=="call": note="  <-- call"
    elif insn.mnemonic in ("cmp","test") and "0x" in insn.op_str: note="  <-- check"
    elif insn.mnemonic in ("and","shr","shl") and "0x" in insn.op_str: note="  <-- bitop"
    print("  +%07x  %-9s %s%s" % (rva, insn.mnemonic, insn.op_str, note))
    n+=1
    if n>=count: break
