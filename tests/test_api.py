"""HTTP integration tests without a browser."""
import sys,tempfile,subprocess,os,time,urllib.request,urllib.parse,json,unittest
from pathlib import Path
from test_engine import synth
ROOT=Path(__file__).resolve().parents[1]
class ApiTests(unittest.TestCase):
 def test_workflow(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);p=d/'fixture.wav';synth(p)
   env={**os.environ,'CHORDSTUDIO_DATA':str(d/'library'),'OPENBLAS_NUM_THREADS':'2'}
   server=subprocess.Popen([sys.executable,str(ROOT/'server.py'),'--port','8767','--no-browser'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   base='http://127.0.0.1:8767'
   def get(path):return urllib.request.urlopen(base+path,timeout=10)
   def post(path,body,headers=None):
    h={'X-ChordStudio':'1',**(headers or {})}
    if isinstance(body,dict):body=json.dumps(body).encode();h['Content-Type']='application/json'
    return urllib.request.urlopen(urllib.request.Request(base+path,data=body,headers=h,method='POST'),timeout=20)
   try:
    for _ in range(100):
     try: get('/api/library');break
     except Exception:time.sleep(.1)
    self.assertIn(b'ChordStudio',get('/').read());self.assertIn(b'function upload',get('/app.js').read())
    r=json.load(post('/api/upload',p.read_bytes(),{'X-Filename':'fixture.wav','X-Options':urllib.parse.quote(json.dumps({'detail':'triads'}))}));sid=r['songId']
    for _ in range(160):
     j=json.load(get('/api/jobs/'+r['jobId']))
     if j['state'] in ('done','error'):break
     time.sleep(.25)
    self.assertEqual(j['state'],'done',j);a=json.load(get('/api/song/'+sid));self.assertLess(abs(a['analysis']['bpm']-120),2);self.assertEqual(len(a['analysis']['cells']),32)
    self.assertEqual(len(json.load(get('/api/library'))),1)
    rr=urllib.request.urlopen(urllib.request.Request(base+'/api/media/'+sid,headers={'Range':'bytes=0-1023'}));self.assertEqual(rr.status,206);self.assertEqual(len(rr.read()),1024)
    self.assertTrue(json.load(post('/api/edit',{'songId':sid,'edits':{'0':'Dm7'}}))['ok']);self.assertEqual(json.load(get('/api/song/'+sid))['edits']['0'],'Dm7')
    mid=post('/api/export/midi',{'songId':sid,'edits':{'0':'Dm7'},'transpose':1,'bass':True,'quantize':True}).read();self.assertEqual(mid[:4],b'MThd');self.assertEqual(mid.count(b'MTrk'),3)
    try:
     post('/api/edit',{'songId':sid,'edits':{'0':'invalid'}});self.fail('Invalid chord accepted')
    except urllib.error.HTTPError as e:self.assertEqual(e.code,400)
    print('HTTP workflow passed: upload, analyze, save, library, audio range, edit, MIDI, validation')
   finally:server.terminate();server.wait(timeout=10)
if __name__=='__main__':unittest.main()
