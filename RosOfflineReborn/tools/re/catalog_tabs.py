# catalog_tabs.py -- render the mall/supply catalog from the extracted data tables.
import os, re, sys
from collections import defaultdict

DIR = r'C:\Users\User\AppData\Local\Temp\claude\C--Users-User-Desktop-RulesOfSurvivalOld\6e587f60-792d-4f69-9971-65cd13822943\scratchpad\assets_data'

class _Stub(object):
    def __call__(self, *a, **k): return a[0] if a else ''
    def __getattr__(self, n): return _Stub()

def load(fn):
    src = open(os.path.join(DIR, fn), 'rb').read().decode('utf-8', 'replace')
    ns = {}
    for _ in range(400):
        try:
            exec(compile(src, fn, 'exec'), ns); break
        except NameError as e:
            m = re.search(r"name '(\w+)'", str(e))
            if not m: break
            ns[m.group(1)] = _Stub()
    return ns

def unwrap(v):
    return v['value'] if isinstance(v, dict) and 'value' in v and isinstance(v['value'], dict) else v

# ---------- MALL GOODS (Classic / Looks) grouped by TAB_INDEX ----------
mall = load('069c7b24.py').get('data', {})
byt = defaultdict(list)
for gid, g in mall.items():
    byt[g.get('TAB_INDEX')].append(g)
print('==================== MALL GOODS (data_mall_goods) : %d goods ====================' % len(mall))
for t in sorted(byt, key=lambda x: (x is None, x)):
    print('\n---- TAB_INDEX %s : %d items ----' % (t, len(byt[t])))
    for g in sorted(byt[t], key=lambda x: x.get('ID', 0)):
        print(u'  id=%-6s cur=%s(type%s) item=%-7s limit=%s(t%s) %s..%s  %s' % (
            g.get('ID'), g.get('CURRENCY'), g.get('CURRENCY_TYPE'), g.get('ITEM_ID'),
            g.get('LIMIT_NUM'), g.get('LIMIT_TYPE'),
            str(g.get('START_TIME', ''))[:10], str(g.get('END_TIME', ''))[:10], g.get('NAME')))

# ---------- SUPPLY BOXES (Supply / Packs / Firearms) ----------
box = load('9e1c8652.py').get('data', {})
print('\n\n==================== SUPPLY BOXES (补给箱表) : %d ====================' % len(box))
for k in sorted(box):
    v = unwrap(box[k])
    name = v.get('NAME') or v.get('name') or ''
    keys = [kk for kk in v.keys() if kk not in ('NAME', 'name')]
    print(u'\n-- box key=%s  %s' % (k, name))
    for kk in keys:
        val = v[kk]
        s = repr(val)
        if len(s) > 160: s = s[:160] + '...'
        print(u'     %s = %s' % (kk, s))
