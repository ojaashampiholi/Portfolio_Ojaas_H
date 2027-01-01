"""Fetch public writing metadata and derive evidence-linked themes on each build.
No model calls: transparent tag/phrase rules, not claims about private beliefs.
"""
from pathlib import Path
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse, urljoin, urlunparse
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from html import unescape
import json, re, time, xml.etree.ElementTree as ET

OUT=Path(__file__).resolve().parents[1]/'src/data/public-writing.json'
POSTS=Path(__file__).resolve().parents[1]/'src/data/linkedin-posts.txt'
SUBSTACK_ORIGIN='https://ojaashampiholi.substack.com'
SUBSTACK_ARCHIVE=SUBSTACK_ORIGIN+'/api/v1/archive?sort=new&offset=0&limit=12'
SUBSTACK_BACKUP=OUT.parent/'substack-backup.json'
MEDIUM_BACKUP=OUT.parent/'medium-backup.json'
PROFILE='https://www.linkedin.com/in/ojaashampiholi/recent-activity/posts/'
LINKEDIN='https://www.linkedin.com/posts/ojaashampiholi_ai-writes-the-design-doc-ai-writes-the-activity-7492304953819013120-HbmL'
BROWSER='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36'
SOURCES=[('LinkedIn',LINKEDIN),('Medium','https://medium.com/feed/@ojaashampiholi'),('Substack',SUBSTACK_ORIGIN+'/feed'),('Cosmic Notebook','https://ojaashampiholi.github.io/the-cosmic-notebook/archives/')]
class Plain(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip=max(0,self.skip-1)
 def handle_data(self,d):
  if not self.skip:self.parts.append(d)
def plain(s):
 p=Plain();p.feed(s);return re.sub(r'\s+',' ',' '.join(p.parts)).strip()
def clean_url(s):
 u=urlparse(s)
 if u.scheme!='https' or u.hostname not in {'ojaashampiholi.medium.com','medium.com','ojaashampiholi.substack.com','ojaashampiholi.github.io','www.linkedin.com','in.linkedin.com'}:raise ValueError('Unexpected publication URL')
 return urlunparse((u.scheme,u.netloc,u.path,'','',''))
def date(s):
 try:d=datetime.fromisoformat(s.replace('Z','+00:00'))
 except ValueError:d=parsedate_to_datetime(s)
 return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)
def fetch(url, browser=False):
 req=Request(url,headers={'User-Agent':BROWSER if browser else 'OjaasPortfolio/0.1 (public writing index)','Accept-Language':'en'})
 with urlopen(req,timeout=15) as response:
  if urlparse(response.url).hostname not in {'medium.com','ojaashampiholi.medium.com','ojaashampiholi.substack.com','ojaashampiholi.github.io','www.linkedin.com','in.linkedin.com'}:raise ValueError('Unexpected redirect')
  body=response.read(3_000_001)
  if len(body)>3_000_000:raise ValueError('Feed exceeds size bound')
  return body.decode('utf-8')
def extract(name,body,url):
 entries=[]
 if name=='LinkedIn':
  for raw in re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',body,re.S):
   obj=json.loads(raw)
   roots=obj if isinstance(obj,list) else [obj]
   for post in roots:
    if post.get('@type')!='SocialMediaPosting':continue
    if '/in/ojaashampiholi' not in post.get('author',{}).get('url',''):continue
    entries.append({'title':plain(post.get('headline','')),'url':clean_url(url),'published':date(post['datePublished']).isoformat(),'source':name,'excerpt':plain(post.get('articleBody',''))[:280],'tags':[]})
 elif name!='Cosmic Notebook':
  for item in ET.fromstring(body).findall('.//item'):
   title=plain(item.findtext('title') or '')
   when=item.findtext('pubDate');link=item.findtext('link')
   if not title or not when or not link:continue
   description=plain(item.findtext('description') or '')
   description=re.sub(r'Continue reading.*$','',description).strip()
   entries.append({'title':title,'url':clean_url(link),'published':date(when).isoformat(),'source':name,'excerpt':description[:280],'tags':[plain(t.text or '') for t in item.findall('category')]})
 else:
  for card in re.findall(r'<li\b[^>]*data-post-card[^>]*>.*?</li>',body,re.S):
   link=re.search(r'<a\b[^>]*href="([^"]+)"',card);title=re.search(r'<h[23]\b[^>]*>(.*?)</h[23]>',card,re.S);when=re.search(r'<time\b[^>]*datetime="([^"]+)"',card)
   if not(link and title and when):continue
   summary=re.search(r'<p\b[^>]*class="tease"[^>]*>(.*?)</p>',card,re.S)
   tags=re.search(r'data-topics="([^"]*)"',card)
   entries.append({'title':plain(title[1]),'url':clean_url(urljoin(url,unescape(link[1]))),'published':date(when[1]).isoformat(),'source':name,'excerpt':plain(summary[1])[:280] if summary else '', 'tags':json.loads(unescape(tags[1])) if tags else []})
 if not entries:raise ValueError('No dated articles parsed; preserving last successful snapshot')
 return entries
