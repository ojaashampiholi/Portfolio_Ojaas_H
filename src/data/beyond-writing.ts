import snapshot from './public-writing.json';
const sources = ['Substack', 'Cosmic Notebook'] as const;
export const beyondWriting = sources.map(source => {
  const entries = [...new Map(snapshot.entries
    .filter(entry => entry.source === source && Number.isFinite(Date.parse(entry.published)) && Date.parse(entry.published) <= Date.now())
    .map(entry => [entry.url, entry])).values()]
    .sort((a,b) => Date.parse(b.published)-Date.parse(a.published) || a.title.localeCompare(b.title,'en')).slice(0,4);
  const status = snapshot.sources.find(s => s.name === source);
  return {source, entries, delayed: status?.status !== 'fresh'};
});
