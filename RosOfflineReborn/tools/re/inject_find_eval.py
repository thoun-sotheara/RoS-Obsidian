# Find PyEval_EvalFrameEx empirically: spawn -> poll until unpack -> sample every thread's PC
# during the STARTUP script-execution burst (Python is hot then). The hottest address inside the
# unpacked code region (0x401000..0x2e71000) is the interpreter loop = our universal live hook.
import sys, time
try:
    import frida
except ImportError:
    print('run:  python -m pip install frida'); sys.exit(1)

EXE = r'D:\Game\RosOfflineReborn\ros-revival\client_full\app\ros.exe'
CWD = r'D:\Game\RosOfflineReborn\ros-revival\client_full\app'

JS = r'''
var HOOK = ptr('0x1560f10'); var EXPECT=[0x55,0x8b,0xec,0x53,0x56,0x57];
var counts = {}, started=false, samples=0;
function sample(){
  Process.enumerateThreads().forEach(function(t){
    try{
      var pc = t.context.pc; var v = pc.toUInt32();
      if (v>=0x401000 && v<0x2e71000){                 // unpacked engine/libpython region
        var page = (v & 0xfffff000)>>>0;
        counts[page] = (counts[page]||0)+1;
      }
    }catch(e){}
  });
  samples++;
}
function ready(){ try{ var b=new Uint8Array(HOOK.readByteArray(6)); for(var i=0;i<6;i++) if(b[i]!==EXPECT[i]) return false; return true; }catch(e){ return false; } }
var iv = setInterval(function(){
  if(!started){ if(ready()){ started=true; send('unpack detected; sampling startup...'); } return; }
  sample();
  if(samples>=400){                                    // ~400 * 8ms ~= 3.2s of the hot window
    clearInterval(iv);
    var arr = Object.keys(counts).map(function(k){ return [parseInt(k), counts[k]]; });
    arr.sort(function(a,b){ return b[1]-a[1]; });
    send('TOP CODE PAGES (hits, addr):');
    arr.slice(0,14).forEach(function(e){ send('  0x'+e[0].toString(16)+'  hits='+e[1]); });
  }
}, 8);
send('polling...');
'''

def on_msg(m, d): print('[f]', m.get('payload', m))
print('spawning ros.exe ...')
pid = frida.spawn([EXE], cwd=CWD)
session = frida.attach(pid)
script = session.create_script(JS)
script.on('message', on_msg)
script.load()
frida.resume(pid)
time.sleep(12)
print('done.')
