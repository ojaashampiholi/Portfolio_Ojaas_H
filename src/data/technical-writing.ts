import snapshot from './public-writing.json';
import { sitePath } from './paths';
import { publishedPosts } from './posts';
import { varierr } from './portfolio-paths';

export const featuredWriting = [
  {
    kind: 'Research result',
    title: varierr.title,
    href: sitePath(varierr.path),
    summary: 'Can two AI graders’ disagreement tell us what to review? In this replay, using it left fewer errors unchecked than averaging, but the gain was inconclusive and GPT‑4 alone did better.'
  },
  {
    kind: 'Practical essay',
    label: 'Medium · Technical essay',
    compactSummary: 'Four studies show how the pass rule, baseline, audit context, or reference can change what a benchmark result means.',
    title: 'Why the Same Model Passes One Benchmark and Fails Another',
    href: 'https://ojaashampiholi.medium.com/why-the-same-model-passes-one-benchmark-and-fails-another-abf8d6013056',
    summary: 'Before treating a passing benchmark as a reason to ship, check what it measured, what it compared against, and what evidence it left out.'
  }
] as const;

export type WritingRow = { title: string; href: string; published: string; source: string; format: string };
const externalSources = new Set(['Medium', 'LinkedIn']);

function articleKey(href: string): string {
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
  return `${url.hostname.replace(/^www\./, '')}${path}`;
}

export async function technicalWriting({ excludeFeatured = false } = {}): Promise<WritingRow[]> {
  const local = (await publishedPosts()).map(post => ({
    title: post.data.title,
    href: sitePath(`/blog/${post.id}/`),
    published: post.data.published.toISOString(),
    source: 'Portfolio blog',
    format: post.data.format ?? 'Post'
  }));
  const external = snapshot.entries
    .filter(entry => externalSources.has(entry.source) && Number.isFinite(Date.parse(entry.published)) && Date.parse(entry.published) <= Date.now())
    .map(entry => ({ title: entry.title, href: entry.url, published: entry.published, source: entry.source, format: entry.source === 'Medium' ? 'Essay' : 'Short post' }));
  const seen = new Set(excludeFeatured ? featuredWriting.map(post => articleKey(post.href)) : []);
  return [...local, ...external]
    .sort((a, b) => Date.parse(b.published) - Date.parse(a.published) || a.title.localeCompare(b.title, 'en'))
    .filter(post => {
      const key = articleKey(post.href);
      if (seen.has(key)) return false;
      seen.add(key);
      return true;
    });
}

export const delayedTechnicalSources = snapshot.sources
  .filter(source => externalSources.has(source.name) && source.status !== 'fresh')
  .map(source => source.name);
