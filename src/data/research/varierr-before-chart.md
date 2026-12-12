I wanted to know whether two AI judges disagreeing tells us something useful about which cases to send for review. On VariErr NLI, it helped compared with averaging on this split, but the improvement was uncertain and the stronger single judge still did better. I independently reran the analysis in Google Colab and matched the reference outputs. The run used archived model scores, so I did not call either judge.

## Why this benchmark

In natural language inference, a label says whether one statement follows from another, contradicts it, or cannot be determined from it. Sometimes a label is an error; sometimes more than one interpretation is defensible. [VariErr NLI](https://aclanthology.org/2024.acl-long.123/) distinguishes those cases. A useful review rule should surface annotation errors without treating every defensible minority interpretation as a mistake.

## What I reproduced

The replay joins the [public annotations](https://huggingface.co/datasets/mainlp/varierr) to [published GPT-3.5-turbo and GPT-4-1106-preview scores](https://github.com/mainlp/VariErr-NLI/tree/b2cbdd3bc3ca2a618fc16ac078f471623152c923/predictions). I checked the replay against the reference for 878 candidate labels across 500 items. Cases sharing the same premise stayed on the same side of the development and test split.

## What I saw in the development data

Before comparing review rules, I broke down error rates by NLI label, plotted the two judges’ scores against each other, and compared score gaps for benchmark errors and non-errors. Of the 527 development labels, **36 of 132 contradiction labels (27%)** were marked as errors, versus **25 of 153 entailment labels (16%)** and **10 of 242 neutral labels (4%)**. The median judge gap was **0.20** for benchmark errors and **0.125** for other labels, but both groups spanned the full 0–1 range. These are patterns in the development data, not thresholds or results from the holdout.

## The held-out comparison

The comparison asks which labels a rule would send for review. Two rules use one historical judge each. The other two fit a simple model on the development cases: one uses the mean judge score; the other uses the mean plus the absolute gap between the scores. Every rule sends 70 of 351 held-out labels to review, leaving 281 unreviewed. The outcome is how many benchmark-labeled errors remain in those 281, not how many errors a human reviewer would fix.
