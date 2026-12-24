---
title: "Did the Coding Agent Help Us Finish More Work?"
seoTitle: "How to Measure Coding Agent Productivity"
description: "A four-metric scorecard for a coding agent pilot: track shipped work, review wait, and rework instead of relying on pull-request counts."
takeaway: "Measure work started, work shipped, review wait and rework. If a coding agent increases starts without increasing shipments, investigate the delivery bottleneck before expanding the pilot."
published: 2026-12-23T11:11:00+05:30
draft: false
tags: [Coding agents, Engineering productivity, AI pilot evaluation]
format: Field note
next:
  label: See how model scores can mislead a review queue
  path: /blog/auroc-vs-precision-at-k/
related:
  - label: How a fixed review budget changes an AI evaluation
    path: /blog/varierr-judge-disagreement/
  - label: My applied ML leadership and delivery examples
    path: /work/#industry
---

A team switches on a coding agent. A month later, more tickets have a pull request attached. The demo looks good. But if the same number of changes reached users, what exactly got faster?

I wouldn’t call that a failed pilot. I also wouldn’t renew it on the strength of the pull-request count. I’d look for where the extra work went. If it’s waiting for a reviewer, the agent may have sped up writing code without speeding up delivery. Those are different results, and they call for different decisions.

## Faster to start isn’t faster to finish

A [randomized study of quantitative social scientists](https://www.anthropic.com/research/social-science-rct) gives a useful example. Researchers offered access to Claude Code started 14% more empirical projects than the control group. But the study found no clear increase in papers submitted or posted over six months. The authors noted that participants still cited data availability and writing as barriers.

That’s not a result about software teams, and six months may not be long enough to see more papers. It does show why I’d be careful with a metric that stops at the point where the tool does its work. A project started is real progress. It’s just not the same thing as a project finished.

## The four numbers I’d put on a pilot scorecard

Before anyone starts using the tool, I’d agree on what counts as finished. For a product team, that might be a change available to customers. For an internal data team, it might be a fix deployed and verified by the people who use the pipeline. A merged pull request is a useful milestone, but it isn’t always the finish line.

Then I’d track four things:

- **Work started:** Count comparable tickets that enter active development. This tells you whether the team is taking on more work.
- **Work shipped:** Count those that reach the agreed finish line. Give items started late in the pilot the same follow-up time as earlier ones.
- **Time waiting for review:** Measure from when a pull request is ready for review to the first substantive reviewer response, not an automated check.
- **Rework:** Track reopened tickets, rollbacks, or fixes attributable to shipped changes over a fixed follow-up window. Otherwise you can mistake work pushed into next week for work saved this week.

Say a team starts **20** comparable changes instead of **12**, but ships **8** in either period. In this hypothetical example, if we only count shipments from the work started in each period, that leaves **12** unfinished rather than **4**. If review wait rose too, I’d inspect that queue before rolling the tool out further. If review wait didn’t move, I’d look at what comes after review: testing, approvals, or release. The counts tell me where to look, not what caused the delay.

For a real pilot, I’d compare similar work with a team or workstream that hasn’t switched yet, if that’s practical. I’d also note changes in staffing, ticket size, and release cadence. A release freeze can make a tool look ineffective; a batch of small fixes can make it look better than it is.

The decision I’d bring to the next pilot review is simple: **Where did the time go after the code was ready?** If more useful work shipped without more rework, that’s a reason to expand. If work just moved into a longer queue, fix that constraint before paying to make the queue fill faster.
