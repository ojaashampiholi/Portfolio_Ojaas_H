"""Check revised About layout, keyboard navigation, and retained content at four widths."""
import pathlib, tempfile, functools, http.server, threading, json, argparse, os
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--source',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
results=[]
with tempfile.TemporaryDirectory() as d,sync_playwright() as pw:
 (pathlib.Path(d)/'Portfolio_Ojaas_H').symlink_to(a.source.resolve(),target_is_directory=True)
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=d));threading.Thread(target=server.serve_forever,daemon=True).start()
 base=f'http://127.0.0.1:{server.server_port}/Portfolio_Ojaas_H/'
 b=pw.chromium.launch(executable_path=os.getenv('PLAYWRIGHT_CHROMIUM_EXECUTABLE'))
 try:
  for w,h in [(1920,1080),(1440,900),(390,844),(320,700)]:
   page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
   page.goto(base+'about/',wait_until='load');page.evaluate('document.fonts.ready')
   assert page.locator('.about-values article').count()==3 and page.locator('.journey-stages li').count()==4 and page.locator('.about-interests article').count()==2
   assert page.locator('.contact-purposes li').count()==6 and page.locator('.speaking-topics li').count()==2
   assert page.locator('.about-links a').count()==6
   assert all(link.bounding_box()['height']>=44 for link in page.locator('.about-links a').all())
   boxes=page.locator('.about-values article').evaluate_all('els=>els.map(el=>{const r=el.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height}})')
   journey=page.locator('.journey-stages li').evaluate_all('els=>els.map(el=>{const r=el.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height}})')
   if w>=1440:
    assert len({round(x['y']) for x in boxes})==1 and len({round(x['y']) for x in journey})==1
    assert boxes[-1]['x']+boxes[-1]['w']-boxes[0]['x']>=w*.8
    assert max(x['h'] for x in boxes)-min(x['h'] for x in boxes)<=1
   else: assert len({round(x['y']) for x in boxes})==3
   page.keyboard.press('Tab');assert page.evaluate('document.activeElement.getAttribute("href")')=='#main'
   page.keyboard.press('Enter');assert page.evaluate('document.activeElement.id')=='main'
   for anchor in ['what-drives-me','journey','outside-work','speaking-title','contact-title']:
    page.locator(f'.about-links a[href="#{anchor}"]').click();assert page.url.endswith('#'+anchor)
    assert page.locator('#'+anchor).is_visible()
   page.goto(base+'about/',wait_until='load');page.screenshot(path=str(a.output/f'about-{w}-full.png'),full_page=True)
   page.locator('.speaking-detail').scroll_into_view_if_needed();page.screenshot(path=str(a.output/f'about-{w}-speaking.png'))
   assert page.evaluate('document.documentElement.scrollWidth')<=w
   results.append({'width':w,'principles':boxes,'journey':journey,'contact':6,'keyboard_skip':True,'anchors':5})
   page.close()
 finally:b.close();server.shutdown();server.server_close()
(a.output/'about-checks.json').write_text(json.dumps(results,indent=2));print('PASS',len(results),'About layout and keyboard checks')
