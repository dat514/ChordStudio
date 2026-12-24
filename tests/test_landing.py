"""Render the static landing page with inlined assets and a simulated release API.
Uses set_content to work in browser sandboxes that prohibit local navigation.
"""
from pathlib import Path
import os, shutil, base64, json, re
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'

def html(offline=False,preferences=None,filename='index.html'):
    assets={}
    for p in (DOCS/'assets').iterdir():
        mime='image/svg+xml' if p.suffix=='.svg' else 'image/webp'
        assets['assets/'+p.name]='data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()
    s=(DOCS/filename).read_text();s=s.replace('<link rel="stylesheet" href="site.css">','<style>'+(DOCS/'site.css').read_text()+'</style>').replace('<script src="site.js" defer></script>','')
    s=re.sub(r'(?<=src=")assets/[^\"]+',lambda m:assets[m[0]],s)
    release={'tag_name':'v2.3.3','html_url':'https://github.com/dat514/ChordStudio/releases/tag/v2.3.3','assets':[{'name':'ChordStudio_2_3_3.exe','size':6040000,'browser_download_url':'https://github.com/dat514/ChordStudio/releases/download/v2.3.3/ChordStudio_2_3_3.exe'}]}
    shim='<script>const DATA_ASSETS='+json.dumps(assets)+';const backing='+json.dumps(preferences or {})+';Object.defineProperty(window,"localStorage",{value:{getItem:k=>backing[k]??null,setItem:(k,v)=>backing[k]=String(v)}});window.fetch=async()=>'+('Promise.reject(new Error("offline"))' if offline else 'new Response(JSON.stringify('+json.dumps(release)+'),{headers:{"Content-Type":"application/json"}})')+';</script>'
    js=(DOCS/'site.js').read_text().replace("const src='assets/'+(theme", "const src=DATA_ASSETS['assets/'+(theme").replace("v.vi:v.dark);if($('preview')", "v.vi:v.dark)];if($('preview')").replace("$('sound-preview').src='assets/sound-'+theme+'.webp'", "$('sound-preview').src=DATA_ASSETS['assets/sound-'+theme+'.webp']")
    return s.replace('</body>',shim+'<script>'+js+'</script></body>')

def main():
    output=Path(os.environ.get('CHORDSTUDIO_TEST_OUTPUT',str(ROOT/'test-output')));output.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
        page=b.new_page(viewport={'width':1440,'height':1000},locale='en-US',reduced_motion='reduce');errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_content(html());page.wait_for_function("document.querySelector('#release-version').textContent==='v2.3.3'")
        assert page.locator('.download-link').first.get_attribute('href').endswith('ChordStudio_2_3_3.exe')
        page.wait_for_function("document.querySelector('#preview').complete && document.querySelector('#preview').naturalWidth>0")
        page.screenshot(path=str(output/'landing-dark.png'),full_page=True);page.screenshot(path=str(output/'landing-hero.png'))
        assert 'Free Chord Detector' in page.title();assert 'Chordify alternative' in page.locator('#faq').inner_text();assert page.locator('#guide article').count()==3
        page.locator('[data-lang=vi]').click();assert 'Dò hợp âm' in page.locator('.lead').inner_text();assert page.locator('html').get_attribute('lang')=='vi';assert 'Phần mềm dò hợp âm' in page.title();assert 'tool dò hợp âm' in page.locator('#faq').inner_text();assert 'app dò hợp âm' in page.locator('#faq').inner_text();assert page.locator('#faq article').count()==4
        page.locator('#theme').click();assert page.locator('html').get_attribute('data-theme')=='light';page.wait_for_function("document.querySelector('#preview').complete && document.querySelector('#preview').naturalWidth>0")
        page.screenshot(path=str(output/'landing-light-vi.png'),full_page=True)
        for name in ['catalog','tools','sound','settings','analysis']:
            page.locator(f'[data-preview={name}]').click();page.wait_for_function("document.querySelector('#preview').complete && document.querySelector('#preview').naturalWidth>0")
            assert page.locator(f'[data-preview={name}]').get_attribute('aria-pressed')=='true'
        preferences=page.evaluate('backing');assert preferences=={'cs-site-language':'vi','cs-site-theme':'light'}
        for w in (375,768,1024,1920):
            page.set_viewport_size({'width':w,'height':850});page.wait_for_timeout(100);assert page.evaluate('document.documentElement.scrollWidth')<=w+1,w
            if w==375:page.screenshot(path=str(output/'landing-mobile.png'),full_page=True)
        fresh=b.new_page();fresh.set_content(html(offline=True,preferences=preferences));assert fresh.locator('html').get_attribute('lang')=='en';assert fresh.locator('html').get_attribute('data-theme')=='light';assert fresh.locator('.download-link').first.get_attribute('href').endswith('/latest/download/ChordStudio.exe')
        vi=b.new_page(locale='vi-VN');vi.set_content(html(filename='vi.html'));assert vi.locator('html').get_attribute('lang')=='vi';assert 'Dò hợp âm' in vi.locator('.lead').inner_text();assert not errors,errors;b.close();print('PASS landing: EN/VI, theme, previews, latest asset, offline fallback, persistence, responsive widths')
if __name__=='__main__':main()
