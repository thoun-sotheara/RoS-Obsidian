# -*- coding: utf-8 -*-
import ros_dump_module as R
def nm(b):
    return b.decode('latin1') if isinstance(b,bytes) else str(b)
data,index=R.load_npk()
root=R.get_code(data,index,0xe1309076)
stack=[root]
want={'DoLoadNeoxScene','_reloadMapData','waitForTerrainReady','teleport','_preloadLevelResCoro'}
while stack:
    co=stack.pop(0)
    kids=[c for c in (co.consts or []) if isinstance(c,R.Code)]
    if nm(co.name) in want:
        print('='*70)
        print('FUNC',nm(co.name),'argc',co.argcount)
        print('varnames:',[nm(x) for x in (co.varnames or [])])
        print('names   :',[nm(x) for x in (co.names or [])])
        consts=[]
        for c in (co.consts or []):
            if isinstance(c,R.Code): consts.append('<code %s>'%nm(c.name))
            elif isinstance(c,bytes):
                try: consts.append(repr(c.decode('latin1')))
                except: consts.append(repr(c))
            else: consts.append(repr(c))
        print('consts  :',consts)
    stack.extend(kids)
