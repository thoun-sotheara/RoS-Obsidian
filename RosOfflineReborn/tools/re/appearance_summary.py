# appearance_summary.py -- summarize every dts_hall_prop shard + cultivate tables:
# category name, item count, quality distribution, PROP_TYPE subtypes, buy/compose/decompose.
import os, re, ast, glob

DIR = r'C:\Users\User\AppData\Local\Temp\claude\C--Users-User-Desktop-RulesOfSurvivalOld\6e587f60-792d-4f69-9971-65cd13822943\scratchpad\appearance'

def load(path):
    src = open(path, 'rb').read().decode('utf-8', 'replace')
    emb = ''
    m = re.search(r'Embedded file name:.*[\\/]([\w.]+)', src)
    if m: emb = m.group(1)
    src = '\n'.join(l for l in src.splitlines() if not re.match(r'return\b', l))
    ns = {}
    try:
        for node in ast.parse(src).body:
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        try: ns[t.id] = ast.literal_eval(node.value)
                        except Exception: pass
    except Exception:
        pass
    return ns, emb

rows = []
total_props = 0
for path in glob.glob(os.path.join(DIR, '*.py')):
    if os.path.basename(path).startswith('dec_') is False and 'hall_prop' not in open(path,'rb').read(400).decode('utf-8','ignore').lower() and 'cultivate' not in path and 'recommand' not in path:
        # only process files that look like appearance data
        pass
    ns, emb = load(path)
    data = ns.get('data')
    if not isinstance(data, dict) or not data:
        continue
    name = ns.get('name', '')
    q, subtypes = {}, {}
    canbuy = candec = 0
    for pid, p in data.items():
        v = (p.get('value', {}) if isinstance(p, dict) else {}) or {}
        q[v.get('QUALITY')] = q.get(v.get('QUALITY'), 0) + 1
        pt = v.get('PROP_TYPE', {})
        st = pt.get('type') if isinstance(pt, dict) else None
        if st:
            subtypes[st] = subtypes.get(st, 0) + 1
        ptv = pt.get('value', {}) if isinstance(pt, dict) else {}
        if isinstance(ptv, dict):
            if ptv.get('CAN_BUY'): canbuy += 1
            if ptv.get('CAN_DECOMPOSE'): candec += 1
    rows.append((emb or os.path.basename(path), name, len(data), q, subtypes, canbuy, candec))
    if 'hall_prop' in (emb or '').lower():
        total_props += len(data)

def keyf(r):
    m = re.search(r'_(\d+)\.py', r[0])
    return (0, int(m.group(1))) if m else (1, r[0])

for emb, name, n, q, st, cb, cd in sorted(rows, key=keyf):
    qs = ' '.join('q%s:%s' % (k, q[k]) for k in sorted(q, key=lambda x: (x is None, x)))
    sts = ', '.join('%s:%s' % (k, st[k]) for k in sorted(st, key=lambda x: st[x], reverse=True))
    print(u'%-34s %-26s n=%-4d  [%s]  buy=%d dec=%d' % (emb, name, n, qs, cb, cd))
    if sts:
        print(u'      subtypes: %s' % sts)
print(u'\nTOTAL dts_hall_prop appearance props: %d' % total_props)
