---
title: "Can disagreement between LLM judges improve a review queue?"
seoTitle: "VariErr NLI reproduction: LLM judge disagreement"
description: "Independent VariErr NLI reproduction: compare two archived LLM judges at a fixed 20% review budget, with exploratory analysis, exact methods, and limitations."
updated: 2026-12-13T01:53:14+05:30
published: 2026-12-13T01:18:19+05:30
draft: false
tags: [LLM evaluation, Annotation disagreement, Benchmark reproduction]
format: Benchmark replay
takeaway: "At a 20% review budget, adding judge disagreement left 29 benchmark errors unreviewed, versus 36 for averaging and 27 for GPT-4 alone. The improvement over averaging was inconclusive. This archived-score replay did not test how many mistakes a human reviewer would fix."
shareImage:
  src: ./varierr-review-chart.webp
  alt: "Errors left unreviewed at the same review budget: 46 for GPT-3.5, 36 for the mean, 29 for mean plus gap, and 27 for GPT-4."
next:
  label: Read the proposed follow-up on LLM judge disagreement
  path: /research/#proposed-study
related:
  - label: Why precision at K matters at fixed reviewer capacity
    path: /blog/auroc-vs-precision-at-k/
  - label: How I evaluate coding agent productivity
    path: /blog/coding-agent-pilot-scorecard/
---

I wanted to know whether disagreement between two AI judges helps decide which cases to send for review. I independently reran the VariErr NLI analysis in Google Colab and matched the reference outputs. I used archived scores and did not call either judge.

## Why this benchmark

In natural language inference, a label says whether one statement follows from another, contradicts it, or cannot be determined from it. Sometimes a label is an error; sometimes more than one interpretation is defensible. [VariErr NLI](https://aclanthology.org/2024.acl-long.123/) distinguishes those cases. A useful review rule should surface annotation errors without treating every defensible minority interpretation as a mistake.

## What I reproduced

The replay joins the [public annotations](https://huggingface.co/datasets/mainlp/varierr) to [published GPT-3.5-turbo and GPT-4-1106-preview scores](https://github.com/mainlp/VariErr-NLI/tree/b2cbdd3bc3ca2a618fc16ac078f471623152c923/predictions). I checked the replay against the reference for 878 candidate labels across 500 items. Cases sharing the same premise stayed on the same side of the development and test split.

## What I saw in the development data

Before comparing review rules, I broke down error rates by NLI label, plotted the two judges’ scores against each other, and compared score gaps for benchmark errors and non-errors. Of the 527 development labels, **36 of 132 contradiction labels (27%)** were marked as errors, versus **25 of 153 entailment labels (16%)** and **10 of 242 neutral labels (4%)**. The median judge gap was **0.20** for benchmark errors and **0.125** for other labels, but both groups spanned the full 0–1 range. These are patterns in the development data, not thresholds or results from the holdout.

## The held-out comparison

The comparison asks which labels a rule would send for review. Two rules use one historical judge each. The other two fit a simple model on the development cases: one uses the mean judge score; the other uses the mean plus the absolute gap between the scores. Every rule sends 70 of 351 held-out labels to review, leaving 281 unreviewed. The outcome is how many benchmark-labeled errors remain in those 281, not how many errors a human reviewer would fix.

![Errors among 281 unreviewed labels: 46 for GPT-3.5 alone, 36 for the mean, 29 for mean plus gap, and 27 for GPT-4 alone.](./varierr-review-chart.webp)

<table class="replay-results">
  <caption>Benchmark errors among the 281 unreviewed labels</caption>
  <thead><tr><th scope="col">Review rule</th><th scope="col">Errors left</th></tr></thead>
  <tbody>
    <tr><th scope="row">GPT-3.5 alone</th><td>46</td></tr>
    <tr><th scope="row">Mean of both judges</th><td>36</td></tr>
    <tr><th scope="row">Mean plus disagreement</th><td>29</td></tr>
    <tr><th scope="row">GPT-4 alone</th><td>27</td></tr>
  </tbody>
</table>

## What the result changed for me

Adding the gap left **29 errors**, compared with **36** for the mean and **27** for GPT-4 alone. The difference from averaging was **−2.49 percentage points**; the paired 95% interval, resampling premise groups with the test queues fixed, was **−5.24 to +0.25 points**. I treat that as a lead rather than a reliable win.

The gap rule sent **30 of 182** labels retained on ambiguous items to review, compared with **39** for the mean. For strict minority labels that the benchmark retained, the counts were **22 of 65** and **24 of 65**. Those are descriptions of what entered the queue. They do not establish that the minority interpretations were independently verified as true, or that a different queue would lead to better human review.

## Where I stopped tuning

I stopped tuning against this holdout. The study uses two historical judges from the same provider and a benchmark selected for disagreement. It does not measure whether a judge changes its answer when rerun, how well a human reviewer resolves a flagged case, or what happens in production.

The [original paper and judge prompt](https://aclanthology.org/2024.acl-long.123.pdf#page=13) document how the archived scores were generated.

## Data, methods, and reproduction

These are the inputs and checks for the **archived-score** run. The links point to the original authors’ public files.

- **Inputs:** [VariErr annotations at the pinned dataset revision](https://huggingface.co/datasets/mainlp/varierr/blob/2762826d869bf57b21ffed907c217f6dd45a91ab/varierr.json), [GPT-3.5 archived scores](https://github.com/mainlp/VariErr-NLI/blob/b2cbdd3bc3ca2a618fc16ac078f471623152c923/predictions/gpt-3.5-turbo/neg_avg_score.json), and [GPT-4 archived scores](https://github.com/mainlp/VariErr-NLI/blob/b2cbdd3bc3ca2a618fc16ac078f471623152c923/predictions/gpt-4-1106-preview/neg_avg_score.json).
- **Matching:** I kept labels proposed in round one, matched the archived keys using each explanation’s legacy item prefix plus the label’s first letter, and checked that all 878 candidate keys joined to both score files. Error labels come from the benchmark.
- **Split:** Lowercase each premise and collapse whitespace to define its group. Use one GroupShuffleSplit with a 40% group holdout and seed 42. Expect 527 development labels and 351 held-out labels, with no premise group split across them.
- **Ranking:** The files store negative average validity, so a higher score means higher review priority. Rank single judges directly. For the other two rules, fit a standard scaler and logistic regression (C=1) on development only, using either the mean score or the mean plus absolute gap. Review the 70 highest-risk held-out labels; break equal scores by the ascending SHA-256 hash of the legacy label key.
- **Uncertainty:** Use 5,000 paired premise-group bootstrap samples (seed 7326), keeping the queues fixed. A successful replay leaves 46, 36, 29, and 27 errors unreviewed for the four rules, in the order shown above. No model calls are needed for those counts.

This page documents how the replay works; it does not include a downloadable notebook.

## Fresh model inference: in progress

I started running fresh inference with a few open-weight models available through OpenRouter. Some attempts were rate-limited or returned unusable outputs. The pilot uses a joint scoring prompt, which differs from the paper’s sequential scoring prompt, so a direct comparison would mix prompt and model effects. These runs are separate from the archived-score replay above. I’ll share the results once the experiment is complete.

For a broader look at how evaluation design changes results, see [Why the Same Model Passes One Benchmark and Fails Another](https://ojaashampiholi.medium.com/why-the-same-model-passes-one-benchmark-and-fails-another-abf8d6013056).
