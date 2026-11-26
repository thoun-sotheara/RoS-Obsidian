# -*- coding: utf-8 -*-
import traceback

LOG = r'D:/Game/RosOfflineReborn/tools/servers/logs/EXTCONFIGS_PROBE.txt'


def log(s):
    try:
        f = open(LOG, 'a')
        f.write(str(s) + '\n')
        f.close()
    except Exception:
        pass


try:
    import extconfigs
    log('module=%r file=%r' % (extconfigs, getattr(extconfigs, '__file__', None)))
    f = getattr(extconfigs, 'getServiceAccessPoint', None)
    log('getServiceAccessPoint=%r' % (f,))
    co = getattr(f, 'func_code', getattr(f, '__code__', None))
    if co is not None:
        log('code file=%r first=%r args=%r names=%r consts=%r' % (
            co.co_filename, co.co_firstlineno,
            co.co_varnames[:co.co_argcount], co.co_names, co.co_consts))
    for name in sorted(dir(extconfigs)):
        if name.startswith('__'):
            continue
        try:
            v = getattr(extconfigs, name)
        except Exception as e:
            log('%s=<err %r>' % (name, e))
            continue
        if isinstance(v, (dict, list, tuple, str, int, float, bool)):
            r = repr(v)
            if len(r) > 800:
                r = r[:800] + '...'
            log('%s=%s' % (name, r))
    for arg in (0, 1, 10001, 4708287, '0', '10001', '4708287'):
        try:
            log('call %r -> %r' % (arg, f(arg)))
        except Exception as e:
            log('call %r RAISE %r' % (arg, e))
except Exception:
    log('ERROR\n' + traceback.format_exc())
