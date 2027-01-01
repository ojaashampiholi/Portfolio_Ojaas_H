from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote, urljoin
import json, os, xml.etree.ElementTree as ET
root=Path('dist')
class Page(HTMLParser):
 def __init__(self,text):
  self.archive_rows=[];self.archive_links=[];self.current_archive_id=None;self.beyond_links=[];super().__init__();self.h1=0;self.links=[];self.meta={};self.canonical='';self.schemas=[];self.script=False;self.client_scripts=[];self.buffer='';self.title='';self.in_title=False;self.ids=set();self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if a.get('id'):self.ids.add(a['id'])
  if tag=='h1':self.h1+=1
  if tag=='title':self.in_title=True
  if 'data-archive-row' in a:
   self.current_archive_id=a['data-id']
   self.archive_rows.append((a['data-id'],a['data-source'],a['data-format'],a['data-published'],json.loads(a['data-topics'])))
  if tag=='a' and a.get('href'):
   self.links.append(a['href'])
   if 'archive-title' in a.get('class','').split():self.archive_links.append((self.current_archive_id,a['href']))
   if 'data-beyond-entry' in a:self.beyond_links.append(a['href'])
  if tag=='link' and a.get('rel')=='canonical':self.canonical=a['href']
  if tag=='meta':self.meta[a.get('name',a.get('property',a.get('http-equiv','')))]=a.get('content','')
  if tag=='script':
   if a.get('type')=='application/ld+json':self.script=True;self.buffer=''
   else:self.client_scripts.append(a)
 def handle_data(self,data):
  if self.script:self.buffer+=data
  if self.in_title:self.title+=data
 def handle_endtag(self,tag):
  if tag=='script' and self.script:self.schemas.append(json.loads(self.buffer));self.script=False
  if tag=='title':self.in_title=False
verification_name='googleb7c7cbc57b645daa.html'
verification_file=root/verification_name
assert verification_file.read_bytes()==(Path('public')/verification_name).read_bytes(), 'Google verification file must be published unchanged'
pages={p:Page(p.read_text()) for p in root.rglob('*.html') if p!=verification_file}
assert len(pages)>=9
assert len({p.title for p in pages.values()})==len(pages)
assert len({p.meta['description'] for p in pages.values()})==len(pages)
public=os.getenv('PUBLIC_INDEXABLE')=='true'
origin=os.getenv('SITE_URL','http://localhost:4321').rstrip('/')
base=os.getenv('BASE_PATH','/').rstrip('/')
assert base+'/resume.pdf' in pages[root/'about/index.html'].links, 'About must render a résumé link'
home=pages[root/'index.html']
verify_tag='google-site-verification'
assert bool(home.meta.get(verify_tag))==public, 'Google verification tag must be present only on the public homepage'
assert all(verify_tag not in p.meta for p in pages.values() if p is not home)
assert base+'/work/#industry' in home.links and base+'/research/' in home.links, 'Homepage must link to both paths'
industry=pages[root/'work/index.html']
assert base+'/resume.pdf' in industry.links and 'industry-cases' in industry.ids, 'Industry must retain its résumé and cases'
research=pages[root/'research/index.html']
assert base+'/blog/varierr-judge-disagreement/' in research.links and 'current-work' in research.ids, 'Research must link to its flagship evidence and current work'
writing=pages[root/'writing/index.html']
assert {'research','professional','fiction','cosmic'} <= writing.ids, 'Keep existing Writing anchors working'
assert base+'/writing/archive/' in writing.links and base+'/blog/' in writing.links, 'Writing must point to the archive and original posts'
assert base+'/writing/' in pages[root/'writing/archive/index.html'].links, 'The technical archive must link back to Writing'
blog=pages[root/'blog/index.html']
assert base+'/writing/' in blog.links and base+'/writing/archive/' in blog.links, 'Blog must offer both curated writing and technical archive'
# Keep the curated reading journeys connected across the three existing native posts.
related_paths={
 'coding-agent-pilot-scorecard': ['/blog/auroc-vs-precision-at-k/', '/blog/varierr-judge-disagreement/', '/work/#industry'],
 'auroc-vs-precision-at-k': ['/work/customer-intelligence/#retailer-segmentation', '/blog/varierr-judge-disagreement/', '/blog/coding-agent-pilot-scorecard/'],
 'varierr-judge-disagreement': ['/research/#proposed-study', '/blog/auroc-vs-precision-at-k/', '/blog/coding-agent-pilot-scorecard/'],
}
for slug, destinations in related_paths.items():
 page=pages.get(root/f'blog/{slug}/index.html')
 if page: # these posts may be absent in historical/future-dated verification fixtures
  assert all(base+destination in page.links for destination in destinations), (slug,'reading journey missing')
  assert 'read-next-heading' in page.ids, (slug,'missing read-next heading')

with (root/'resume.pdf').open('rb') as resume:
 assert resume.read(5)==b'%PDF-', 'Expected a built résumé PDF at the linked path'

