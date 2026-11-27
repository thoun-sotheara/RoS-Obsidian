# Disassemble dumped Mercury functions. Filenames: ros64_0x<target>_at_0x<start>.bin (bytes start at <start>).
import capstone, glob, os, sys, re
FNDIR = r"D:\Game\RosOfflineReborn\tools\logs\fndump"
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
md.detail = True
only = sys.argv[1] if len(sys.argv) > 1 else None
for f in sorted(glob.glob(os.path.join(FNDIR, "ros64_*.bin"))):
    m = re.search(r"ros64_(0x[0-9a-f]+)_at_(0x[0-9a-f]+)\.bin", os.path.basename(f))
    if not m:
        m2 = re.search(r"ros64_(0x[0-9a-f]+)\.bin", os.path.basename(f))
        target, start = (m2.group(1), m2.group(1)) if m2 else (None, None)
    else:
        target, start = m.group(1), m.group(2)
    if only and only not in target: continue
    code = open(f, "rb").read()
    base = int(start, 16) + 0x140000000
    target_addr = int(target, 16)
    print("\n===== fn target +%s (dump starts +%s, %d bytes) =====" % (target[2:], start[2:], len(code)))
    for insn in md.disasm(code, base):
        rva = insn.address - 0x140000000
        arrow = "  <== TARGET (backtrace return addr)" if rva == target_addr else ""
        print("  +%07x  %-9s %s%s" % (rva, insn.mnemonic, insn.op_str, arrow))
