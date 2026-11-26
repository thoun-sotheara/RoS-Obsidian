# Runtime Python injection into ros.exe via Frida.
# Strategy: spawn (so we control t=0) -> resume -> POLL memory at PyImport_AddModule until the
# packer has written the real prologue (55 8b ec 53 56 57) -> THEN install the hook (after the
# unpacker clobber, before Python's import burst) -> fire payload on patch-related imports while
# the main thread holds the GIL inside the hook.
import sys, base64, time
try:
    import frida
except ImportError:
    print('run:  python -m pip install frida'); sys.exit(1)

EXE = r'D:\Game\RosOfflineReborn\ros-revival\client_full\app\ros.exe'
CWD = r'D:\Game\RosOfflineReborn\ros-revival\client_full\app'

PAYLOAD = r'''x = 1 + 1'''
b64 = base64.b64encode(PAYLOAD.encode()).decode()
runner = "import base64; exec(base64.b64decode('%s'))" % b64

JS = '''
var EXPECT = [0x55,0x8b,0xec,0x53,0x56,0x57];   // PyImport_AddModule prologue (post-unpack)
var HOOKADDR = ptr('0x1560f10');
var RUNNER = "%s";
var installed = false, n = 0, fired = 0, inPayload = false;
function ready(){
  try { var b = new Uint8Array(HOOKADDR.readByteArray(6));
        for (var i=0;i<6;i++) if (b[i]!==EXPECT[i]) return false;
        return true; } catch(e){ return false; }
}
function install(){
  if (installed || !ready()) return;
  installed = true;
  var PyRun  = new NativeFunction(ptr('0x155b080'), 'int', ['pointer','pointer'], 'mscdecl');
  var AddMod = new NativeFunction(ptr('0x1560f10'), 'pointer', ['pointer'], 'mscdecl');
  Interceptor.attach(HOOKADDR, {
    onEnter: function (args) {
      if (inPayload) return;                       // ignore reentrant imports from our own calls
      var nm=''; try{ nm = args[0].readUtf8String(); }catch(e){}
      if (n < 300) { send('imp['+n+'] '+nm); n++; }
      if (fired < 2 && nm && nm.indexOf('urllib2')>=0) {
        fired++;
        inPayload = true;
        try { var mod = AddMod(args[0]); send('### AddModule('+nm+') -> ' + mod); }
        catch(e){ send('AddModule err '+e); }
        try { var c = Memory.allocUtf8String(RUNNER); var r = PyRun(c, ptr(0));
              send('### PyRun -> '+r); }
        catch(e){ send('PyRun err '+e); }
        inPayload = false;
      }
    }
  });
  send('HOOK INSTALLED (unpack detected)');
}
var iv = setInterval(install, 6);
send('polling for unpack...');
''' % runner

print('spawning ros.exe ...')
pid = frida.spawn([EXE], cwd=CWD)
session = frida.attach(pid)
script = session.create_script(JS)
script.on('message', lambda m, d: print('[f]', m.get('payload', m)))
script.load()
frida.resume(pid)
print('resumed; polling for unpack then hooking ...')
time.sleep(30)
print('done.')
