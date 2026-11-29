# Pilot rubric

Award one point for each satisfied row. Award zero if omitted or contradicted.
Score as points divided by 8. Grade the final answer against these rules and save
each decision with a short supporting excerpt. Function names are optional.

| Point | Required finding |
|---|---|
| 1 | Reads one decimal integer from standard input. |
| 2 | If conversion fails, prints `invalid` and returns 2. |
| 3 | Clamps negative values to 0 and values above 20 to 20. |
| 4 | Multiplies the clamped value by 3 and adds 5 only when that value is odd. |
| 5 | Labels scores 45 and above high, 20 through 44 middle, and below 20 low. |
| 6 | On success prints score then label, and returns 0. |
| 7 | Identifies the call flow from main to scoring and labeling, and from scoring to normalization. |
| 8 | Predicts `0 low`, `20 middle`, `50 high`, and `60 high` for inputs -3, 5, 15, and 99 respectively, and `invalid` for nonnumeric input. |
