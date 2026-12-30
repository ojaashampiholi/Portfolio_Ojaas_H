"""Cold-cache local Chromium comparison, not field Core Web Vitals or ranking evidence."""
import argparse, pathlib, tempfile, functools, http.server, threading, json, statistics, os
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--before',required=True,type=pathlib.Path);p.add_argument('--after',required=True,type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path);a=p.parse_args()
routes=['','about/','writing/archive/','blog/','blog/varierr-judge-disagreement/']
widths=[(1440,900),(390,844)]
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
data=[]
with tempfile.TemporaryDirectory() as d,sync_playwright() as pw:
 root=pathlib.Path(d)
 for version,folder in [('before',a.before),('after',a.after)]:
  (root/version).mkdir();(root/version/'Portfolio_Ojaas_H').symlink_to(folder.resolve(),target_is_directory=True)
 servers={version:http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/version))) for version in ('before','after')}
 for server in servers.values():threading.Thread(target=server.serve_forever,daemon=True).start()
 browser=pw.chromium.launch(executable_path=os.getenv('PLAYWRIGHT_CHROMIUM_EXECUTABLE'))
 try:
  for w,h in widths:
   for route in routes:
    for rep in range(3):
     for version in (['before','after'] if rep%2==0 else ['after','before']):
      ctx=browser.new_context(viewport={'width':w,'height':h},reduced_motion='reduce')
      page=ctx.new_page();cdp=ctx.new_cdp_session(page)
      cdp.send('Network.enable');cdp.send('Network.setCacheDisabled',{'cacheDisabled':True})
      cdp.send('Network.emulateNetworkConditions',{'offline':False,'latency':100,'downloadThroughput':200000,'uploadThroughput':100000})
      page.add_init_script("""window.__metrics={lcp:0,cls:0};new PerformanceObserver(l=>{for(const e of l.getEntries())window.__metrics.lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__metrics.cls+=e.value}).observe({type:'layout-shift',buffered:true});""")
      response=page.goto(f'http://127.0.0.1:{servers[version].server_port}/Portfolio_Ojaas_H/{route}',wait_until='load');assert response.ok
      page.evaluate('document.fonts.ready');page.wait_for_timeout(350)
      m=page.evaluate("""()=>({ ...window.__metrics, fcp:performance.getEntriesByName('first-contentful-paint')[0]?.startTime, load:performance.getEntriesByType('navigation')[0].loadEventEnd, bytes:[...performance.getEntriesByType('resource'),...performance.getEntriesByType('navigation')].reduce((s,e)=>s+e.transferSize,0), requests:performance.getEntriesByType('resource').length, fonts:performance.getEntriesByType('resource').filter(e=>e.name.endsWith('.woff2')).map(e=>e.name.split('/').pop())})""")
      assert m['lcp']>0 and m['fcp']>0,(route,m)
      data.append({'route':route,'viewport':w,'run':rep+1,'version':version,**m})
      print(w,route,rep,version,round(m['lcp']),m['bytes'],flush=True)
      ctx.close()
 finally:
  browser.close()
  for server in servers.values():server.shutdown();server.server_close()
groups=[]
for w,_ in widths:
 for route in routes:
  result={'route':route,'viewport':w}
  for version in ['before','after']:
   subset=[x for x in data if x['route']==route and x['viewport']==w and x['version']==version]
   result[version]={k:statistics.median(x[k] for x in subset) for k in ['lcp','cls','fcp','load','bytes','requests']}
  groups.append(result)
a.output.write_text(json.dumps({'conditions':'Chromium cold cache, local HTTP, 100ms latency, 200kB/s download, 100kB/s upload, three alternating repetitions, lab only','summary':groups,'raw':data},indent=2))
