# Dynamic script/endpoint recovery for the RoS revival research project.
#
# When ros.exe runs, the NeoX engine decrypts its scripts into memory to execute
# them. This tool reads the (32-bit) ros.exe process's committed memory, harvests
# all printable strings, and flags the things we actually care about: server URLs,
# hostnames, ip:port, and decrypted Python script text (paths, message/opcode names).
#
# No rotor key required — we read the plaintext after the engine decrypts it.
#
# Usage:  python tools/memdump.py [pid|process_name]   (default: ros.exe)
import ctypes, ctypes.wintypes as w, sys, re, os

k32 = ctypes.WinDLL('kernel32', use_last_error=True)
OUT_STRINGS = os.path.join(os.path.dirname(__file__), 'mem_strings.txt')
OUT_REGIONS = os.path.join(os.path.dirname(__file__), 'mem_pyregions')

PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010
MEM_COMMIT = 0x1000
PAGE_GUARD = 0x100
READABLE = {0x02, 0x04, 0x08, 0x20, 0x40, 0x80}  # RO, RW, WC, EXEC_R, EXEC_RW, EXEC_WC

class MBI(ctypes.Structure):
    _fields_ = [("BaseAddress", ctypes.c_ulonglong), ("AllocationBase", ctypes.c_ulonglong),
                ("AllocationProtect", w.DWORD), ("__a1", w.DWORD),
                ("RegionSize", ctypes.c_ulonglong), ("State", w.DWORD),
                ("Protect", w.DWORD), ("Type", w.DWORD), ("__a2", w.DWORD)]

class PE32(ctypes.Structure):
    _fields_ = [("dwSize", w.DWORD), ("cntUsage", w.DWORD), ("th32ProcessID", w.DWORD),
                ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)), ("th32ModuleID", w.DWORD),
                ("cntThreads", w.DWORD), ("th32ParentProcessID", w.DWORD),
                ("pcPriClassBase", ctypes.c_long), ("dwFlags", w.DWORD),
                ("szExeFile", ctypes.c_char * 260)]

def find_pids(name):
    snap = k32.CreateToolhelp32Snapshot(0x2, 0)
    pe = PE32(); pe.dwSize = ctypes.sizeof(pe); out = []
    if k32.Process32First(snap, ctypes.byref(pe)):
        while True:
            if pe.szExeFile.decode('latin1').lower() == name.lower():
                out.append(pe.th32ProcessID)
            if not k32.Process32Next(snap, ctypes.byref(pe)): break
    k32.CloseHandle(snap)
    return out

URL  = re.compile(rb'https?://[A-Za-z0-9._~:/?#%@!$&()*+,;=-]{4,200}')
HOST = re.compile(rb'(?:[A-Za-z0-9_-]+\.){1,5}(?:com|net|cn|easebar|netease|163)\b[A-Za-z0-9./_-]*')
IPP  = re.compile(rb'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}:[0-9]{2,5}\b')
NETKW= re.compile(rb'[A-Za-z0-9_./]*(?:gate|gateway|gamesvr|gameserver|serverlist|lobby|login|gds|gateserver|relay)[A-Za-z0-9_./]*', re.I)
PYHINT = (b'.py', b'co_', b'script/', b'script\\', b'common/', b'def ', b'self.')
PRINTABLE = re.compile(rb'[\x20-\x7e]{5,}')

def main():
    target = sys.argv[1] if len(sys.argv) > 1 else 'ros.exe'
    if target.isdigit():
        pids = [int(target)]
    else:
        pids = find_pids(target)
    if not pids:
        print('process not found:', target); return
    pid = pids[0]
    print('attaching to pid', pid)
    h = k32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)
    if not h:
        print('OpenProcess FAILED err=%d (anti-cheat may be blocking PROCESS_VM_READ)' % ctypes.get_last_error())
        return
    os.makedirs(OUT_REGIONS, exist_ok=True)
    urls, hosts, ipps, netkws = set(), set(), set(), set()
    addr = 0; total = 0; pyregions = 0
    mbi = MBI()
    sf = open(OUT_STRINGS, 'wb')
    cap = 600 * 1024 * 1024  # cap strings file at 600MB
    written = 0
    while addr < 0x7fffffff:
        if not k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
            break
        size = mbi.RegionSize
        nxt = mbi.BaseAddress + size
        if mbi.State == MEM_COMMIT and (mbi.Protect & 0xff) in READABLE and not (mbi.Protect & PAGE_GUARD):
            buf = ctypes.create_string_buffer(size)
            read = ctypes.c_size_t(0)
            if k32.ReadProcessMemory(h, ctypes.c_void_p(mbi.BaseAddress), buf, size, ctypes.byref(read)) and read.value:
                data = buf.raw[:read.value]
                total += len(data)
                for m in URL.findall(data):  urls.add(m[:200])
                for m in HOST.findall(data): hosts.add(m[:120])
                for m in IPP.findall(data):  ipps.add(m)
                for m in NETKW.findall(data):
                    if len(m) < 80: netkws.add(m)
                if any(h_ in data for h_ in PYHINT):
                    pyregions += 1
                    fn = os.path.join(OUT_REGIONS, '%08x.bin' % mbi.BaseAddress)
                    open(fn, 'wb').write(data)
                if written < cap:
                    for s in PRINTABLE.findall(data):
                        sf.write(s + b'\n'); written += len(s) + 1
        addr = nxt if nxt > addr else addr + 0x1000
    sf.close(); k32.CloseHandle(h)
    print('scanned %d bytes of committed memory; %d python-ish regions dumped' % (total, pyregions))
    def show(title, s):
        s = sorted(x.decode('latin1') for x in s)
        print('\n=== %s (%d) ===' % (title, len(s)))
        for x in s[:40]: print('   ', x)
    show('URLs', urls); show('hostnames', hosts); show('ip:port', ipps); show('gate/login keywords', netkws)
    print('\nstrings -> %s   python regions -> %s' % (OUT_STRINGS, OUT_REGIONS))

if __name__ == '__main__':
    main()
