# inspect_data.py -- exec each extracted (unencrypted) data-table .py and summarize
# what top-level structures it defines, so we can map file -> table.
import os, glob, sys, re

DIR = sys.argv[1] if len(sys.argv) > 1 else r'C:\Users\User\AppData\Local\Temp\claude\C--Users-User-Desktop-RulesOfSurvivalOld\6e587f60-792d-4f69-9971-65cd13822943\scratchpad\assets_data'

class _Stub(object):
    def __call__(self, *a, **k): return a[0] if a else ''
    def __getattr__(self, n): return _Stub()

def load_ns(src, p):
    ns = {}
    for _ in range(200):
        try:
            exec(compile(src, p, 'exec'), ns); return ns
        except NameError as e:
            m = re.search(r"name '(\w+)' is not defined", str(e))
            if not m: raise
            ns[m.group(1)] = _Stub()
    return ns

for p in sorted(glob.glob(os.path.join(DIR, '*.py'))):
    src = open(p, 'rb').read().decode('utf-8', 'replace')
    try:
        ns = load_ns(src, p)
    except Exception as e:
        print('%-16s EXEC-ERR %s' % (os.path.basename(p), str(e)[:70]))
        continue
    parts = []
    for k, v in ns.items():
        if k.startswith('__'):
            continue
        if isinstance(v, dict):
            # peek at a sample value's fields
            sk = list(v.keys())[:3]
            fields = []
            for kk in v:
                if isinstance(v[kk], dict):
                    fields = list(v[kk].keys()); break
            parts.append('%s=dict(%d) keys=%s fields=%s' % (k, len(v), sk, fields[:12]))
        elif isinstance(v, (list, tuple)):
            parts.append('%s=%s(%d)' % (k, type(v).__name__, len(v)))
        else:
            parts.append('%s=%r' % (k, repr(v)[:40]))
    print('%-16s %s' % (os.path.basename(p), ' | '.join(parts) if parts else '(no top-level vars)'))
