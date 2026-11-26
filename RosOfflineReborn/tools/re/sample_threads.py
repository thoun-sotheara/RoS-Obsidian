# Sample every thread's PC while the client sits at the version-error screen.
# Reveals whether Python runs while stuck and which code region is hot (=> our hook target).
import sys, time
import frida
session = frida.attach('ros.exe')
JS = '''
var counts = {};
function sample(){
  Process.enumerateThreads().forEach(function(t){
    try {
      var pc = t.context.pc;
      var page = pc.and(ptr('0xfffff000')).toString();
      counts[page] = (counts[page]||0)+1;
    } catch(e){}
  });
}
var iv = setInterval(sample, 25);
setTimeout(function(){
  clearInterval(iv);
  var arr = Object.keys(counts).map(function(k){ return [k, counts[k]]; });
  arr.sort(function(a,b){ return b[1]-a[1]; });
  send('THREADS=' + Process.enumerateThreads().length);
  send('TOP PC PAGES:');
  arr.slice(0,18).forEach(function(e){ send('  ' + e[0] + '  hits=' + e[1]); });
}, 6000);
'''
script = session.create_script(JS)
script.on('message', lambda m, d: print('[f]', m.get('payload', m)))
script.load()
time.sleep(8)
print('done.')
