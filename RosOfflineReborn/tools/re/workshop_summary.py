# workshop_summary.py -- summarize the Looks>Workshop economy: exchange series + the
# dts_hall_prop appearance tables it composes/decomposes/exchanges.
import os, re, ast

DIR = r'C:\Users\User\AppData\Local\Temp\claude\C--Users-User-Desktop-RulesOfSurvivalOld\6e587f60-792d-4f69-9971-65cd13822943\scratchpad\assets_data'

def load(fn):
    src = open(os.path.join(DIR, fn), 'rb').read().decode('utf-8', 'replace')
    src = '\n'.join(l for l in src.splitlines() if not re.match(r'return\b', l))
    ns = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    try: ns[t.id] = ast.literal_eval(node.value)
                    except Exception: pass
    return ns

PROP_FILES = {'exch_d255e294.py': '服装外观 costumes',
              'exch_1e8c7f7c.py': '枪械外观 weapon skins',
              'exch_46e312a3.py': '其他外观 other'}

# build a prop-id -> (name, table) index + tally compose/decompose economy
propidx = {}
print('==================== dts_hall_prop appearance tables (Workshop items) ====================')
for fn, label in PROP_FILES.items():
    data = load(fn).get('data', {})
    q = {}
    canbuy = candec = 0
    for pid, p in data.items():
        v = p.get('value', {})
        propidx[pid] = (v.get('NAME'), label)
        pt = v.get('PROP_TYPE', {})
        ptv = pt.get('value', {}) if isinstance(pt, dict) else {}
        q[v.get('QUALITY')] = q.get(v.get('QUALITY'), 0) + 1
        if ptv.get('CAN_BUY'): canbuy += 1
        if ptv.get('CAN_DECOMPOSE'): candec += 1
    print(u'\n-- %s (%s): %d props' % (fn, label, len(data)))
    print(u'   quality dist: %s | CAN_BUY=%d  CAN_DECOMPOSE=%d' % (
        {k: q[k] for k in sorted(q, key=lambda x: (x is None, x))}, canbuy, candec))
    # a couple examples with the compose/decompose economy
    for pid in sorted(data)[:2]:
        v = data[pid]['value']; ptv = v.get('PROP_TYPE', {}).get('value', {})
        print(u'   e.g. %s %s  buy=%s(t%s) compose=%s(t%s) decompose=%s(t%s) q%s' % (
            pid, v.get('NAME'), ptv.get('BUY_NUM'), ptv.get('BUY_TYPE'),
            ptv.get('COMPOSE_NUM'), ptv.get('COMPOSE_TYPE'),
            ptv.get('DECOMPOSE_NUM'), ptv.get('DECOMPOSE_TYPE'), v.get('QUALITY')))

# resolve the exchange series suggest-packages to names
print('\n\n==================== data_exchange_series (Workshop series) ====================')
ex = load('8714a867.py').get('data', {})
for sid in sorted(ex):
    e = ex[sid]; v = e['value']
    ids = v.get('SUGGEST_PACKAGE') or v.get('APPEARNCE_IDS') or []
    resolved = [u'%s=%s' % (i, (propidx.get(i, ('?',))[0] or '?')) for i in ids]
    print(u'\n[%s] %s (%s)' % (sid, v.get('NAME'), e.get('type')))
    print(u'    ids: %s' % ', '.join(resolved))
