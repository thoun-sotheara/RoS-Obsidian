# Enumerate the engine's Python-exposed modules for the patch->login transition hook and any
# "enter game / show login / server list" entry points we could call directly to reach server-select.
import sys, time
import frida

EXE = r'D:\Game\RosOfflineReborn\ros-revival\client_full\app\ros.exe'
CWD = r'D:\Game\RosOfflineReborn\ros-revival\client_full\app'

JS = r'''
var HOOK = ptr('0x1560f10'); var EXPECT=[0x55,0x8b,0xec,0x53,0x56,0x57];
var AddMod=null, installed=false, done=false;
function u32(p){ return ptr(p).readU32(); }
function cstr(p){ try{ return ptr(p).readUtf8String(); }catch(e){ return '?'; } }
function tname(o){ try{ return cstr(u32(u32(o+4)+0xc)); }catch(e){ return '?'; } }
function isstr(o){ var t=tname(o); return t==='str'||t==='string'; }
function pyb(p){ try{ var n=u32(p+8); if(n<0||n>100000) return null; var u=new Uint8Array(ptr(p+0x14).readByteArray(n)); var s=''; for(var i=0;i<u.length;i++){var c=u[i]; s+=(c>=32&&c<127)?String.fromCharCode(c):'.';} return s; }catch(e){ return null; } }
function walk(name, kw){
  var L=['#### '+name+' ####'];
  var mod; try{ mod=AddMod(Memory.allocUtf8String(name)); }catch(e){ L.push(' err '+e); return L.join('\n'); }
  if(mod.isNull()){ L.push(' (null)'); return L.join('\n'); }
  var m=mod.toInt32()>>>0; var d=u32(m+8);
  if(tname(d)!=='dict'){ L.push(' md_dict not dict ('+tname(d)+')'); return L.join('\n'); }
  var mask=u32(d+0x10), tbl=u32(d+0x14), hits=[];
  for(var i=0;i<=mask && i<40000;i++){
    var e=tbl+i*12, k,v; try{k=u32(e+4);v=u32(e+8);}catch(ex){continue;}
    if(!k||!v||!isstr(k)) continue;
    var kn=pyb(k); if(!kn) continue;
    var vt=tname(v);
    if(vt==='function'||vt==='builtin_function_or_method'||vt==='method_descriptor'||vt==='instancemethod'){
      var kl=kn.toLowerCase();
      for(var w=0; w<kw.length; w++){ if(kl.indexOf(kw[w])>=0){ hits.push(kn+' ['+vt+']'); break; } }
    }
  }
  hits.sort();
  L.push(' matches: '+(hits.length? hits.join(', ') : '(none)'));
  return L.join('\n');
}
function install(){
  if(installed) return;
  try{ var b=new Uint8Array(HOOK.readByteArray(6)); for(var i=0;i<6;i++) if(b[i]!==EXPECT[i]) return; }catch(e){ return; }
  installed=true; AddMod=new NativeFunction(HOOK,'pointer',['pointer'],'mscdecl');
  Interceptor.attach(HOOK,{ onEnter:function(args){
    if(done) return; var nm=''; try{nm=args[0].readUtf8String();}catch(e){}
    if(nm && nm.indexOf('urllib2')>=0){
      done=true;
      var kw=['login','server','enter','proceed','patch','menu','lobby','select','gate','start','complete','finish','next','goto','show','load','launch','scene','stage','update','version'];
      var mods=['BigWorld','game3d','render','GUI','gui','client','Game','game','main','init','app','engine'];
      var out=[];
      mods.forEach(function(mm){ out.push(walk(mm, kw)); });
      send({dump: out.join('\n\n')});
    }
  }});
  send('HOOK INSTALLED');
}
setInterval(install, 6);
send('polling...');
'''

def on_msg(m, d):
    p = m.get('payload', m)
    if isinstance(p, dict) and 'dump' in p:
        open(r'D:\Game\RosOfflineReborn\ros-revival\INJECT_DUMP2.txt','w',encoding='latin1').write(p['dump'])
        print('[+] written INJECT_DUMP2.txt')
    else:
        print('[f]', p)

print('spawning ...')
pid = frida.spawn([EXE], cwd=CWD)
session = frida.attach(pid)
script = session.create_script(JS)
script.on('message', on_msg)
script.load(); frida.resume(pid)
time.sleep(26); print('done.')
