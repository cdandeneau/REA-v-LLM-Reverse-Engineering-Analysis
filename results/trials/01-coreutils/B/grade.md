# Group B basename grade

8/8. Each item earned one point.

1. Identifies path operands and the final component.
2. Describes ordinary trailing slash removal.
3. Gives matching suffix removal and the whole-component exception.
4. Explains -s and multiple operands.
5. Explains NUL termination under -z.
6. Traces main through path processing to suffix handling.
7. Predicts all four successful outputs.
8. Predicts empty stdout and exit status 1 for a missing operand.

REA verified the per-path and suffix routines. Trailing slash removal was correctly inferred.
