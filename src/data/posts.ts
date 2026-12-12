import {getCollection} from 'astro:content';
export async function publishedPosts(){return (await getCollection('writing',p=>!p.data.draft && p.data.published.getTime()<=Date.now())).sort((a,b)=>b.data.published.getTime()-a.data.published.getTime());}
export const formatDate=(date:Date)=>new Intl.DateTimeFormat('en',{year:'numeric',month:'long',day:'numeric',timeZone:'UTC'}).format(date);

// A reading-time estimate for prose; snippets, tables, and figures vary.
export function readingMinutes(body = '') {
  const prose = body.replace(/```[\s\S]*?```/g, ' ')
    .replace(/!\[[^\]]*\]\([^)]*\)/g, ' ')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/<[^>]+>/g, ' ');
  return Math.max(1, Math.ceil((prose.match(/[\p{L}\p{N}]+(?:['’–-][\p{L}\p{N}]+)*/gu)?.length ?? 0) / 220));
}
