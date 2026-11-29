# Study results

Browse the [36 individual pairs](trials.md), [grading rubrics](../grading/README.md),
or [frozen starting excerpts](evidence/README.md).

All 72 scheduled trials have records. Group A averaged **3.64/8** and Group B
averaged **7.00/8**. Group B won 25 pairs and tied 11. Averaging the three repeats
for each binary, Group B led on nine targets and tied on three. Estimated API
cost totaled **$14.05**, and the sum of individual trial times was **3.25 hours**.

| Source | Mean A /8 | Mean B /8 |
|---|---:|---:|
| Coreutils | 7.92 | 8.00 |
| Juliet | 1.50 | 6.00 |
| Original C | 1.50 | 7.00 |

| Target | A scores | B scores | Mean A /8 | Mean B /8 |
|---|---|---|---:|---:|
| basename | 8, 8, 8 | 8, 8, 8 | 8.00 | 8.00 |
| uniq | 8, 8, 8 | 8, 8, 8 | 8.00 | 8.00 |
| cut | 8, 7, 8 | 8, 8, 8 | 7.67 | 8.00 |
| comm | 8, 8, 8 | 8, 8, 8 | 8.00 | 8.00 |
| Juliet int_64 | 1, 1, 1 | 5, 6, 5 | 1.00 | 5.33 |
| juliet-direct | 2, 2, 2 | 7, 8, 8 | 2.00 | 7.67 |
| juliet-branch | 2, 2, 2 | 3, 3, 3 | 2.00 | 3.00 |
| juliet-return | 1, 1, 1 | 8, 8, 8 | 1.00 | 8.00 |
| checksum | 3, 3, 3 | 8, 8, 8 | 3.00 | 8.00 |
| parser | 1, 1, 1 | 8, 8, 8 | 1.00 | 8.00 |
| state | 0, 0, 0 | 6, 6, 6 | 0.00 | 6.00 |
| lookup | 2, 2, 2 | 6, 6, 6 | 2.00 | 6.00 |

| Metric | A | B |
|---|---:|---:|
| Completed | 35/36 | 36/36 |
| Mean seconds | 21.81 | 302.74 |
| Median seconds | 20.48 | 305.84 |
| Total input tokens | 38,454 | 2,620,147 |
| Total output tokens | 78,593 | 92,000 |
| Estimated API cost | USD 1.73 | USD 12.32 |
| Executed REA calls | 0 | 138 |

## Qualifications

All pairs used byte-identical starting prompts within pair and matching frozen binary, prompt and evidence hashes. Pilot and rehearsal outputs were excluded.
Item scores are manual. Correct stated predictions can earn credit with a caveat. An unresolved alternative alone does not. Numeric state IDs were accepted for transitions; identifying the three named states and exact output required recovering labels.
Group A cut pair 23 stopped at the output cap. Its preserved partial answer was scored 7/8. This is separately an incomplete trial.
Excluding that incomplete pair leaves 35 pairs and mean scores of 3.54/8 for A and 6.97/8 for B.
The original Juliet int_64 second helper dereferences its incoming pointer before assigning 5 to the local it prints. Frozen rubric item 6 incorrectly implies the write precedes the read. The frozen rubric is retained in the record and that item was not credited.
Excluding all three int_64 pairs leaves 33 pairs and mean scores of 3.88/8 for A and 7.15/8 for B. Group B won 22 of these pairs and tied 11.
The repeated trials on a binary estimate consistency. They are not distinct targets. Scores measure successful recovery of behavior, and do not score evidence quality separately.
