# Evaluation

## Why evaluate
Language model output varies between runs, so a single good demo proves little. A fixed set of test questions shows whether a change made the system better or worse.

## Recall at k
Recall at k is the share of questions whose correct passage appears in the first k results. If the passage is not retrieved, the model cannot use it, so recall is the first number to check.

## Mean reciprocal rank
Mean reciprocal rank averages one divided by the position of the first correct result. A correct passage in first place scores 1, in second place 0.5, and a missing one scores 0.

## Groundedness
An answer is grounded when every claim is supported by the supplied sources. A grounded answer can still be wrong if the source is wrong.

## Judging with a model
A second model can grade answers against a rubric. Model judges tend to prefer longer answers, so their scores should be compared with human ratings on a sample before they are trusted.

## Regression tests
Every failure found in use should become a test case. The set then grows to cover the mistakes that matter to real users.
