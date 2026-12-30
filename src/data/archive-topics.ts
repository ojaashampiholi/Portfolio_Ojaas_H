import editorial from './archive-topics.json';
import { blogTopics, topicKey } from './blog-topics';
import { articleKey, type WritingRow } from './technical-writing';

export const archiveFamilies = ['AI evaluation','Agent systems','Human review','Reliability & governance','Engineering productivity','Ranking systems','ML fundamentals','Applied ML & products','Other / needs review'] as const;
const map: Record<string,string[]> = editorial;

export function archiveTopics(post: WritingRow) {
  const explicit = map[articleKey(post.href)] ?? [];
  const native = post.source === 'Portfolio blog' ? blogTopics(post.tags ?? []).map(t => t.label).filter(label => archiveFamilies.some(f => f === label)) : [];
  const labels = [...new Set([...explicit,...native])];
  return (labels.length ? labels : ['Other / needs review']).map(label => ({label,key:topicKey(label)}));
}
