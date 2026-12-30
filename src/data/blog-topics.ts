// A short, stable editorial taxonomy. Detailed frontmatter tags remain searchable.
// An unfamiliar tag is surfaced verbatim when a post has no recognised topic.
const topics = [
  { label: 'AI evaluation', tags: ['LLM evaluation', 'AI reliability', 'Annotation disagreement', 'Benchmark reproduction'] },
  { label: 'Human review', tags: ['Human review', 'Annotation disagreement', 'Precision at K'] },
  { label: 'Ranking systems', tags: ['Ranking', 'Ranking evaluation', 'Recommender systems', 'ML evaluation', 'AUROC', 'Precision at K'] },
  { label: 'Engineering productivity', tags: ['Coding agents', 'Engineering productivity', 'AI pilot evaluation'] },
] as const;

export const topicKey = (label: string) => label.trim().toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-|-$/g, '');

export function blogTopics(tags: string[]) {
  const keys = new Set(tags.map(topicKey));
  const matched = topics.filter(topic => topic.tags.some(tag => keys.has(topicKey(tag)))).map(topic => ({ label: topic.label, key: topicKey(topic.label) }));
  if (matched.length) return matched;
  const fallback = [...new Map(tags.filter(tag => topicKey(tag)).map(tag => [topicKey(tag), { label: tag.trim(), key: topicKey(tag) }])).values()];
  return fallback.length ? fallback : [{ label: 'Other writing', key: 'other-writing' }];
}
