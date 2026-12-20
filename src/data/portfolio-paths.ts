import { projects } from "./profile";
import { sitePath } from "./paths";

export const industryHref = `${sitePath("/work/")}#industry`;
export const researchHref = sitePath("/research/");

// Curated from the existing writing feed, intentionally pinned so a
// refresh of recent posts does not change or remove this entry point.
export const evaluationEssay = {
  "title": "Your Agent Passed the Benchmark. Should You Ship It?",
  "url": "https://ojaashampiholi.medium.com/your-agent-passed-the-benchmark-should-you-ship-it-92cd8e613874",
  "excerpt": "A production-readiness review for capability, permissions, evidence, and safe failure"
};
export const litlens = projects.find(project => project.slug === "litlens")!;

export const varierr = {
  path: "/blog/varierr-judge-disagreement/",
  title: "Can disagreement between LLM judges improve a review queue?",
  description: "A VariErr NLI replay and exploratory analysis: when two LLM judges disagree, does that help decide which annotation errors to review?",
};

export const reviewQueue = {
  path: "/blog/auroc-vs-precision-at-k/",
  title: "The Best Model on Paper Can Build the Wrong Review Queue",
};
