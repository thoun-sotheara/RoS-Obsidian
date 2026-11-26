# PyEval_EvalFrameEx is the largest function reachable from the PyRun eval chain
# (the bytecode interpreter loop). BFS from PyRun_StringFlags, size every function, report biggest.
import os, capstone
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = open(os.path.join(HERE, 'unpacked_text.bin'), 'rb').read()
BASE = 0x401000
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32); md.detail = True

def calls_in(start, maxlen=0x2000):
    fo = start - BASE
    if fo < 0 or fo >= len(DATA): return []
    out = []
    for ins in md.disasm(DATA[fo:fo+maxlen], start):
        if ins.mnemonic == 'call' and ins.operands and ins.operands[0].type == capstone.x86.X86_OP_IMM:
            t = ins.operands[0].imm
            if BASE <= t < BASE + len(DATA): out.append(t)
    return out

def fsize(start, cap=0x9000):
    fo = start - BASE; end = start
    for ins in md.disasm(DATA[fo:fo+cap], start):
        end = ins.address + ins.size
        if ins.mnemonic in ('ret', 'retn'):
            nfo = end - BASE; nxt = DATA[nfo:nfo+3]
            if not nxt or nxt[0] in (0xcc, 0x90) or nxt[:3] == b'\x55\x8b\xec':
                break
    return end - start

# BFS 3 levels from PyRun_StringFlags
seen = set(); frontier = [0x155e920]; allf = set()
for depth in range(3):
    nxt = []
    for f in frontier:
        if f in seen: continue
        seen.add(f); allf.add(f)
        nxt += calls_in(f)
    frontier = nxt

sized = sorted(((fsize(f), f) for f in allf), reverse=True)[:10]
print('largest functions reachable from the eval chain:')
for s, a in sized:
    print('  %s  size=0x%-5x  calls=%d' % (hex(a), s, len(calls_in(a, min(s, 0x6000)))))
print('\n>>> PyEval_EvalFrameEx (best guess) =', hex(sized[0][1]))
# verify it's a function start (prologue)
fo = sized[0][1] - BASE
print('    prologue bytes:', DATA[fo:fo+8].hex())
