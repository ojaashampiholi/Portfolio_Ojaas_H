import snapshot from './public-writing.json';
const sources = ['Substack', 'Cosmic Notebook'] as const;
export const beyondWriting = sources.map(source => {
  const seen = new Set<string>();
  const entries = snapshot.entries
    .filter(entry => entry.source === source && Number.isFinite(Date.parse(entry.published)) && Date.parse(entry.published) <= Date.now())
    .sort((a,b) => Date.parse(b.published)-Date.parse(a.published) || a.title.localeCompare(b.title,'en'))
    .filter(entry => { if (seen.has(entry.url)) return false; seen.add(entry.url); return true; })
    .slice(0,4);
  const status = snapshot.sources.find(s => s.name === source);
  return {source, entries, delayed: status?.status !== 'fresh'};
});
