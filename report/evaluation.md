# Local PS-01 evaluation

## Official checker

- Organiser five-case sample: **PASSED**, deterministic output, **100.0 / 100**.
- Submission's 100 generated cases: **PASSED**, deterministic output, **100.0 / 100**.
- Unit tests: **8 / 8 passed**.

## Generated 100-case score components

| Metric | Result |
|---|---:|
| Over-lending rate | 0.0% |
| Under-lending rate | 0.0% |
| Lower-bound coverage | 100.0% |
| Degradation penalty | 0.0% |
| Short-history MAPE (1-2 months) | 0.0% |
| Long-history MAPE (5-6 months) | 0.88% |

Observation-length coverage was 100% for each of the six durations. There were 17 cases for each of months 1-4 and 16 cases for months 5-6.

Five additional 500-case seed sweeps using the same synthetic generator family also showed 0% over-lending, 0% under-lending and 100% lower-bound coverage. Their average stable-income MAPE ranged from approximately 0.45% to 0.48%.

## Interpretation

These results establish that the implementation runs, writes the required output, is deterministic and performs consistently on the generator's own assumptions. They do **not** establish expected performance on organisers' hidden cases, other teams' cases or real bank statements. The simulator and estimator share transparent profile assumptions; more independent narration, transaction-linkage and cash-income variants are needed for stronger generalization testing.
