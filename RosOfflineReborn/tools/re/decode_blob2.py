# Comprehensive decode attempt on verifyHotfixCode's 'zxp+3uexi...' constant.
# Extract exact bytes from dump.bin, then try many keyed transforms, scoring for readable text/URLs.
import struct, mmap, os, bisect, itertools
HERE=os.path.dirname(os.path.abspath(__file__))
data=mmap.mmap(os.open(os.path.join(HERE,'dump.bin'),os.O_RDONLY),0,access=mmap.ACCESS_READ)
regs=[]
for line in open(os.path.join(HERE,'dump.idx')):
    b,s,o=(int(x,16) for x in line.split()); regs.append((b,s,o))
regs.sort(); bases=[b for b,_,_ in regs]
_os2=sorted(regs,key=lambda r:r[2]); _ok=[r[2] for r in _os2]
def va2fo(va):
    i=bisect.bisect_right(bases,va)-1
    if i<0: return None
    b,s,o=regs[i]; return o+(va-b) if b<=va<b+s else None
def fo2va(fo):
    i=bisect.bisect_right(_ok,fo)-1
    if i<0: return None
    b,s,o=_os2[i]; return b+(fo-o) if o<=fo<o+s else None
def u32(va):
    fo=va2fo(va); return struct.unpack('<I',data[fo:fo+4])[0] if fo is not None else None

i=data.find(b'zxp+3uexi')
va=fo2va(i); n=u32(va-0xC)
blob=bytes(data[va2fo(va):va2fo(va)+n])
print('blob len=%d'%n); print('raw=',blob[:80])

KW=[b'http',b'netease',b'update',b'.com',b'/pl/',b'md5',b'sign',b'code',b'h45na',b'hotfix',b'version',b'verify',b'https',b'key',b'def ',b'import']
def score(b):
    s=sum(b.count(k)*5 for k in KW)
    s+=sum(1 for c in b if 32<=c<127)/max(1,len(b))*3
    s+=sum(1 for c in b if 97<=c<123 or c in (47,46,58,95))/max(1,len(b))   # lowercase/url chars
    return s
INTS=[18,31,2,20,47]
results=[]
def add(name,b): results.append((name,score(b),b))

# single-byte xor/add/sub
for k in range(256):
    add('xor%02x'%k, bytes(c^k for c in blob))
    add('sub%d'%k, bytes((c-k)%256 for c in blob))
    add('add%d'%k, bytes((c+k)%256 for c in blob))
# 5-int key, all orderings, xor/sub(blob-key)/sub(key-blob)/add
for perm in set(itertools.permutations(INTS)):
    klen=len(perm)
    add('xorK'+str(perm), bytes(blob[i]^perm[i%klen] for i in range(len(blob))))
    add('subK'+str(perm), bytes((blob[i]-perm[i%klen])%256 for i in range(len(blob))))
    add('addK'+str(perm), bytes((blob[i]+perm[i%klen])%256 for i in range(len(blob))))
# position key: subtract index-based
add('sub-idx', bytes((blob[i]-i)%256 for i in range(len(blob))))
add('sub-idx-mod5', bytes((blob[i]-INTS[i%5])%256 for i in range(len(blob))))
# reverse then single-byte
rev=blob[::-1]
for k in range(256):
    add('rev^%02x'%k, bytes(c^k for c in rev))

results.sort(key=lambda r:-r[1])
print('\n=== top candidates ===')
for name,sc,b in results[:12]:
    printable=''.join(chr(c) if 32<=c<127 else '.' for c in b)
    print('%-16s %.1f  %s'%(name,sc,printable[:90]))