def substack_post_url(link):
 url=urlparse(urljoin(SUBSTACK_ORIGIN,link))
 if (url.scheme,url.netloc)!=('https','ojaashampiholi.substack.com') or not re.fullmatch(r'/p/[a-zA-Z0-9_-]+/?',url.path):
  raise ValueError('Expected a post link on the public Substack')
 return SUBSTACK_ORIGIN+url.path.rstrip('/')

def substack_archive_entries(body):
 """Read only public archive metadata, not the article bodies."""
 posts=json.loads(body)
 if not isinstance(posts,list):
  raise ValueError('Unexpected Substack archive response')
 entries=[]
 for post in posts:
  if not isinstance(post,dict):continue
  title,link,when,subtitle=(post.get(k) for k in ('title','canonical_url','post_date','subtitle'))
  if not all(isinstance(value,str) and value for value in (title,link,when)):continue
  try:
   row={'title':plain(title),'url':substack_post_url(link),'published':date(when).isoformat(),
        'source':'Substack','excerpt':plain(subtitle)[:280] if isinstance(subtitle,str) else '', 'tags':[]}
   if row['title']:entries.append(row)
  except (ValueError,TypeError,OverflowError):
   continue
 if not entries:raise ValueError('No dated Substack archive posts parsed')
 return entries

def fetch_substack(feed):
 try:
  return extract('Substack',fetch(feed),feed),None,'rss'
 except Exception as rss_error:
  try:
   return substack_archive_entries(fetch(SUBSTACK_ARCHIVE)),None,'archive'
  except Exception as archive_error:
   return [],f'RSS: {rss_error}; archive: {archive_error}','backup'

def merge_substack(previous,verified,incoming):
 """Later sources take precedence; old entries survive a limited archive window."""
 merged={}
 for entries in (previous,verified,incoming):
  for entry in entries:
   try:url=substack_post_url(entry['url'])
   except (KeyError,TypeError,ValueError):continue
   old=merged.get(url,{})
   merged[url]={**old,**entry,'source':'Substack','url':url,
                'excerpt':entry.get('excerpt') or old.get('excerpt',''),
                'tags':list(dict.fromkeys([*old.get('tags',[]),*entry.get('tags',[])]))}
 return list(merged.values())

RULES=[
 ('AI writes code','LinkedIn',r'AI writes|software engineer'),
 ('AI incident reporting framework','Medium',r'incident|evidence from explanation'),
 ('engineering AI agents','Medium',r'actuator|physical world'),
 ('AI agent communication protocol','Medium',r'communication|language ai agents'),
 ('sub-Neptune exoplanets','Cosmic Notebook',r'sub-neptune|sub neptune|retrograde'),
 ('planet formation in protoplanetary disks','Cosmic Notebook',r'planet formation|planet-forming|protoplanetary'),
 ('black hole jets explained','Cosmic Notebook',r'jet'),
 ('short stories about deception','Substack',r'appearance|wrong instructions|empty containers|real money')
]
def rank(label,entry):
 words=[w for w in re.findall(r"[a-z0-9]+",label.lower()) if len(w)>3]
 title=entry['title'].lower()
 return sum(w in title or w.rstrip('s') in title for w in words)
def choose(entries,source,count,windows,now):
 pool=sorted([e for e in entries if e['source']==source and date(e['published'])<=now],key=lambda e:date(e['published']),reverse=True)
 if not windows:return pool[:count],None
 windowed=[]
 for days in windows:
  start=now-timedelta(days=days)
  windowed=[e for e in pool if date(e['published'])>=start]
  if len(windowed)>=count:return windowed[:count],days
 return windowed[:count],windows[-1]
