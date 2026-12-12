## What the result changed for me

Adding the gap left **29 errors**, compared with **36** for the mean and **27** for GPT-4 alone. The difference from averaging was **−2.49 percentage points**; the paired 95% interval, resampling premise groups with the test queues fixed, was **−5.24 to +0.25 points**. I treat that as a lead rather than a reliable win.

The gap rule sent **30 of 182** labels retained on ambiguous items to review, compared with **39** for the mean. For strict minority labels that the benchmark retained, the counts were **22 of 65** and **24 of 65**. Those are descriptions of what entered the queue. They do not establish that the minority interpretations were independently verified as true, or that a different queue would lead to better human review.

## Where I stopped tuning

I stopped tuning against this holdout. The study uses two historical judges from the same provider and a benchmark selected for disagreement. It does not measure whether a judge changes its answer when rerun, how well a human reviewer resolves a flagged case, or what happens in production.

The [original paper and judge prompt](https://aclanthology.org/2024.acl-long.123.pdf#page=13) document how the archived scores were generated.

## Fresh model inference: in progress

I started running fresh inference with a few open-weight models available through OpenRouter. Some attempts were rate-limited or returned unusable outputs. The pilot uses a joint scoring prompt, which differs from the paper’s sequential scoring prompt, so a direct comparison would mix prompt and model effects. These runs are separate from the archived-score replay above. I’ll share the results once the experiment is complete.
