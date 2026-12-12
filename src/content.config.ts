import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { glob } from 'astro/loaders';

const writing = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/writing' }),
  schema: ({ image }) => z.object({
    title: z.string().trim().min(1),
    seoTitle: z.string().trim().min(1).optional(),
    description: z.string().trim().min(1),
    published: z.coerce.date(),
    updated: z.coerce.date().optional(),
    draft: z.boolean().default(true),
    tags: z.array(z.string()).default([]),
    format: z.enum(['Experiment', 'Field note', 'Case study']).optional(),
    next: z.object({
      label: z.string().trim().min(1),
      path: z.string().regex(/^\/(?:[a-z0-9-]+\/)*(?:#[a-z0-9-]+)?$/i),
    }).optional(),
    shareImage: z.object({
      src: image(),
      alt: z.string().trim().min(1),
    }).optional(),
  }).refine(post => !post.updated || post.updated >= post.published, {
    path: ['updated'], message: 'Update date must not precede publication.',
  }),
});

export const collections = { writing };
