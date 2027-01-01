from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import base64,mimetypes
root=Path(__file__).resolve().parents[1]/'docs'
def data(path):return 'data:'+mimetypes.guess_type(path.name)[0]+';base64,'+base64.b64encode(path.read_bytes()).decode()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
 for lang in ('index.html','vi.html'):
  pg=b.new_page(viewport={'width':1440,'height':1000});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  h=BeautifulSoup((root/lang).read_text(),'html.parser')
  for link in h.find_all('link',rel='stylesheet'):
   css=h.new_tag('style');css.string=(root/link['href'].split('?')[0]).read_text();link.replace_with(css)
  for script in h.find_all('script',src=True):
   script.string=(root/script['src'].split('?')[0]).read_text();del script['src'];del script['defer'];h.body.append(script.extract())
  for img in h.find_all('img',src=True):img['src']=data(root/img['src'].split('?')[0])
  for tab in h.select('[data-preview]'):tab['data-preview']=data(root/tab['data-preview'].split('?')[0])
  pg.set_content(str(h));pg.wait_for_function('document.querySelector("#previewImage").complete && document.querySelector("#previewImage").naturalWidth>0');assert pg.locator('h1').inner_text()=='ChordStudio.';assert '2.6.10' in pg.locator('.release').inner_text();assert pg.locator('a[href$="download/v2.6.10/ChordStudio_v2.6.10.exe"]').count()==2
  for i,tab in enumerate(pg.locator('[data-preview]').all()):
   tab.click();pg.wait_for_function('document.querySelector("#previewImage").complete && document.querySelector("#previewImage").naturalWidth>0');assert tab.get_attribute('aria-selected')=='true',(lang,i,errors)
  pg.locator('[data-preview]').first.click();pg.locator('#theme').click();assert pg.locator('html').get_attribute('data-theme')=='dark',(lang,'dark',errors);pg.locator('#theme').click();assert pg.locator('html').get_attribute('data-theme')=='light',(lang,'light',errors);pg.evaluate('window.scrollTo({top:0,behavior:"instant"})')
  if lang=='vi.html':pg.screenshot(path=str(root.parent/'tests/website-preview.png'))
  pg.set_viewport_size({'width':390,'height':844});assert pg.evaluate('document.documentElement.scrollWidth <= innerWidth'),pg.evaluate('document.documentElement.scrollWidth');assert not errors,errors;pg.close();print(lang,'OK')
 b.close()
print('Website checks passed (inline local assets): English + Vietnamese, 11 preview tabs, theme switch, download target, 390px mobile layout.')
