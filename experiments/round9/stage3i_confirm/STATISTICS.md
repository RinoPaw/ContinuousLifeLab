# Paired confirmation statistics

Differences are first minus second. Percentile 95% paired seed bootstrap (10000 resamples); exact two-sided sign test with ties excluded. Survival uses exact McNemar on discordant pairs. No multiplicity adjustment; uncertainty descriptive.

| Load | First vs second | Outcome | Mean difference | 95% CI | Positive/negative/tie | Exact p |
|---:|---|---|---:|---|---|---:|
| 0.0 | bank_interrupt vs reset_interrupt | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | bank_interrupt vs reset_interrupt | burden | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | bank_interrupt vs reset_interrupt | wrong | -0.31741667 | [-0.35864687, -0.27850000] | 0/20/0 | 0.000002 |
| 0.0 | bank vs reset | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | bank vs reset | burden | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | bank vs reset | wrong | -0.31741667 | [-0.36083437, -0.27693542] | 0/20/0 | 0.000002 |
| 0.0 | bank_interrupt vs bank | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | bank_interrupt vs bank | burden | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | bank_interrupt vs bank | wrong | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | reset_interrupt vs reset | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | reset_interrupt vs reset | burden | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | reset_interrupt vs reset | wrong | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.004 | bank_interrupt vs reset_interrupt | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.004 | bank_interrupt vs reset_interrupt | burden | -0.00703346 | [-0.00956656, -0.00469502] | 3/16/1 | 0.004425 |
| 0.004 | bank_interrupt vs reset_interrupt | wrong | -0.30812500 | [-0.35679219, -0.25526875] | 0/19/1 | 0.000004 |
| 0.004 | bank vs reset | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.004 | bank vs reset | burden | -0.00683591 | [-0.00914998, -0.00457615] | 2/17/1 | 0.000729 |
| 0.004 | bank vs reset | wrong | -0.30372917 | [-0.35572969, -0.25233125] | 0/19/1 | 0.000004 |
| 0.004 | bank_interrupt vs bank | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.004 | bank_interrupt vs bank | burden | -0.00029847 | [-0.00090083, 0.00032349] | 2/6/12 | 0.289062 |
| 0.004 | bank_interrupt vs bank | wrong | -0.00875000 | [-0.02916667, 0.01209375] | 2/7/11 | 0.179688 |
| 0.004 | reset_interrupt vs reset | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.004 | reset_interrupt vs reset | burden | -0.00010092 | [-0.00050537, 0.00020259] | 4/2/14 | 0.687500 |
| 0.004 | reset_interrupt vs reset | wrong | -0.00435417 | [-0.01362500, 0.00425000] | 2/4/14 | 0.687500 |
