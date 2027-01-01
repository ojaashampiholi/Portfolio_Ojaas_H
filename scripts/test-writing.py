import importlib.util
from datetime import datetime,timezone,timedelta
spec=importlib.util.spec_from_file_location('refresh','scripts/refresh-writing.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
now=datetime(2026,9,27,tzinfo=timezone.utc)
items=[{'title':'The Language AI Agents Speak','excerpt':'Communication between agents','tags':[],'source':'Medium','url':'https://ojaashampiholi.medium.com/example','published':(now-timedelta(days=2)).isoformat()}]
assert m.infer(items,now)[0]['label']=='AI agent communication protocol'
assert not m.infer([{**items[0],'published':(now-timedelta(days=91)).isoformat()}],now)
assert not m.infer([{**items[0],'published':(now+timedelta(days=1)).isoformat()}],now)
assert m.plain('<script>attack()</script><p>Visible &amp; safe</p>')=='Visible & safe'
try:m.clean_url('javascript:alert(1)');raise AssertionError('URL accepted')
except ValueError:pass
try:m.extract('Medium','<rss><channel/></rss>','https://medium.com/feed/@ojaashampiholi');raise AssertionError('Empty feed accepted')
except ValueError:pass
assert m.clean_url('https://ojaashampiholi.medium.com/post?source=rss#tracking')=='https://ojaashampiholi.medium.com/post'
print('PASS: 90-day boundary, future exclusion, evidence inference, HTML stripping, URL allowlist, tracking removal, malformed/empty feed handling.')

assert m.infer([{**items[0],'published':(now-timedelta(days=90)).isoformat()}],now)
assert not m.infer([{**items[0],'source':'Substack'}],now)
import json
post={'@type':'SocialMediaPosting','author':{'url':'https://www.linkedin.com/in/ojaashampiholi/'},'headline':'AI writes code','datePublished':now.isoformat(),'articleBody':'A short post','comment':[{'datePublished':'2099-01-01','text':'Ignore this'}]}
parsed=m.extract('LinkedIn','<script type="application/ld+json">'+json.dumps(post)+'</script>',m.LINKEDIN)
assert len(parsed)==1 and parsed[0]['published']==now.isoformat() and parsed[0]['excerpt']=='A short post'
print('PASS: inclusive 90-day boundary, professional/personal isolation, LinkedIn author and root metadata parsing.')
def post(source,title,days,url):
 return {'source':source,'title':title,'excerpt':'','tags':[],'url':url,'published':(now-timedelta(days=days)).isoformat()}
medium=[post('Medium','AI incident reporting framework',10,'https://ojaashampiholi.medium.com/a'),post('Medium','Engineering AI agents',40,'https://ojaashampiholi.medium.com/b'),post('Medium','Old forecasting notes',200,'https://ojaashampiholi.medium.com/c')]
chosen,window=m.choose(medium,'Medium',4,(180,365),now)
assert window==365 and [item['url'][-1] for item in chosen]==['a','b','c']
recent=[post('Medium','AI incident reporting framework',10,'https://ojaashampiholi.medium.com/a'),post('Medium','From APIs to actuators',20,'https://ojaashampiholi.medium.com/b'),post('Medium','The language AI agents speak',30,'https://ojaashampiholi.medium.com/c'),post('Medium','A newer systems note',50,'https://ojaashampiholi.medium.com/e'),post('Medium','Older notes',400,'https://ojaashampiholi.medium.com/d')]
chosen,window=m.choose(recent,'Medium',4,(180,365),now)
assert window==180 and len(chosen)==4 and chosen[0]['url'].endswith('a') and all(m.date(item['published'])>=now-timedelta(days=180) for item in chosen)
html='<a href="https://www.linkedin.com/posts/ojaashampiholi_ai-can-now-write-code-faster-than-humans-activity-7508529371763245056-naO2?utm_content=public_profile__posts"></a><a href="https://www.linkedin.com/posts/someoneelse_note-activity-1-aaaa"></a>'
assert m.author_posts(html)==['https://www.linkedin.com/posts/ojaashampiholi_ai-can-now-write-code-faster-than-humans-activity-7508529371763245056-naO2']
shown=m.select_display([],now)
assert shown['LinkedIn']['count']==4 and shown['Medium']['count']==4
stories=[post('Substack',f'Story {i}',i,'https://ojaashampiholi.substack.com/'+str(i)) for i in range(6)]
chosen,window=m.choose(stories,'Substack',4,None,now)
assert window is None and len(chosen)==4 and chosen[0]['title']=='Story 0'
print('PASS: LinkedIn and Medium use 180 days, then 365 days, to reach four posts. Other catalogs keep their own count.')

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.error import HTTPError

feed=dict(m.SOURCES)['Substack']
archive_post={'title':'A new <em>story</em>', 'subtitle':'Public summary',
              'canonical_url':'https://ojaashampiholi.substack.com/p/new?utm_source=archive',
              'post_date':'2026-09-25T09:00:00Z'}
archive=json.dumps([archive_post,{**archive_post,'canonical_url':'https://elsewhere.org/p/no'},
                    {**archive_post,'canonical_url':'/archive'},
                    {**archive_post,'post_date':'invalid'}])
archive_rows=m.substack_archive_entries(archive)
assert len(archive_rows)==1 and archive_rows[0]['title']=='A new story'
assert archive_rows[0]['url']=='https://ojaashampiholi.substack.com/p/new'
try:m.substack_archive_entries('<html>Service unavailable</html>');raise AssertionError('HTML parsed as archive')
except ValueError:pass

def denied(url):
 return HTTPError(url,403,'Forbidden',None,None)

rss='<rss><channel><item><title>RSS story</title><link>https://ojaashampiholi.substack.com/p/rss</link><pubDate>Fri, 25 Sep 2026 09:00:00 GMT</pubDate></item></channel></rss>'
with patch.object(m,'fetch',return_value=rss) as mocked:
 entries,error,via=m.fetch_substack(feed)
 assert via=='rss' and not error and entries[0]['title']=='RSS story'
 mocked.assert_called_once_with(feed)
with patch.object(m,'fetch',side_effect=[denied(feed),archive]) as mocked:
 entries,error,via=m.fetch_substack(feed)
 assert via=='archive' and not error and entries==archive_rows
 assert [c.args[0] for c in mocked.call_args_list]==[feed,m.SUBSTACK_ARCHIVE]
with patch.object(m,'fetch',side_effect=[denied(feed),'{broken']) as mocked:
 entries,error,via=m.fetch_substack(feed)
 assert via=='backup' and not entries and '403' in error and 'archive:' in error

existing={**archive_rows[0],'title':'Old title','url':archive_rows[0]['url']+'/'}
verified={'title':'Verified public story','excerpt':'','tags':[],'source':'Substack',
          'url':'https://ojaashampiholi.substack.com/p/verified','published':'2026-09-24'}
assert m.merge_substack([existing],[verified],archive_rows)==[archive_rows[0],verified]
assert len(m.merge_substack([existing],[verified],[]))==2

# Run the real refresh entry point with a denied feed and denied archive.
with TemporaryDirectory() as tmp:
 out=Path(tmp)/'public-writing.json'
 backup=Path(tmp)/'substack-backup.json'
 out.write_text(json.dumps({'entries':[existing], 'sources':[{'name':'Substack','lastSuccess':'2026-09-25T09:00:00Z'}]}))
 backup.write_text(json.dumps([verified]))
 with patch.multiple(m,OUT=out,SUBSTACK_BACKUP=backup,SOURCES=[('Substack',feed)]), \
      patch.object(m,'fetch',side_effect=[denied(feed),denied(m.SUBSTACK_ARCHIVE)]), redirect_stdout(StringIO()):
  m.main()
 d=json.loads(out.read_text())
 assert d['sources'][0]['status']=='cached' and d['sources'][0]['via']=='backup'
 assert d['sources'][0]['lastSuccess']=='2026-09-25T09:00:00Z'
 assert {e['title'] for e in d['shown']['Substack']['entries']}=={'Old title','Verified public story'}
print('PASS: Substack RSS-first, archive parsing and host/date filtering, deduplication, and cached-card recovery on dual failure.')

# Rolling technical metadata must not erase previously known public pieces.
old_medium=post('Medium','Old but useful',200,'https://ojaashampiholi.medium.com/old-aabbccddeeff')
old_linked=post('LinkedIn','Original',15,'https://www.linkedin.com/posts/ojaashampiholi_old-activity-7500000000000000000-key')
new_linked={**old_linked,'title':'Updated title','url':'https://www.linkedin.com/posts/ojaashampiholi_new-activity-7500000000000000000-key'}
old_linked['tags']=['ranking'];old_linked['excerpt']='Previously verified excerpt'
new_medium=post('Medium','Recent essay',1,'https://ojaashampiholi.medium.com/new-112233aabbcc')
merged=m.merge_technical([old_medium,old_linked],[new_medium,new_linked])
assert len(merged)==3 and {e['title'] for e in merged}=={'Old but useful','Recent essay','Updated title'}
updated=next(e for e in merged if e['source']=='LinkedIn')
assert updated['tags']==['ranking'] and updated['excerpt']=='Previously verified excerpt'
assert len(m.merge_technical(merged,[]))==3
print('PASS: rolling-feed retention, stable LinkedIn IDs, metadata preservation, cross-platform records.')

# A healthy but limited RSS response must not delete older Substack posts.
# Backup entries are explicit public metadata, and a failed source is never fresh.
with TemporaryDirectory() as tmp:
 out=Path(tmp)/'public-writing.json'
 sub=Path(tmp)/'substack-backup.json'
 med=Path(tmp)/'medium-backup.json'
 old_story={**verified,'url':'https://ojaashampiholi.substack.com/p/old','title':'Old story'}
 med_entry={**old_medium,'url':'https://ojaashampiholi.medium.com/verified-abcdef123456','title':'Verified medium fallback'}
 sub.write_text(json.dumps([verified]));med.write_text(json.dumps([med_entry]))
 out.write_text(json.dumps({'entries':[old_story], 'sources':[{'name':'Substack','lastSuccess':'2026-09-25T09:00:00Z'}]}))
 medium_feed=dict(m.SOURCES)['Medium']
 with patch.multiple(m,OUT=out,SUBSTACK_BACKUP=sub,MEDIUM_BACKUP=med,SOURCES=[('Substack',feed),('Medium',medium_feed)]), \
      patch.object(m,'fetch',side_effect=lambda url,**kw:rss if url==feed else (_ for _ in ()).throw(denied(url))), redirect_stdout(StringIO()):
  m.main();first=json.loads(out.read_text());m.main();second=json.loads(out.read_text())
 assert first['entries']==second['entries']
 assert {e['title'] for e in first['entries']}=={'Old story','Verified public story','RSS story','Verified medium fallback'}
 status={s['name']:s for s in first['sources']}
 assert status['Substack']['status']=='fresh' and status['Substack']['fetchedCount']==1 and status['Substack']['includedCount']==3
 assert status['Medium']['status']=='cached' and status['Medium']['lastSuccess'] is None and status['Medium']['fetchedCount']==0 and status['Medium']['includedCount']==1
 sub.write_text(json.dumps([{**verified,'published':'2099-01-01'}]))
 try:m.verified_entries(sub,'Substack',now);raise AssertionError('Future verified entry accepted')
 except ValueError:pass
 sub.write_text(json.dumps([{**verified,'url':'https://example.com/bad'}]))
 try:m.verified_entries(sub,'Substack',now);raise AssertionError('Foreign verified entry accepted')
 except ValueError:pass
print('PASS: successful rolling RSS retention, source fallback isolation, retry idempotency, health metadata, invalid/future backup rejection.')

# A transport-successful feed can still lag behind verified metadata.
with TemporaryDirectory() as tmp:
 out=Path(tmp)/'public-writing.json';sub=Path(tmp)/'substack-backup.json'
 known={**verified,'published':'2026-09-26'}
 sub.write_text(json.dumps([known]))
 out.write_text(json.dumps({'entries':[], 'sources':[{'name':'Substack','lastSuccess':'2026-09-24T09:00:00Z'}]}))
 with patch.multiple(m,OUT=out,SUBSTACK_BACKUP=sub,SOURCES=[('Substack',feed)]), patch.object(m,'fetch',return_value=rss),redirect_stdout(StringIO()):
  m.main()
 d=json.loads(out.read_text());s=d['sources'][0]
 assert s['status']=='partial' and s['lastSuccess']=='2026-09-24T09:00:00Z' and s['fetchedCount']==1 and s['includedCount']==2
print('PASS: stale successful feed flagged partial with previously verified articles retained.')

# Archive + homepage overlap must not inflate counts or prune rolling astronomy records.
with TemporaryDirectory() as tmp:
 out=Path(tmp)/'public-writing.json'
 old_cos=post('Cosmic Notebook','Older note',10,'https://ojaashampiholi.github.io/the-cosmic-notebook/posts/older/')
 new_cos=post('Cosmic Notebook','Newer note',1,'https://ojaashampiholi.github.io/the-cosmic-notebook/posts/newer/')
 out.write_text(json.dumps({'entries':[old_cos], 'sources':[]}))
 cosmic_url=dict(m.SOURCES)['Cosmic Notebook']
 with patch.multiple(m,OUT=out,SOURCES=[('Cosmic Notebook',cosmic_url)]),patch.object(m,'fetch',return_value='fixture'),patch.object(m,'extract',return_value=[new_cos,new_cos]),redirect_stdout(StringIO()):
  m.main()
 d=json.loads(out.read_text());s=d['sources'][0]
 assert s['fetchedCount']==1 and s['includedCount']==2 and len(d['entries'])==2
print('PASS: astronomy rolling-window historical retention and distinct-source health counts.')
