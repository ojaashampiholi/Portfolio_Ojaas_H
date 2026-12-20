import type { WritingRow } from './technical-writing';

// These editorial picks are independent of the rolling feed window.
export const benchmarkEssay = {
  title: 'Why the Same Model Passes One Benchmark and Fails Another',
  href: 'https://ojaashampiholi.medium.com/why-the-same-model-passes-one-benchmark-and-fails-another-abf8d6013056',
  published: '2026-12-14T14:31:00Z',
  source: 'Medium',
  format: 'Essay',
} satisfies WritingRow;

export const archivedPicks: WritingRow[] = [
  benchmarkEssay,
  {
    title: 'Your Agent Passed the Benchmark. Should You Ship It?',
    href: 'https://ojaashampiholi.medium.com/your-agent-passed-the-benchmark-should-you-ship-it-92cd8e613874',
    published: '2026-10-12T23:16:01Z',
    source: 'Medium',
    format: 'Essay · Members only',
  },
  {
    title: 'AI Incident Reports Need to Separate Evidence From Explanation',
    href: 'https://ojaashampiholi.medium.com/ai-incident-reports-need-to-separate-evidence-from-explanation-f14c9632d286',
    published: '2026-09-22T13:11:01Z',
    source: 'Medium',
    format: 'Essay · Members only',
  },
  {
    title: 'A recommender doesn’t just learn what people want',
    href: 'https://www.linkedin.com/posts/ojaashampiholi_a-recommender-doesnt-just-learn-what-people-activity-7519759927226339328-XrAs',
    published: '2026-10-24T14:01:17Z',
    source: 'LinkedIn',
    format: 'Short post',
  },
];

export const beyondTech = {
  fiction: {
    title: 'The Things We Leave Unanswered',
    href: 'https://ojaashampiholi.substack.com/p/the-things-we-leave-unanswered',
  },
  astronomy: {
    title: 'JWST catches three possible newborn moons',
    href: 'https://ojaashampiholi.github.io/the-cosmic-notebook/posts/2026-12-11_exoplanets_storm-58-candidate-exomoons/',
  },
};
