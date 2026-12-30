"""Assert public metadata, canonical cross-links, and graph integrity for every built route."""
import os, json, pathlib, re, xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlparse
ROOT=pathlib.Path('dist')
class Doc(HTMLParser):
 def __init__(self,text):
  super().__init__();self.meta={};self.links=[];self.canon=[];self.schema=[];self.buf=None;self.title='';self.intitle=False;self.feed(text)
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='meta': self.meta[a.get('name',a.get('property',a.get('http-equiv','')))]=a.get('content','')
  if t=='link' and a.get('rel')=='canonical': self.canon.append(a['href'])
  if t=='a' and a.get('href'): self.links.append(a['href'])
  if t=='title': self.intitle=True
  if t=='script' and a.get('type')=='application/ld+json': self.buf=''
 def handle_data(self,data):
  if self.buf is not None:self.buf+=data
  if self.intitle:self.title+=data
 def handle_endtag(self,t):
  if t=='script' and self.buf is not None:self.schema.append(json.loads(self.buf));self.buf=None
  if t=='title':self.intitle=False
origin=os.environ.get('SITE_URL','https://ojaashampiholi.github.io').rstrip('/')
base=os.environ.get('BASE_PATH','/Portfolio_Ojaas_H').rstrip('/')
public=os.environ.get('PUBLIC_INDEXABLE')=='true'
sitemap=ET.parse(ROOT/'sitemap.xml')
urls={e.text for e in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
seen=set();report=[]
for file in sorted(ROOT.rglob('index.html')):
 doc=Doc(file.read_text())
 if doc.meta.get('refresh'):continue
 route='/'+file.relative_to(ROOT).as_posix().removesuffix('index.html')
 expected=origin+base+route
 assert doc.canon==[expected],(route,doc.canon)
 assert doc.meta['og:url']==expected and doc.meta['robots']==('index, follow' if public else 'noindex, follow')
 assert doc.title.strip() and 'Ojaas Hampiholi' in doc.title and doc.meta['description'].strip()
 assert base+'/about/' in doc.links and base+'/blog/' in doc.links
 graph=doc.schema[0]['@graph'];nodes={item['@id']:item for item in graph if '@id' in item}
 person=nodes[origin+base+'/#person'];website=nodes[origin+base+'/#website']
 assert person['name']=='Ojaas Hampiholi' and person['url']==origin+base+'/about/' and website['url']==origin+base+'/'
 page=nodes[expected+'#page']
 assert page['url']==expected and page['isPartOf']['@id']==website['@id']
 if route=='/about/':assert page['@type']=='ProfilePage' and page['mainEntity']['@id']==person['@id']
 if route.startswith('/blog/') and route!='/blog/':
  article=next(x for x in graph if x['@type']=='BlogPosting')
  assert article['author']['@id']==person['@id'] and article['mainEntityOfPage']==expected and article['datePublished']
  assert page['mainEntity']['@id']==article['@id']
 seen.add(expected);report.append({'route':route,'title':doc.title,'description':doc.meta['description'],'canonical':expected,'schema':page['@type']})
assert seen==urls,(seen-urls,urls-seen)
assert len(set(x['title'] for x in report))==len(report)
assert len(set(x['description'] for x in report))==len(report)
print(json.dumps({'count':len(report),'routes':report},indent=2))