for path,p in pages.items():
 assert p.h1==1,(path,'h1 count')
 if path==root/'blog/index.html':
  assert len(p.client_scripts)==1 and p.client_scripts[0].get('type')=='module' and p.client_scripts[0].get('src')==base+'/blog-filters.js',(path,'expected only blog filter module')
  assert (root/'blog-filters.js').is_file()
 elif path==root/'writing/archive/index.html':
  assert len(p.client_scripts)==1 and p.client_scripts[0].get('type')=='module' and p.client_scripts[0].get('src')==base+'/archive-filters.js',(path,'expected only archive filter module')
  assert (root/'archive-filters.js').is_file()
 else:assert not p.client_scripts,(path,'unexpected client script')
 assert p.canonical.startswith(origin+'/'),(path,'canonical')
 assert p.schemas and p.schemas[0]['@graph'][0]['name']=='Ojaas Hampiholi'
 posting=next((item for item in p.schemas[0]['@graph'] if item['@type']=='BlogPosting'),None)
 if posting:
  person=posting['author']
  assert person['name']=='Ojaas Hampiholi' and person['url']==origin+base+'/about/', (path,'blog attribution')
  assert p.meta['author']==person['name'] and base+'/about/' in p.links and person['name'] in p.title,(path,'blog author mismatch')
  assert posting['mainEntityOfPage']==p.canonical,(path,'blog canonical')
  if image:=posting.get('image'):
   assert p.meta.get('og:image')==image==p.meta.get('twitter:image'),(path,'share image metadata')
   assert p.meta.get('og:image:alt') and p.meta.get('twitter:image:alt'),(path,'share image alt')
   assert image.startswith(origin+base+'/'),(path,'absolute share image')
   file=root/unquote(urlparse(image).path[len(base)+1:])
   assert file.is_file(),(path,'missing built share image',file)
  else:
   assert 'og:image' not in p.meta and p.meta['twitter:card']=='summary',(path,'image-less post fallback')
 redirect=p.meta.get('refresh')
 if redirect:
  assert redirect.startswith('0;url='),(path,'malformed redirect',redirect)
  destination=redirect[6:]
  assert destination in p.links and p.canonical==origin+destination,(path,'redirect link/canonical mismatch')
 expected='index, follow' if public and path.name!='404.html' and not redirect else 'noindex, follow'
 assert p.meta['robots']==expected,(path,'index policy')
 for link in p.links:
  u=urlparse(link)
  if u.scheme or u.netloc:continue
  # Resolve Markdown-relative paths from the actual served page, not its canonical.
  serving_path=base+'/'+path.relative_to(root).as_posix().removesuffix('index.html')
  u=urlparse(urljoin(serving_path,link))
  link_path=unquote(u.path)
  if base and base!='/' and (link_path==base or link_path.startswith(base+'/')):link_path=link_path[len(base):] or '/'
  target=root / link_path.lstrip('/') if link_path else path
  if u.path.endswith('/'):target=target/'index.html'
  assert target.exists(),(path,'broken link',link)
  if u.fragment:
   assert target in pages and u.fragment in pages[target].ids,(path,'broken fragment',link)
 assert 'first-post' not in path.as_posix()
rss=ET.parse(root/'rss.xml');sitemap=ET.parse(root/'sitemap.xml')
assert 'first-post' not in (root/'rss.xml').read_text()+(root/'sitemap.xml').read_text()
urls={x.text for x in sitemap.iter() if x.tag.endswith('loc')}
assert urls=={page.canonical for path,page in pages.items() if path.name!='404.html' and 'refresh' not in page.meta},(len(urls),len(pages))
assert all(u.startswith(origin+'/') for u in urls)
assert not any('/404' in u for u in urls)
writing_inventory=json.loads((root/'writing/inventory.json').read_text())
inventory=writing_inventory['technical']
archive=pages[root/'writing/archive/index.html']
assert archive.archive_rows==[(r['id'],r['source'],r['format'],r['published'],r['topics']) for r in inventory], 'Static archive metadata mismatch'
assert archive.archive_links==[(r['id'],r['href']) for r in inventory], 'Static archive membership mismatch'
assert writing.beyond_links==[r['href'] for entries in writing_inventory['beyond'].values() for r in entries], 'Static Beyond Tech display mismatch'
assert len({row['id'] for row in inventory}) == len(inventory)
assert all(row['source'] in ('Portfolio blog','Medium','LinkedIn') for row in inventory)
native_urls={origin+row['href'] for row in inventory if row['source']=='Portfolio blog'}
feed_links=[item.findtext('link') for item in rss.findall('./channel/item')]
assert len(feed_links)==len(set(feed_links)) and set(feed_links)==native_urls, ('RSS inventory mismatch',feed_links,native_urls)
assert native_urls=={u for u in urls if u.startswith(origin+base+'/blog/') and u!=origin+base+'/blog/'}, 'Sitemap native inventory mismatch'
robots=(root/'robots.txt').read_text()
assert ('Allow: /' in robots) if public else ('Disallow: /' in robots)
if os.getenv('VERIFY_ARTICLE'):
 article=root/'blog/verification-fixture/index.html'
 assert article.exists()
 p=pages[article]
 blog=p.schemas[0]['@graph'][-1]
 assert blog['@type']=='BlogPosting' and blog['headline']=='Blog pipeline verification fixture'
 assert '2020-01-01' in blog['datePublished']
 assert any('verification-fixture' in e.text for e in rss.iter('link'))
 assert not (root/'blog/future-fixture/index.html').exists()
print(f'PASS: {len(pages)} HTML pages; unique titles/descriptions; canonical URLs; schema JSON; internal links/fragments; client JS only on blog and archive indexes; RSS/sitemap; draft filtering; {"public" if public else "preview"} crawler policy.')
