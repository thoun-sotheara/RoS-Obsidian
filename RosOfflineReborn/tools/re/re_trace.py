# Capstone-based navigator for the unpacked NeoX engine dump (base 0x401000).
# Commands:
#   strrefs <text>        find a string and the code that loads its pointer
#   disasm  <hexaddr> [n] disassemble n instructions from addr
#   callers <hexaddr>     find CALL sites (E8 rel32) targeting addr
#   funcstart <hexaddr>   scan back to the function prologue
import sys, struct
import capstone

BASE = 0x401000
D = open(r'D:\Game\RosOfflineReborn\tools\unpacked_text.bin', 'rb').read()
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)

def at(vaddr): return vaddr - BASE
def valid(vaddr): return 0 <= at(vaddr) < len(D)

def find_str(text):
    b = text.encode() if isinstance(text, str) else text
    out = []; s = 0
    while True:
        i = D.find(b, s)
        if i < 0: break
        out.append(BASE + i); s = i + 1
        if len(out) > 30: break
    return out

def ptr_refs(vaddr, limit=20):
    p = struct.pack('<I', vaddr); out = []; s = 0
    while True:
        i = D.find(p, s)
        if i < 0 or len(out) >= limit: break
        out.append(BASE + i); s = i + 1
    return out

def func_start(vaddr, back=4000):
    # scan backwards for int3 padding (cc cc) or a push ebp;mov ebp,esp prologue
    o = at(vaddr)
    for k in range(o, max(0, o - back), -1):
        if D[k:k+3] == b'\x55\x8b\xec':            # push ebp; mov ebp,esp
            return BASE + k
        if D[k-1:k+1] == b'\xcc\xcc' and D[k+1] != 0xcc:  # after int3 padding
            return BASE + (k + 1)
    return None

def disasm(vaddr, n=40):
    o = at(vaddr); code = D[o:o + n * 8]
    out = []
    for ins in md.disasm(code, vaddr):
        out.append('  0x%x: %-9s %s' % (ins.address, ins.mnemonic, ins.op_str))
        if len(out) >= n: break
        if ins.mnemonic in ('ret', 'retn') or (ins.mnemonic == 'int3' and len(out) > 2):
            break
    return '\n'.join(out)

def find_callers(target, limit=30):
    out = []
    s = 0
    while True:
        i = D.find(b'\xe8', s)
        if i < 0 or len(out) >= limit: break
        s = i + 1
        if at(0) <= i <= len(D) - 5:
            rel = struct.unpack_from('<i', D, i + 1)[0]
            dst = BASE + i + 5 + rel
            if dst == target:
                out.append(BASE + i)
    return out

cmd = sys.argv[1]
if cmd == 'strrefs':
    text = sys.argv[2]
    for sa in find_str(text):
        refs = ptr_refs(sa)
        print('string "%s" @0x%x  <- code refs: %s' % (text, sa, [hex(r) for r in refs]))
elif cmd == 'disasm':
    print(disasm(int(sys.argv[2], 16), int(sys.argv[3]) if len(sys.argv) > 3 else 40))
elif cmd == 'callers':
    t = int(sys.argv[2], 16)
    cs = find_callers(t)
    print('callers of 0x%x: %s' % (t, [hex(c) for c in cs]))
    for c in cs[:6]:
        fs = func_start(c)
        print('  call@0x%x  in func starting 0x%s' % (c, ('%x' % fs) if fs else '?'))
elif cmd == 'funcstart':
    print(hex(func_start(int(sys.argv[2], 16)) or 0))
