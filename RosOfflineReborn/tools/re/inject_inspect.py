# Live inspector: inside the running client (GIL held in an import hook) we resolve patch modules
# via PyImport_AddModule and walk their dicts by reading the live Python heap directly (no compile).
# Dumps every name in patch / patch.Headcode + verifyHotfixCode's code tuples to INJECT_DUMP.txt.
import sys, time
try:
    import frida
except ImportError:
    print('run:  python -m pip install frida'); sys.exit(1)

EXE = r'D:\Game\RosOfflineReborn\ros-revival\client_full\app\ros.exe'
CWD = r'D:\Game\RosOfflineReborn\ros-revival\client_full\app'

JS = r'''
var HOOK = ptr('0x1560f10');                 // PyImport_AddModule
var EXPECT = [0x55,0x8b,0xec,0x53,0x56,0x57];
var AddMod = null, installed=false, done=false, n=0;

function u32(p){ return ptr(p).readU32(); }
function cstr(p){ try{ return ptr(p).readUtf8String(); }catch(e){ return '?'; } }
function tname(obj){ try{ var t=u32(obj+4); return cstr(u32(t+0xc)); }catch(e){ return '?'; } }
function isstr(obj){ var t=tname(obj); return t==='str'||t==='string'; }
function pybytes(p){           // PyStringObject -> JS string (escaped)
  try{ var len=u32(p+8); if(len<0||len>200000) return null;
       var u=new Uint8Array(ptr(p+0x14).readByteArray(len)); var s='';
       for(var i=0;i<u.length;i++){ var c=u[i]; s+=(c>=32&&c<127)?String.fromCharCode(c):('\\x'+('0'+c.toString(16)).slice(-2)); }
       return s; }catch(e){ return null; }
}
function tupleStrs(t){          // PyTupleObject -> array of repr-ish items
  var out=[];
  try{ var sz=u32(t+8); if(sz<0||sz>4000) return out;
    for(var i=0;i<sz;i++){ var it=u32(t+0xc+4*i); if(!it){out.push('None');continue;}
      var tn=tname(it);
      if(tn==='str'||tn==='string') out.push("'"+pybytes(it)+"'");
      else if(tn==='int') out.push(''+u32(it+8));
      else if(tn==='tuple') out.push('('+tupleStrs(it).join(',')+')');
      else if(tn==='code'){ out.push('<code '+(pybytes(u32(it+0x3c))||'?')+'>'); }
      else out.push('<'+tn+'>'); }
  }catch(e){}
  return out;
}
function dumpCode(co, label){
  var lines=['  -- code '+label+' --'];
  for(var off=8; off<0x4c; off+=4){
    var v; try{ v=u32(co+off); }catch(e){ continue; }
    if(!v) continue;
    var tn=tname(v);
    if(tn==='tuple'){ var s=tupleStrs(v); if(s.length) lines.push('    +0x'+off.toString(16)+' tuple['+s.length+']: '+s.join(', ').slice(0,1200)); }
    else if(tn==='str'||tn==='string'){ var b=pybytes(v); if(b && b.length>6) lines.push('    +0x'+off.toString(16)+' str: '+b.slice(0,200)); }
  }
  return lines.join('\n');
}
function walkModule(name){
  var lines=['','#### MODULE '+name+' ####'];
  var mod; try{ mod=AddMod(Memory.allocUtf8String(name)); }catch(e){ lines.push('  AddMod err '+e); return lines.join('\n'); }
  if(mod.isNull()){ lines.push('  (null module)'); return lines.join('\n'); }
  var modp=mod.toInt32()>>>0;
  lines.push('  module ptr=0x'+modp.toString(16)+' type='+tname(modp));
  var d=u32(modp+8);
  if(tname(d)!=='dict'){ lines.push('  md_dict@+8 not a dict (got '+tname(d)+')'); return lines.join('\n'); }
  var mask=u32(d+0x10), tbl=u32(d+0x14);
  for(var i=0;i<=mask && i<20000;i++){
    var e=tbl+i*12; var k,v; try{ k=u32(e+4); v=u32(e+8); }catch(ex){ continue; }
    if(!k||!v||!isstr(k)) continue;
    var kn=pybytes(k); var vt=tname(v);
    var extra='';
    if(vt==='str'||vt==='string') extra=' = "'+(pybytes(v)||'').slice(0,160)+'"';
    else if(vt==='int') extra=' = '+u32(v+8);
    lines.push('  '+kn+' : '+vt+extra);
    if(vt==='function'){ var co=u32(v+8); if(tname(co)==='code') lines.push(dumpCode(co, kn)); }
  }
  return lines.join('\n');
}
function install(){
  if(installed) return;
  try{ var b=new Uint8Array(HOOK.readByteArray(6)); for(var i=0;i<6;i++) if(b[i]!==EXPECT[i]) return; }catch(e){ return; }
  installed=true;
  AddMod=new NativeFunction(HOOK,'pointer',['pointer'],'mscdecl');
  Interceptor.attach(HOOK,{ onEnter:function(args){
    if(done) return;
    var nm=''; try{ nm=args[0].readUtf8String(); }catch(e){}
    if(nm && nm.indexOf('urllib2')>=0){
      done=true;
      var report=[];
      ['patch','patch.Headcode','patch.utils','patch.config','patch.tags'].forEach(function(m){
        report.push(walkModule(m)); });
      send({dump: report.join('\n')});
    }
  }});
  send('HOOK INSTALLED');
}
setInterval(install, 6);
send('polling for unpack...');
'''

dump_holder = {}
def on_msg(m, data):
    p = m.get('payload', m)
    if isinstance(p, dict) and 'dump' in p:
        open(r'D:\Game\RosOfflineReborn\ros-revival\INJECT_DUMP.txt', 'w', encoding='latin1').write(p['dump'])
        print('[+] inspection report written to INJECT_DUMP.txt')
    else:
        print('[f]', p)

print('spawning ros.exe ...')
pid = frida.spawn([EXE], cwd=CWD)
session = frida.attach(pid)
script = session.create_script(JS)
script.on('message', on_msg)
script.load()
frida.resume(pid)
print('resumed; inspecting at urllib2 import ...')
time.sleep(28)
print('done.')
