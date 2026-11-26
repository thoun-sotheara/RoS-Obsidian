# Runtime Python injector for the 32-bit ros.exe (attach-to-running).
# Hook PyEval_EvalFrameEx (GIL held, fires every frame) -> on first fire run a Python
# payload via PyRun_SimpleStringFlags(code, NULL).  RVAs verified live (base 0x100000).
import frida, sys, base64, time, json, os

RVA_EVAL = 0xec52b0    # PyEval_EvalFrameEx  (hook here; GIL held)
RVA_PYRUN = 0xeab280   # PyRun_SimpleStringFlags(char* command, PyCompilerFlags* flags) -> int, cdecl

def load_payload():
    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        return open(sys.argv[1], "r", encoding="utf-8").read()
    # default self-test payload: write a marker file to prove injection works
    script_dir = os.path.dirname(os.path.abspath(__file__))
    ok_log = os.path.normpath(os.path.join(script_dir, "..", "servers", "logs", "INJECT_OK.txt")).replace("\\", "/")
    return (r"f=open(r'%s','w');"
            r"f.write('injection works from inside ros.exe\n');f.close()" % ok_log)

payload = load_payload()
b64 = base64.b64encode(payload.encode("utf-8")).decode()
runner = "import base64\nexec(base64.b64decode(%s))\n" % json.dumps(b64)

JS = """
var ros = Process.findModuleByName('ros.exe') || Process.enumerateModules()[0];
var base = ros.base;
var EVAL = base.add(%d);
var PyRun = new NativeFunction(base.add(%d), 'int', ['pointer','pointer'], 'mscdecl');
var RUNNER = %s;
var fired=false, inPayload=false;
Interceptor.attach(EVAL, { onEnter: function(args){
  if (fired || inPayload) return;
  fired = true; inPayload = true;
  try { var c = Memory.allocUtf8String(RUNNER); var r = PyRun(c, ptr(0)); send('### PyRun returned '+r); }
  catch(e){ send('### PyRun ERROR '+e); }
  inPayload = false;
}});
send('injector armed: hook PyEval_EvalFrameEx @ '+EVAL+', PyRun @ '+base.add(%d));
""" % (RVA_EVAL, RVA_PYRUN, json.dumps(runner), RVA_PYRUN)

def _find_pid(dev, name="ros.exe"):
    # Prefer the PID recorded by START_OLD_REVIVE.bat; image-name lookup can attach
    # to an unrelated stale client when more than one ros.exe exists.
    target = os.environ.get("ROS_TARGET_PID", "").strip()
    if target:
        try:
            wanted = int(target)
            for p in dev.enumerate_processes():
                if p.pid == wanted and p.name.lower() == name.lower():
                    return p.pid
            return None
        except Exception:
            print("invalid ROS_TARGET_PID=%r; falling back to image lookup" % target)
    try:
        for p in dev.enumerate_processes():
            if p.name.lower() == name.lower():
                return p.pid
    except Exception as e:
        print("enumerate_processes error: %r" % e)
    return None

# Robust attach: retry by PID for up to ~40s (covers ros.exe still booting), and
# log the FULL error if it never works so we can see the real cause next run.
dev = frida.get_local_device()
session = None
last = None
for attempt in range(1, 41):
    try:
        pid = _find_pid(dev, "ros.exe")
        if pid is None:
            last = "attempt %d: ros.exe not in process list yet" % attempt
            print(last)
            time.sleep(1)
            continue
        print("attempt %d: attaching to ros.exe pid=%d ..." % (attempt, pid))
        session = dev.attach(pid)
        print("ATTACHED ok to pid=%d" % pid)
        break
    except Exception as e:
        last = "attempt %d: attach failed: %r" % (attempt, e)
        print(last)
        time.sleep(1)

if session is None:
    print("INJECT FAILED after retries. last error: %s" % last)
    import traceback as _tb
    _tb.print_exc()
    sys.exit(1)

sc = session.create_script(JS)
sc.on('message', lambda m,d: print('[f]', m.get('payload', m)))
sc.load()
time.sleep(3)
print("injector loaded; payload dispatched.")
