import functools,threading,http.server,os,json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app'/'web'
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)));threading.Thread(target=srv.serve_forever,daemon=True).start()
cap={'btc':True,'chordnet':False,'local':True,'qm':True,'devices':{'btc':['cpu']},'installation':{'chordnet':{'state':'missing','files':False,'complete':False},'btc':{'state':'ready','files':True,'complete':True},'vamp':{'state':'ready','files':True,'complete':True}}}
usage={'totalBytes':1550000000,'tools':{'vamp':{'bytes':50000000,'complete':True,'parts':{}}},'complete':True,'models':{'btc':{'bytes':1200000000,'complete':True},'chordnet':{'bytes':300000000,'complete':True}},'retiredUltra':{'present':True,'bytes':750000000,'complete':True,'path':'D:/Models/ultra','deletionAllowed':True}}
errors=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':900});page.set_default_timeout(7000);page.on('pageerror',lambda e:errors.append(str(e)))
 def mock(r):
  path=r.request.url.split('/api/',1)[-1]
  v={'library':[],'capabilities':cap,'desktop/model-usage':usage,'desktop/status':{'version':'2.6.4','channel':'stable','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/preferences':{},'desktop/release':{'state':'ok','current':'2.6.4','latest':'2.4.0','channel':'stable','relation':'older','available':False},'cover/find':{'state':'done','cover':False},'storage/media':{'total':0}}.get(path,{})
  r.fulfill(json=v)
 def route(r):
  from urllib.parse import urlparse
  import mimetypes
  path=urlparse(r.request.url).path
  if path.startswith('/api/'):return mock(r)
  f=root/(path.lstrip('/') or 'index.html')
  if f.is_file():r.fulfill(status=200,body=f.read_bytes(),content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream')
  else:r.fulfill(status=404,body='')
 page.route("**/*",route)
 page.goto('http://127.0.0.1:8765/')
 page.wait_for_timeout(550)
 for theme in ['dark','light']:
  page.evaluate('theme=>applyTheme(theme)',theme)
  page.evaluate("openSettings()")
  page.wait_for_timeout(360)
  rounded=page.locator('#settings :is(.presetBox,.engineGuide,.rhythmGuide,.engineAvailability,.syncCalibration)').evaluate_all("items=>items.map(n=>parseFloat(getComputedStyle(n).borderRadius))")
  assert len(rounded)>=6 and min(rounded)>=16, rounded
  colors=page.evaluate("""()=>['#settings','#grid','.rightRail','#youtubeDialog','#manageDialog .manageBody'].map(s=>getComputedStyle(document.querySelector(s),'::-webkit-scrollbar-thumb').backgroundColor)""")
  print(theme,rounded,colors)
  assert set(colors) <= ({'rgb(205, 153, 94)','rgb(241, 180, 108)'} if theme=='dark' else {'rgb(173, 116, 55)','rgb(133, 80, 26)'})
  page.mouse.click(4,4)
  page.wait_for_selector('#settings',state='hidden')
  page.click('#desktopSettings')
  page.wait_for_selector('#manageDialog[open]')
  page.wait_for_timeout(320)
  page.evaluate('engineButtons('+json.dumps(cap)+')')
  styles=page.evaluate('''()=>['#capoValue','#simplify','#notation','#instrument','[data-maint="fix:btc"]'].map(s=>{
    let n=document.querySelector(s);if(s==='#capoValue')n=n.parentNode;
    const c=getComputedStyle(n);return [c.backgroundColor,c.boxShadow]
  })''')
  print(theme,styles)
  assert all(s==styles[0] for s in styles)
  page.mouse.click(4,4)
  page.wait_for_selector('#manageDialog',state='hidden')
  page.click('#youtubeOpen')
  page.wait_for_timeout(260)
  page.click('#youtubeQuery')
  assert page.locator('#youtubeDialog').is_visible()
  page.mouse.down();page.mouse.move(4,4,steps=4);page.mouse.up()
  assert page.locator('#youtubeDialog').is_visible()
  page.mouse.click(4,4)
  page.wait_for_selector('#youtubeDialog',state='hidden')
  page.evaluate("()=>{window.confirmResult='pending';askDialog('Test').then(r=>window.confirmResult=r)}")
  page.wait_for_timeout(250)
  page.mouse.click(4,4)
  page.wait_for_function("window.confirmResult===null")
  page.wait_for_timeout(220)
 page.evaluate("()=>document.querySelector('#taskPrompt').showModal()")
 page.wait_for_timeout(260)
 page.mouse.click(4,4)
 assert page.locator('#taskPrompt[open]').count()==1
 assert not errors,errors
 print('Backdrop, drag, confirmation, task prompt and matching styles passed')
 browser.close()
srv.shutdown()