def select_display(entries,now):
 plan=[('LinkedIn',4,(180,365)),('Medium',4,(180,365)),('Substack',4,None),('Cosmic Notebook',4,None)]
 shown={}
 for source,count,windows in plan:
  chosen,days=choose(entries,source,count,windows,now)
  shown[source]={'count':count,'windowDays':days,'entries':chosen}
 return shown
def infer(entries,now):
 start=now-timedelta(days=90);themes=[]
 for label,source,pattern in RULES:
  evidence=[e for e in entries if e['source']==source and start<=date(e['published'])<=now and re.search(pattern,' '.join([e['title'],e['excerpt'],*e['tags']]),re.I)]
  evidence=sorted(evidence,key=lambda e:(rank(label,e),e['published']),reverse=True)
  if evidence:themes.append({'label':label,'source':source,'count':len(evidence),'basis':'Google autocomplete phrase matched to a public title, excerpt, or topic tag','evidence':[{'title':e['title'],'url':e['url'],'published':e['published']} for e in evidence[:3]]})
 return themes

def activity_stamp(url):
 match=re.search(r'activity-(\d+)',url)
 if not match:return datetime.min.replace(tzinfo=timezone.utc)
 return datetime.fromtimestamp((int(match.group(1))>>22)/1000,timezone.utc)
def author_posts(html):
 found=[];seen=set()
 for raw in re.findall(r'https://www\.linkedin\.com/posts/ojaashampiholi_[^"\s<]+',unescape(html)):
  url=clean_url(raw.split('?')[0])
  if url not in seen:seen.add(url);found.append(url)
 return found
def linkedin_targets(html=None):
 found=author_posts(html) if html else []
 if POSTS.exists():
  for line in POSTS.read_text().splitlines():
   line=line.split('#',1)[0].strip()
   if line:found.append(line)
 if LINKEDIN not in found:found.append(LINKEDIN)
 unique=[]
 for url in sorted(set(found),key=activity_stamp,reverse=True):
  if url not in unique:unique.append(url)
 return unique[:12]
def technical_key(entry):
 """Match stable provider IDs; preserve distinct cross-platform pieces."""
 source=entry['source'];url=clean_url(entry['url']);path=urlparse(url).path.rstrip('/').lower()
 match=re.search(r'([0-9a-f]{10,16})$',path) if source=='Medium' else re.search(r'(?:activity|ugcpost)[-:](\d+)',path) if source=='LinkedIn' else None
 return (source,match.group(1) if match else url.rstrip('/'))

def merge_technical(previous,incoming):
 """A rolling feed window is not deletion. Preserve old entries and useful metadata."""
 merged={}
 for entry in [*previous,*incoming]:
  key=technical_key(entry)
  old=merged.get(key,{})
  merged[key]={**old,**entry,'excerpt':entry.get('excerpt') or old.get('excerpt',''),
               'tags':list(dict.fromkeys([*old.get('tags',[]),*entry.get('tags',[])]))}
 return list(merged.values())

def verified_entries(path,source,now):
 """Explicitly verified public metadata, never fetched draft/private content."""
 if not path.exists():return []
 rows=json.loads(path.read_text())
 if not isinstance(rows,list):raise ValueError(f'{path.name}: expected a list')
 verified=[];seen=set()
 for row in rows:
  if not isinstance(row,dict) or row.get('source')!=source:raise ValueError(f'{path.name}: wrong source')
  if not all(isinstance(row.get(key),str) and row[key].strip() for key in ('title','url','published')):raise ValueError(f'{path.name}: missing title, URL or date')
  url=clean_url(row['url']);parsed=urlparse(url)
  if source=='Substack':url=substack_post_url(url)
  elif parsed.hostname not in {'medium.com','ojaashampiholi.medium.com'} or not re.search(r'[0-9a-f]{10,16}/?$',parsed.path):raise ValueError(f'{path.name}: invalid Medium post URL')
  when=date(row['published'])
  if when>now:raise ValueError(f'{path.name}: future publication')
  if not isinstance(row.get('excerpt',''),str) or not isinstance(row.get('tags',[]),list) or not all(isinstance(t,str) for t in row.get('tags',[])):raise ValueError(f'{path.name}: malformed metadata')
  item={'title':plain(row['title']),'url':url,'published':when.isoformat(),'source':source,'excerpt':plain(row.get('excerpt',''))[:280],'tags':row.get('tags',[])}
  key=technical_key(item) if source=='Medium' else url
  if key in seen or not item['title']:raise ValueError(f'{path.name}: duplicate/empty entry')
  seen.add(key);verified.append(item)
 return verified

