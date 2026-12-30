// Progressive enhancement; the complete static archive remains readable without JavaScript.
const normalize = value => String(value ?? '').normalize('NFKD').toLowerCase().replace(/\p{M}/gu,'').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
export function matchesArchive(article,{topic='',source='',format='',year='',q=''}={}) {
  const words=normalize(q).split(/\s+/).filter(Boolean);
  return (!topic||article.topics.includes(topic))&&(!source||article.source===source)&&(!format||article.format===format)&&(!year||article.year===year)&&words.every(word=>normalize(article.search).includes(word));
}
export function readArchiveFilters(params,allowed) {
  const val=k=>allowed[k].includes(params.get(k)??'')?(params.get(k)??''):'';
  return {topic:val('topic'),source:val('source'),format:val('format'),year:val('year'),q:(params.get('q')??'').slice(0,200),sort:params.get('sort')==='oldest'?'oldest':'newest'};
}
function init() {
  const panel=document.querySelector('[data-archive-filters]'),list=document.querySelector('[data-archive-list]');
  if(!panel||!list)return;
  const query=panel.querySelector('[data-search]'),source=panel.querySelector('[data-source]'),format=panel.querySelector('[data-format]'),year=panel.querySelector('[data-year]'),sort=panel.querySelector('[data-sort]'),clear=panel.querySelector('[data-clear]');
  const status=document.querySelector('[data-result-count]'),empty=document.querySelector('[data-empty-results]'),mobileCount=panel.querySelector('[data-mobile-count]'),moreTopics=panel.querySelector('[data-more-topics]');
  if(moreTopics&&matchMedia('(max-width:760px)').matches)moreTopics.open=false;
  const buttons=[...panel.querySelectorAll('[data-topic]')];
  const groups=[...list.querySelectorAll('[data-year-group]')];
  const items=[...list.querySelectorAll('[data-archive-row]')].map(node=>({node,topics:JSON.parse(node.dataset.topics),source:node.dataset.source,format:node.dataset.format,year:node.dataset.year,search:node.dataset.search,published:node.dataset.published}));
  const opts=node=>node?[...node.options].map(o=>o.value):[''];
  const allowed={topic:buttons.map(b=>b.dataset.topic),source:opts(source),format:opts(format),year:opts(year)};
  let topic='';
  function render(mode='push') {
    const state={topic,source:source.value,format:format.value,year:year?.value??'',q:query.value.trim(),sort:sort.value};
    let count=0;
    for(const item of items){const match=matchesArchive(item,state);item.node.hidden=!match;count+=Number(match);}
    for(const group of state.sort==='oldest'?[...groups].reverse():groups){
      const rows=items.filter(x=>x.year===group.dataset.yearGroup);
      const ul=group.querySelector('ul.archive-rows');
      for(const item of state.sort==='oldest'?[...rows].reverse():rows)ul.append(item.node);
      group.hidden=!rows.some(x=>!x.node.hidden);
      list.append(group);
    }
    buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.topic===topic)));
    status.textContent=count===1?'1 piece':`${count} pieces`;
    if(mobileCount)mobileCount.textContent=status.textContent;
    if(topic&&moreTopics&&moreTopics.querySelector('[data-topic]')&&[...moreTopics.querySelectorAll('[data-topic]')].some(b=>b.dataset.topic===topic))moreTopics.open=true;
    empty.hidden=count!==0;
    clear.hidden=!(topic||state.source||state.format||state.year||state.q||state.sort!=='newest');
    if(mode!=='restore'){
      const url=new URL(location.href);
      for(const k of ['topic','source','format','year','q','sort'])url.searchParams.delete(k);
      for(const k of ['topic','source','format','year','q'])if(state[k])url.searchParams.set(k,state[k]);
      if(state.sort==='oldest')url.searchParams.set('sort','oldest');
      if(url.href!==location.href)history[mode==='replace'?'replaceState':'pushState'](null,'',url);
    }
  }
  function restore(){
    const state=readArchiveFilters(new URLSearchParams(location.search),allowed);
    topic=state.topic;source.value=state.source;format.value=state.format;if(year)year.value=state.year;query.value=state.q;sort.value=state.sort;render('restore');
  }
  buttons.forEach(b=>b.addEventListener('click',()=>{topic=b.dataset.topic;render();}));
  query.addEventListener('input',()=>render('replace'));
  for(const control of [source,format,year,sort].filter(Boolean))control.addEventListener('change',()=>render());
  clear.addEventListener('click',()=>{topic='';source.value='';format.value='';if(year)year.value='';query.value='';sort.value='newest';render();query.focus();});
  list.querySelectorAll('[data-topic-link]').forEach(b=>{b.hidden=false;b.addEventListener('click',()=>{topic=b.dataset.topicLink;render();buttons.find(x=>x.dataset.topic===topic)?.focus();});});
  list.querySelectorAll('[data-static-topic]').forEach(span=>span.hidden=true);
  addEventListener('popstate',restore);
  restore();panel.hidden=false;
}
if(typeof document!=='undefined')init();
