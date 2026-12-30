import snapshot from './public-writing.json';
import { sitePath } from './paths';
import { publishedPosts } from './posts';
import { reviewQueue, varierr } from './portfolio-paths';
import { archivedPicks } from './writing-picks';

export const featuredWriting = [
  {
    kind: 'Worked example',
    path: reviewQueue.path,
    summary: 'With ten alerts and room to investigate only two, a model with a better overall score can put the wrong cases first.',
  },
  {
    kind: 'Benchmark reproduction',
    path: varierr.path,
    summary: 'Two AI graders disagree. Does that tell us what to review? The replay found a promising signal, but the stronger grader alone did better.',
  },
] as const;

export type WritingRow = { title: string; href: string; published: string; source: string; format: string; tags?: string[]; excerpt?: string };
const externalSources = new Set(['Medium', 'LinkedIn']);

export function articleKey(href: string): string {
  const url = new URL(href, 'https://portfolio.invalid');
  const path = url.pathname.replace(/\/+$/, '').toLowerCase();
  if (url.hostname === 'medium.com' || url.hostname.endsWith('.medium.com')) {
    // Medium profile URLs and publication subdomains can point to the same post.
    const id = path.match(/(?:^|[/-])([0-9a-f]{10,16})$/)?.[1];
    if (id) return `medium:${id}`;
  }
  if (url.hostname === 'linkedin.com' || url.hostname.endsWith('.linkedin.com')) {
    const id = path.match(/(?:activity|ugcpost)[-:](\d+)/)?.[1];
    if (id) return `linkedin:${id}`;
  }
  if (url.hostname === "portfolio.invalid" && /\/blog\/[^/]+$/.test(path)) return "portfolio:" + path.split("/").pop();
  return `${url.hostname.replace(/^www\./, '')}${path}`;
}

export async function technicalWriting({ excludeFeatured = false } = {}): Promise<WritingRow[]> {
  const local = (await publishedPosts()).map(post => ({
    title: post.data.title,
    href: sitePath(`/blog/${post.id}/`),
    published: post.data.published.toISOString(),
    source: 'Portfolio blog',
    format: post.data.format ?? 'Post', tags:post.data.tags, excerpt:post.data.takeaway ?? post.data.description
  }));
  const external = snapshot.entries
    .filter(entry => externalSources.has(entry.source) && Number.isFinite(Date.parse(entry.published)) && Date.parse(entry.published) <= Date.now())
    .map(entry => ({ title: entry.title, href: entry.url, published: entry.published, source: entry.source, format: entry.source === 'Medium' ? 'Essay' : 'Short post', tags:entry.tags, excerpt:entry.excerpt }));
  // Preserve curated URLs and labels when the same article is also in a feed.
  const featured = new Set(excludeFeatured ? featuredWriting.map(post => articleKey(sitePath(post.path))) : []);
  const unique = new Map<string, WritingRow>();
  const now = Date.now();
  for (const post of [...local, ...archivedPicks, ...external]) {
    const key = articleKey(post.href);
    const date = Date.parse(post.published);
    if (!Number.isFinite(date) || date > now || featured.has(key)) continue;
    const existing = unique.get(key);
    if (!existing) unique.set(key, post);
    else unique.set(key, {...existing, tags:[...new Set([...(existing.tags ?? []), ...(post.tags ?? [])])], excerpt:existing.excerpt || post.excerpt});
  }
  return [...unique.values()].sort((a, b) => Date.parse(b.published) - Date.parse(a.published) || a.title.localeCompare(b.title, 'en'));
}

export const delayedTechnicalSources = snapshot.sources
  .filter(source => externalSources.has(source.name) && source.status !== 'fresh')
  .map(source => source.name);
