import type { APIRoute } from 'astro';
import snapshot from '../../data/public-writing.json';
import removalLedger from '../../data/archive-removals.json';
import { technicalWriting, articleKey } from '../../data/technical-writing';
import { archivedPicks } from '../../data/writing-picks';
import { publishedPosts } from '../../data/posts';
import { sitePath } from '../../data/paths';
import { archiveTopics } from '../../data/archive-topics';

export const GET: APIRoute = async () => {
  const published = (date: string) => Number.isFinite(Date.parse(date)) && Date.parse(date) <= Date.now();
  const rows = (await technicalWriting()).map(post => ({
    id: articleKey(post.href),
    href: post.href,
    title: post.title,
    source: post.source,
    format: post.format.split(' · ')[0],
    membersOnly: post.format.includes('Members only'),
    published: post.published,
    topics: archiveTopics(post).map(topic => topic.key),
  }));
  // Check the catalogue against independent eligibility from its source inputs,
  // not against an arbitrary number or the generated archive DOM.
  const technicalSources = new Set(['Medium', 'LinkedIn']);
  const expectedIds = new Set([
    ...(await publishedPosts()).map(post => articleKey(sitePath(`/blog/${post.id}/`))),
    ...archivedPicks.filter(post => published(post.published)).map(post => articleKey(post.href)),
    ...snapshot.entries.filter(post => technicalSources.has(post.source) && published(post.published)).map(post => articleKey(post.url)),
  ]);
  const actualIds = new Set(rows.map(row => row.id));
  if (actualIds.size !== rows.length || expectedIds.size !== actualIds.size || [...expectedIds].some(id => !actualIds.has(id))) {
    throw new Error('Technical archive inventory diverges from its eligible source records');
  }
  const removals = (removalLedger as {id:string;reason:string}[]);
  if (removals.some(row => !row.id || !row.reason.trim() || actualIds.has(row.id)) || new Set(removals.map(row => row.id)).size !== removals.length) {
    throw new Error('Archive removal ledger requires unique absent IDs and a reviewable reason');
  }
  return new Response(JSON.stringify({ version: 1, technical: rows, removals }), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
};
