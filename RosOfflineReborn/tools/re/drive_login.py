# Drive ONE login and report the callback status (1=LOGGED_ON success, 2=failed).
import frida, time, json, base64, sys
try: session = frida.attach("ros.exe")
except Exception as e: print("attach failed:", e); sys.exit(1)
LOG=r'D:/Game/RosOfflineReborn/tools/servers/logs/DRIVE_STATUS.txt'
open(LOG,'w').close()
payload=r'''
import helpers.ConnectMonitor as C, traceback
LOG=r'D:/Game/RosOfflineReborn/tools/servers/logs/DRIVE_STATUS.txt'
def log(m):
    try:
        f=open(LOG,'a'); f.write(str(m)+'\n'); f.close()
    except: pass
CM=C.ConnectMonitor
if not getattr(CM,'_w2',False):
    _o=CM.connectLoginHostCallback
    def w(self,*a,**k):
        log('STATUS=%r' % (a,))
        try: return _o(self,*a,**k)
        except Exception: log('cberr '+traceback.format_exc())
    CM.connectLoginHostCallback=w; CM._w2=True
cm=CM.getInstance()
cm.setLoginHostInfo('RoSGuest','local','127.0.0.1','20013','0')
cm.connectLoginHost()
log('driven')
'''
runner="import base64\nexec(base64.b64decode(%s))\n"%json.dumps(base64.b64encode(payload.encode()).decode())
JS="""
var base=Process.enumerateModules()[0].base;
var EVAL=base.add(0xec52b0),PyRun=new NativeFunction(base.add(0xeab280),'int',['pointer','pointer'],'mscdecl');
var RUNNER=%s,fired=false,inP=false;
Interceptor.attach(EVAL,{onEnter:function(){ if(fired||inP)return; fired=true;inP=true;
  try{PyRun(Memory.allocUtf8String(RUNNER),ptr(0));}catch(e){} inP=false; }});
"""%json.dumps(runner)
sc=session.create_script(JS); sc.load(); time.sleep(6); session.detach()
print("driven; status log:")
try: print(open(LOG).read())
except: print("(no log)")
