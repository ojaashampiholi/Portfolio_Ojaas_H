---
title: "The Best Model on Paper Can Build the Wrong Review Queue"
seoTitle: "AUROC vs. Precision at K for ML Review Queues"
description: "A 10-alert example shows why the model with higher AUROC can be worse at the top of a review queue, and how to evaluate it at the team’s actual capacity."
takeaway: "Use precision at K when a team can act on only its first K alerts, and AUROC to assess ranking across the whole list. In this worked example, Model B puts two real issues in the first two slots and Model A puts none. That does not tell us whether reviewers resolve those issues."
published: 2026-12-20T23:42:08+05:30
draft: false
tags: [ML evaluation, AUROC, Precision at K, Ranking]
format: Field note
next:
  label: See how I evaluated customer segmentation at Samsung
  path: /work/customer-intelligence/#retailer-segmentation
related:
  - label: How judge disagreement changes a review queue
    path: /blog/varierr-judge-disagreement/
  - label: How I think about measuring a coding-agent pilot
    path: /blog/coding-agent-pilot-scorecard/
---

Suppose a support team can investigate only two alerts before the end of a shift. Ten come in. Three point to real problems, but the team doesn’t know which ones yet. The model has one job: put the alerts most worth investigating at the top.

Now imagine you’re choosing between two models. One has a better score across the whole list. The other puts two real problems in front of the team. Which would you ship?

## What the team actually sees

I used a deliberately small example so you can check the result without a notebook. Both models rank the same ten alerts. The only thing that changes is where the three real issues land.

- **Model A:** Neither of the **first two alerts** is a real issue. The three real issues are at ranks 3, 4 and 5. AUROC: **0.714**.
- **Model B:** Both of the **first two alerts** are real issues. The three real issues are at ranks 1, 2 and 10. AUROC: **0.667**.

With two reviews, I’d pick Model B in this example. Its **precision at 2** is 2 out of 2: both alerts the team sees are real. Model A’s is 0 out of 2. [Precision at *k*](https://proceedings.mlr.press/v37/kar15.html) is simply the fraction of the first *k* results that are relevant. The important part is picking a *k* that reflects how much work the team can actually do.

Give the same team time to review five alerts, though, and I’d pick Model A. It surfaces all three real issues. Model B still surfaces only two. Neither model changed. The amount of work the team could take on did.

## Why AUROC picked Model A

[AUROC](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_auc_score.html) looks past the first two slots. Think of it as pairing each real issue with each false alarm and asking which one the model ranked higher. With three real issues and seven false alarms, there are 21 such pairs. Model A gets 15 right; Model B gets 14 right.

So AUROC wasn’t wrong. If you care about ordering across the whole list, it tells you something useful. It just doesn’t give the first two slots special weight. In this example, I’d use it to understand the ranking overall, not to decide which queue the team works.

## What I’d check before rolling it out

I’d start with a real shift: how many alerts does the team typically finish reviewing? Then I’d replay both rankings on a later period, compare them with the current queue, and report how many real issues each approach surfaces at that capacity. I’d check a quieter shift and a busier one too. If missing a severe issue matters more than missing a routine one, I’d report those misses separately instead of letting one count hide the difference.

There’s also a line I wouldn’t cross with offline results. A model can put a real issue in front of someone. That doesn’t tell us whether they catch it, act in time, or resolve it. I used the same distinction in my [VariErr benchmark replay](https://ojaashampiholi.github.io/Portfolio_Ojaas_H/blog/varierr-judge-disagreement/): I measured which errors a review rule surfaced, not whether human review fixed them.

The question I’d put at the top of a model review isn’t “Which score went up?” It’s **“What can the team act on, and what can’t we afford to miss?”**

<details>
<summary>Reproduce the 10-alert example (Python, no dependencies)</summary>
<p>Each list runs from highest to lowest score. A 1 marks a real issue; a 0 marks a false alarm. There are no score ties.</p>

```python
rankings = {
    "A": [0, 0, 1, 1, 1, 0, 0, 0, 0, 0],
    "B": [1, 1, 0, 0, 0, 0, 0, 0, 0, 1],
}

for model, labels in rankings.items():
    pairs = correct = 0
    for i, label in enumerate(labels):
        if label == 1:
            for j, other in enumerate(labels):
                if other == 0:
                    pairs += 1
                    correct += i < j
    print(model, "AUROC:", round(correct / pairs, 3))
    for k in (2, 5):
        hits = sum(labels[:k])
        print(f"  top {k}: {hits} issues, precision {hits}/{k}")
```

</details>
