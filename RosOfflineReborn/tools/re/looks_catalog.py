# looks_catalog.py -- render the Looks (cloth) mall catalog from the decompiled shards.
import os, re, ast

DIR = r'C:\Users\User\AppData\Local\Temp\claude\C--Users-User-Desktop-RulesOfSurvivalOld\6e587f60-792d-4f69-9971-65cd13822943\scratchpad\assets_data'

def load(fn):
    src = open(os.path.join(DIR, fn), 'rb').read().decode('utf-8', 'replace')
    # drop decompiler artifacts: module-level `return ...` lines
    src = '\n'.join(l for l in src.splitlines() if not re.match(r'return\b', l))
    tree = ast.parse(src)
    ns = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    try:
                        ns[t.id] = ast.literal_eval(node.value)
                    except Exception:
                        pass
    return ns

grand = 0
for shard in ('data_mall_11.py', 'data_mall_12.py'):
    ns = load(shard)
    data = ns.get('data', {})
    name = ns.get('name', '')
    cloth = [(k, v.get('value', v)) for k, v in data.items()
             if (v.get('value', v) or {}).get('IS_DISPLAY_IN_CLOTH_MALL')]
    other = len(data) - len(cloth)
    print(u'\n==================== %s  (%s) : %d entries, %d cloth-mall, %d other ====================' % (
        shard, name, len(data), len(cloth), other))
    for k, val in sorted(cloth, key=lambda x: x[0]):
        print(u'  id=%-5s prop=%-7s price=%-7s cur=%s disc=%-3s limit=%s/%s(p%s)  %s' % (
            k, val.get('HALL_PROP_ID'), val.get('PRICE'), val.get('CURRENCY_ID'),
            val.get('CURRENT_DISCOUNT'), val.get('PURCHASE_LIMIT_NUM'), val.get('MAX_BUY_LIMIT'),
            val.get('PURCHASE_LIMIT_PERIOD'), val.get('NAME')))
    grand += len(cloth)
    noncloth = [(k, v.get('value', v)) for k, v in data.items()
                if not (v.get('value', v) or {}).get('IS_DISPLAY_IN_CLOTH_MALL')]
    if noncloth:
        print(u'  ---- non-cloth (Classic discount mall) in %s: %d ----' % (shard, len(noncloth)))
        for k, val in sorted(noncloth, key=lambda x: x[0]):
            print(u'    id=%-5s prop=%-7s price=%-7s cur=%s disc=%-3s  %s' % (
                k, val.get('HALL_PROP_ID'), val.get('PRICE'), val.get('CURRENCY_ID'),
                val.get('CURRENT_DISCOUNT'), val.get('NAME')))
print(u'\nTOTAL cloth-mall (Looks) items: %d' % grand)
