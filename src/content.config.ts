import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { glob } from 'astro/loaders';

const readingLink = z.object({
  label: z.string().trim().min(1),
  path: z.string().regex(/^\/(?:[a-z0-9-]+\/)*(?:#[a-z0-9-]+)?$/i),
});

const writing = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/writing' }),
  schema: ({ image }) => z.object({
    title: z.string().trim().min(1),
    seoTitle: z.string().trim().min(1).optional(),
    description: z.string().trim().min(1),
    takeaway: z.string().trim().min(1).max(280).optional(),
    published: z.coerce.date(),
    updated: z.coerce.date().optional(),
    draft: z.boolean().default(true),
    tags: z.array(z.string()).default([]),
    format: z.enum(['Benchmark replay', 'Experiment', 'Field note', 'Case study']).optional(),
    next: readingLink.optional(),
    related: z.array(readingLink).max(3).default([]),
    shareImage: z.object({
      src: image(),
      alt: z.string().trim().min(1),
    }).optional(),
  }).refine(post => !post.updated || post.updated >= post.published, {
    path: ['updated'], message: 'Update date must not precede publication.',
  }),
});

export const collections = { writing };
