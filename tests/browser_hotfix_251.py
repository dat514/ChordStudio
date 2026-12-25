"""Fixture-backed browser acceptance for the new model selection help."""
import json,base64
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app'/'web'
html=BeautifulSoup((root/'index.html').read_text(),'html.parser')
for s in html.find_all('script',src=True):
 s.string=(root/s['src'].split('?')[0]).read_text().replace('</script','<\\/script');del s['src']
for link in html.find_all('link',rel='stylesheet'):
 css=html.new_tag('style');css.string=(root/link['href'].split('?')[0]).read_text();link.replace_with(css)
for img in html.find_all('img',src=True):
 f=root/img['src'].split('?')[0]
 if f.is_file() and f.suffix in ('.svg','.png'):img['src']='data:'+('image/svg+xml' if f.suffix=='.svg' else 'image/png')+';base64,'+base64.b64encode(f.read_bytes()).decode()
cap={'btc':True,'basic-pitch':True,'crepe':False,'devices':{'btc':['cpu']},'installation':{'btc':{'state':'ready','files':True,'complete':True},'basic-pitch':{'state':'ready','files':True,'complete':True},'crepe':{'state':'partial','files':True,'complete':False}}}
fixture={'library':[],'capabilities':cap,'desktop/status':{'version':'2.5.1','channel':'test','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/model-usage':{'totalBytes':0,'models':{},'tools':{},'complete':True},'desktop/preferences':{}}
s=html.new_tag('script');s.string='window.fixtures='+json.dumps(fixture)+'; window.fetch=async(u)=>new Response(JSON.stringify(fixtures[String(u).split("/api/").pop()]||{}),{headers:{"Content-Type":"application/json"}});';html.head.insert(0,s)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'],headless=True);page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(str(html));page.wait_for_timeout(200)
 page.locator('#navSound').click();page.wait_for_function('document.querySelector("#soundModelHint").textContent.includes("Basic Pitch")');page.locator('#pitchModelSummary').click();assert page.locator('.pitchModelCard').count()==4
 page.locator('#soundMode').select_option('mono');assert 'CREPE full' in page.locator('#pitchModelRecommendation').inner_text();assert page.locator('#soundInstall').is_visible();assert page.locator('.pitchModelCard').count()==2
 page.locator('#soundMode').select_option('poly');assert 'Basic Pitch' in page.locator('#pitchModelRecommendation').inner_text();assert not page.locator('#soundInstall').is_visible()
 page.locator('#soundQuality').select_option('dsp');assert 'Harmonic Dictionary' in page.locator('#pitchModelRecommendation').inner_text();assert not page.locator('#soundInstall').is_visible()
 page.evaluate('()=>changeLanguage("en",false)');assert 'Model guide' in page.locator('#pitchModelSummary').inner_text();assert 'Polyphonic fallback' in page.locator('#pitchModelCards').inner_text()
 page.locator('#soundMode').select_option('auto');page.locator('#soundQuality').select_option('ai');page.evaluate('()=>changeLanguage("vi",false)');page.evaluate('()=>applyTheme("dark")');page.wait_for_timeout(250);page.screenshot(path='/mnt/data/ChordStudio_v2.5.1_model_guide.png')
 page.locator('#desktopSettings').click();page.locator('[data-settings-tab=engine]').click();page.wait_for_selector('.modelGuideTier');assert page.locator('.modelGuideTier').count()==7;assert page.locator('.engineRow [data-maint="install:basic-pitch"]').count()==0;assert page.locator('.engineRow [data-maint="install:crepe"]').count()==1
 for w in [1440,1024,390]:
  page.set_viewport_size({'width':w,'height':900});page.wait_for_timeout(100);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
 page.locator('#closeManage').click();assert not errors,errors;print('PASS model descriptions, mono/poly/DSP recommendations, verified/install button state, bilingual render, mobile widths');b.close()
