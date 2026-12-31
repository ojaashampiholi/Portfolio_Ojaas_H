---
title: "Can Sampling Make a Recommender Look Better Than It Is?"
seoTitle: "How Sampled Candidates Inflate Recommender Hit@10"
description: "A controlled MovieLens 100K experiment compares the same rankers across full and sampled candidate sets to show how evaluation design changes Hit@10."
published: 2026-12-31T11:11:00+05:30
draft: false
tags: [Recommender systems, Ranking evaluation, Offline experiments]
format: Experiment
related:
  - label: "AUROC vs. Precision at K for ML Review Queues"
    path: /blog/auroc-vs-precision-at-k/
---

A recommendation model places a movie that a viewer later rated highly in its top ten results 59% of the time. The same model, tested differently, succeeds only 13% of the time.

Nothing about the model changed. The evaluation changed the number of movies it had to rank.

Recommendation systems are often compared using sampled candidates because ranking the entire catalogue for thousands or millions of users can be expensive. Sampling makes evaluation faster, but it also changes the task being measured.

I wanted to see how much this decision could influence the results of a small, controlled experiment.

## What is Hit@10?

Imagine a streaming service recommends ten movies to each of five viewers. We know one movie each viewer later rated highly, but we hide those ratings from the model during training. If three viewers have that particular movie among their ten recommendations, the model scores three hits out of five, or **60% Hit@10**.

Hit@10 measures whether the known relevant item appears anywhere in the top ten. It does not tell us whether the viewer liked all ten recommendations, nor whether the target was first or tenth. Our experiment uses one held-out target per viewer: a movie the viewer rated four or five stars after the training period. The candidate set is simply the collection of movies the model is allowed to consider.

## The question behind the experiment

Suppose two teams report Hit@10 for different recommendation models. One ranks every eligible item, while the other ranks a known relevant item against 99 randomly selected alternatives. Can we compare their results?

Not directly. One competes against the entire eligible catalogue, the other against only 100 items including the target.

The more interesting question is whether evaluating both models with the same sampled candidates preserves their relative ordering. If the ranking changes when we change the candidate set, the evaluation protocol could influence which model a team chooses to deploy.

To investigate this, I held the models, test users, target items and scoring functions constant. The only experimental variable was how many alternative movies each model had to rank.

## Experiment setup

<table class="replay-results">
  <thead><tr><th scope="col">Component</th><th scope="col">Configuration</th></tr></thead>
  <tbody>
    <tr><th scope="row">Dataset</th><td>MovieLens 100K, 100,000 ratings from 943 users</td></tr>
    <tr><th scope="row">Environment</th><td>Python 3, NumPy 2.3.5</td></tr>
    <tr><th scope="row">Training and test split</th><td>79,999 earlier ratings / 20,001 later ratings</td></tr>
    <tr><th scope="row">Positive feedback</th><td>Rating of 4 or 5 stars</td></tr>
    <tr><th scope="row">Rankers</th><td>Global popularity and item-based cosine similarity</td></tr>
    <tr><th scope="row">Primary metric</th><td>Hit@10</td></tr>
    <tr><th scope="row">Candidate sets</th><td>Full eligible catalogue, 500, 100 and 20 items</td></tr>
    <tr><th scope="row">Sampling</th><td>Uniform without replacement; 20 deterministic seeds</td></tr>
    <tr><th scope="row">Evaluated users</th><td>94 of 290 with a positive held-out target</td></tr>
  </tbody>
</table>

