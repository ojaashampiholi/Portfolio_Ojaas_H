import { projects } from "./profile";
import { sitePath } from "./paths";

export const industryHref = `${sitePath("/work/")}#industry`;
export const researchHref = `${sitePath("/writing/")}#research`;

// Curated from the existing writing feed, intentionally pinned so a
// refresh of recent posts does not change or remove this entry point.
export const evaluationEssay = {
  "title": "Your Agent Passed the Benchmark. Should You Ship It?",
  "url": "https://ojaashampiholi.medium.com/your-agent-passed-the-benchmark-should-you-ship-it-92cd8e613874",
  "excerpt": "A production-readiness review for capability, permissions, evidence, and safe failure"
};
export const litlens = projects.find(project => project.slug === "litlens")!;
