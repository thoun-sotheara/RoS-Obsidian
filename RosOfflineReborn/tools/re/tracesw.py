import sys, ros_dump_module as R
data,index=R.load_npk()
def nm(b):
    try: return b.decode('latin1') if isinstance(b,bytes) else str(b)
    except: return repr(b)
targets=set(['PCEnableMode','PCEnableNewBattleUI','IsH45NA','DEBUG_UIBATTLEGROUNDS_INGAME','PCEnableServer','PCEnableAoI','PCEnableCython','PCEnableTraceAnalyze','PCEnableAccountFinalPlatform'])
for sig in [int(sys.argv[1],16)]:
    co=R.get_code(data,index,sig)
    names=[nm(x) for x in (co.names or [])]
    consts=co.consts
    import dis
    # walk bytecode
    code=co.code if hasattr(co,'code') else co.co_code
    print("NAMES:",names)
    print("CONSTS:",[nm(c) if not isinstance(c,R.Code) else '<code>' for c in consts])