def main():
 now=datetime.now(timezone.utc)
 previous=json.loads(OUT.read_text()) if OUT.exists() else {'entries':[],'sources':[]}
 verified_substack=verified_entries(SUBSTACK_BACKUP,'Substack',now)
 verified_medium=verified_entries(MEDIUM_BACKUP,'Medium',now)
 def run(pair):
  name,url=pair
  if name=='Substack':return (name,*fetch_substack(url))
  try:
   if name=='LinkedIn':
    items=[];errors=[];seen=set()
    try:targets=linkedin_targets(fetch(PROFILE,browser=True))
    except Exception as e:targets=linkedin_targets();errors.append(str(e))
    for index,link in enumerate(targets):
     if index:time.sleep(1.2)
     try:
      for item in extract(name,fetch(link,browser=True),link):
       if item['url'] not in seen:seen.add(item['url']);items.append(item)
     except Exception as e:errors.append(str(e))
    if items:return name,items,'Some LinkedIn targets could not be checked: '+'; '.join(errors) if errors else None,None
    return name,[],'; '.join(errors) or 'No LinkedIn posts',None
   body=fetch(url)
   if name=='Cosmic Notebook':body+=fetch('https://ojaashampiholi.github.io/the-cosmic-notebook/')
   return name,extract(name,body,url),None,None
  except Exception as e:return name,[],str(e),None
 entries=[];statuses=[]
 with ThreadPoolExecutor(max_workers=3) as pool:
  for name,items,error,via in pool.map(run,SOURCES):
   old=next((s for s in previous['sources'] if s['name']==name),{})
   # Multiple Cosmic pages can repeat posts; count unique fetched URLs.
   incoming=list({e['url']:e for e in items}.values())
   items=list(incoming)
   fetched_count=len(incoming)
   if name=='Substack':
    old_items=[e for e in previous['entries'] if e['source']==name]
    items=merge_substack(old_items,verified_substack,items)
   elif name in ('LinkedIn','Medium'):
    items=merge_technical([e for e in previous['entries'] if e['source']==name],([*verified_medium,*items] if name=='Medium' else items))
   else:
    items=list({e['url']:e for e in [*[e for e in previous['entries'] if e['source']==name],*items]}.values())
   if name in ('Medium','Substack') and not error and fetched_count:
    # Successful transport can still be a stale feed. Compare it with known newer verified entries.
    known_before=[e for e in previous['entries'] if e['source']==name]
    verified=verified_medium if name=='Medium' else verified_substack
    newest_known=max((date(e['published']) for e in [*known_before,*verified]),default=None)
    newest_fetched=max((date(e['published']) for e in incoming),default=None)
    if newest_known and newest_fetched and newest_known>newest_fetched:
     error='Feed is older than previously verified public metadata; retained known entries'
   statuses.append({'name':name,'status':'partial' if error and fetched_count else 'cached' if error and items else 'unavailable' if error else 'fresh','lastSuccess':old.get('lastSuccess') if error else now.isoformat(),'error':error,'lastChecked':now.isoformat(),'fetchedCount':fetched_count,'includedCount':len(items),'newestIncluded':max((e['published'] for e in items),key=date,default=None),**({'via':via} if via else {})})
   entries.extend(e for e in items if date(e['published'])<=now)
 unique={(e['source'],e['url']):e for e in entries}
 entries=sorted(unique.values(),key=lambda e:date(e['published']),reverse=True)
 result={'refreshed':now.isoformat(),'windowDays':90,'windowStart':(now-timedelta(days=90)).date().isoformat(),'sources':statuses,'entries':entries,'shown':select_display(entries,now),'themes':infer(entries,now),'method':'LinkedIn posts are discovered from the public profile, with permalinks in linkedin-posts.txt kept as a backup. LinkedIn and Medium cards are the four newest posts from the last 180 days, widened to 365 days only when 180 days does not yield four. Substack and The Cosmic Notebook show the four newest. Previously verified Medium and Substack entries are retained across rolling feed windows, including when a refresh succeeds; verified backup metadata does not imply a source was refreshed. Search phrases still use a 90-day match and are not a search-volume ranking.'}
 OUT.parent.mkdir(parents=True,exist_ok=True);tmp=OUT.with_suffix('.tmp');tmp.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');tmp.replace(OUT)
 print(json.dumps({'articles':len(entries),'themes':len(result['themes']),'sources':statuses},indent=2))
if __name__=='__main__':main()