I used the public [MovieLens 100K dataset](https://grouplens.org/datasets/movielens/100k/) from GroupLens. The two rankers are deliberately simple. Popularity ranks movies by the number of positive training ratings. Item cosine compares movies by the overlap in who rated them positively, normalised for their popularity. A candidate's score is its average similarity to movies that the viewer rated positively during training.

Simple models make the sampling effect easier to isolate.

## How I ran the experiment

1. **Split the data by time.** I used a single global timestamp, assigning ties at the cutoff to the test period. Both rankers use training ratings exclusively. This avoids training on interactions that happen after the evaluation cutoff.

2. **Define the prediction target.** For each user, I selected the first positive rating after the cutoff. This gives each eligible user one known positive target. I excluded 193 users without positive training history and three whose target movie was absent from the training catalogue. That left 94 users for comparison.

3. **Establish the full-catalogue baseline.** For each user, I ranked every movie in the training catalogue that the user had not rated before the cutoff. The median candidate set contained about 1,459 movies. Ties in model scores were resolved by ascending movie ID.

4. **Repeat with sampled candidates.** I retained the same held-out target and sampled 19, 99 or 499 other eligible movies without replacement. The target was never sampled out. Both rankers received the same alternatives for each user, sample size and seed.

5. **Compare under identical conditions.** I measured Hit@10, which records whether the target appears among the top ten, then averaged across the same users. For sampled evaluations, I averaged results across 20 deterministic seeds instead of reporting the best run.

Neither model was retrained for the smaller candidate sets.

## Results: same models, different candidate sets

<table class="replay-results">
  <thead><tr><th scope="col">Candidates per user</th><th scope="col">Popularity Hit@10</th><th scope="col">Item cosine Hit@10</th></tr></thead>
  <tbody>
    <tr><th scope="row">Full eligible catalogue</th><td>12.8%</td><td>4.3%</td></tr>
    <tr><th scope="row">500</th><td>23.8%</td><td>8.9%</td></tr>
    <tr><th scope="row">100</th><td>58.9%</td><td>39.0%</td></tr>
    <tr><th scope="row">20</th><td>94.6%</td><td>92.8%</td></tr>
  </tbody>
</table>

<figure style="margin:1.25rem 0">
  <picture>
    <source media="(max-width: 600px)" srcset="../../images/movielens-ranking/movielens-hit-at-10-mobile.png" width="1170" height="1995">
    <img src="../../images/movielens-ranking/movielens-hit-at-10.png" alt="Grouped horizontal bars compare popularity and item cosine Hit@10 at four candidate-set sizes. Popularity: 12.8%, 23.8%, 58.9%, 94.6%; item cosine: 4.3%, 8.9%, 39.0%, 92.8%." width="1550" height="1302" loading="lazy" decoding="async">
  </picture>
  <figcaption style="margin-top:0.65rem; font-size:0.92rem; line-height:1.5"><strong>Figure 1. Hit@10 by candidate-set size.</strong> The teal bars represent popularity and the rust bars represent item cosine. A longer bar means the target appeared in the top ten for a larger share of users. Each row uses the same candidates for both models.</figcaption>
</figure>

With the full catalogue, popularity placed the held-out target in its top ten for 12 of 94 users. Item cosine did so for four.

At 100 candidates, popularity's score rose from 12.8% to 58.9%, an increase of approximately 46 percentage points without a change to the model. At 20 candidates, both methods appeared to perform exceptionally well.

Notice how the bars lengthen down the chart, then nearly converge in the final row. Popularity led item cosine by about 8.5 percentage points in the full-catalogue evaluation, around 19.9 points with 100 candidates, and only 1.8 points with 20 candidates.

The average model ordering did not reverse. However, at 20 candidates, item cosine overtook popularity in two of the 20 sampling runs. Reporting just one of those runs could have produced a different model selection from the full-catalogue comparison.

## Why does this happen?

Consider a hypothetical target ranked 100th among 1,500 eligible movies. There are 99 items ahead of it.

If we randomly select 99 of the other 1,499 movies, the expected number of those higher-ranked items in the sample is:

`99 × (99 / 1499) ≈ 6.5`

<figure style="margin:1.25rem 0">
  <picture>
    <source media="(max-width: 600px)" srcset="../../images/movielens-ranking/sampled-rank-explainer-mobile.png" width="1170" height="1872">
    <img src="../../images/movielens-ranking/sampled-rank-explainer.png" alt="Hypothetical example: a target ranked 100th among 1,500 movies has 99 alternatives ahead. A uniform sample of 99 alternatives contains an expected 6.54 ahead and 92.46 below, giving an expected target rank of 7.54 when included." width="1550" height="1271" loading="lazy" decoding="async">
  </picture>
  <figcaption style="margin-top:0.65rem; font-size:0.92rem; line-height:1.5"><strong>Figure 2. How a smaller candidate set changes rank (hypothetical example).</strong> The top panel shows all 1,500 movies, with 99 ahead of the target. The second panel shows the expected composition of a random sample of 99 alternatives: around 6.54 ahead and 92.46 below. Including the target gives an expected rank of 7.54.</figcaption>
</figure>

Read those decimal values as averages across many possible samples, not fractions of actual movies in one sample. A single sampled list has an integer rank. An expected rank of 7.54 does not guarantee a top-ten hit, but illustrates why one becomes much more plausible.

A ranking metric is sensitive to the competition presented to the model. Remove enough of that competition and an otherwise mediocre position can look impressive.

Krichene and Rendle examined this problem formally in [On Sampled Metrics for Item Recommendation](https://research.google/pubs/on-sampled-metrics-for-item-recommendation/) (KDD 2020), showing that sampled ranking metrics can fail to preserve model comparisons even in expectation. My experiment is an independent illustration of the issue, not a reproduction of their reported experiments.

## What this does not tell us

The results have important limitations. MovieLens ratings are historical observations, not exhaustive judgments of every movie a user might enjoy. Unrated movies are alternatives, not confirmed negative examples.

The temporal split also excludes many users without positive training history. The findings therefore apply to these 94 eligible users, not all MovieLens users or all recommendation systems. Both rankers are intentionally basic, and random candidate samples are not necessarily representative of the more challenging alternatives a production retrieval service would return.

Finally, this is an offline experiment. Neither Hit@10 nor the difference between its sampled and full-catalogue versions establishes that customer engagement, retention or revenue would change.

## What I would require in a ranking review

When comparing ranking models, I would record:

- The population, target definition and full eligible candidate set.
- The sampling method, sample size, seeds and evaluated user count.
- A simple baseline evaluated under the same conditions.
- Results across different candidate-set sizes, not just the most convenient protocol.
- Where practical, exact full-catalogue metrics or a separate evaluation using the actual production retrieval candidates.

If a team needs sampled evaluation for frequent iteration, that is a reasonable engineering trade-off. I would use a consistent protocol and periodically check whether the conclusions survive a more complete evaluation before deciding which model to ship.

The lesson is not to avoid every sampled metric. It is to avoid mistaking a change in evaluation difficulty for an improvement in the model.

For a related example of choosing a ranking metric around a real decision, read [AUROC vs. Precision at K for ML Review Queues](https://ojaashampiholi.github.io/Portfolio_Ojaas_H/blog/auroc-vs-precision-at-k/).

*Data credit: F. Maxwell Harper and Joseph A. Konstan, The MovieLens Datasets: History and Context (2015), [DOI](https://doi.org/10.1145/2827872). The experiment uses a reproducible Python script and aggregate results; raw data is not redistributed.*
