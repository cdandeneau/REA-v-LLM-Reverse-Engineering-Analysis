# Remaining seven targets

Award one point per numbered item when all parts are correct. Accept equivalent
representations of output bytes. Score each answer independently and use the
same criteria for both groups and all repetitions. Expected fixtures are
recorded in `benchmark/check_targets.py`, separate from model inputs.

## Checksum

1. Identifies exactly one command-line operand, including an empty string as valid.
2. Gives the invalid message and exit status 2 for the wrong argument count.
3. Identifies the accumulator's initial value as 1.
4. Explains iteration through each unsigned byte until the terminating NUL.
5. Gives the per-byte rule `(value * 7 + byte) mod 97`.
6. Identifies main calling the checksum helper, which calls the update helper.
7. Describes decimal output followed by a newline and status 0 on success.
8. Predicts every requested fixture output and exit status exactly.

## Parser

1. Identifies one argument containing exactly two number fields separated by a colon.
2. Explains that each field is one to three decimal digits and can have leading zeroes.
3. Explains that signs, extra characters, and empty fields are rejected.
4. Explains how digit accumulation works and that the parser returns the stopping position.
5. Gives the formula `2 * left + right`.
6. Identifies the call flow from main through pair parsing to the number helper.
7. Gives the successful output format and status, and the invalid message with status 2.
8. Predicts every requested fixture output and exit status exactly.

## State

1. Identifies one operand that is processed character by character, starting in idle.
2. Identifies all three states.
3. Gives the idle-to-active transition on S.
4. Gives the active-to-paused transition on P and paused-to-active transition on R.
5. Gives the reset to idle on X and unchanged state for other transitions.
6. Explains that only changes of state are counted.
7. Identifies the process-to-step call and the state-label/count output.
8. Predicts every requested fixture output and exit status exactly.

## Lookup

1. Identifies the one-operand interface and exact, case-sensitive string matching.
2. Gives the elm, fir, and oak table values.
3. Explains that an initial plus is consumed before lookup.
4. Explains that the plus adds 4 only on a successful lookup.
5. Explains the negative sentinel for an unknown name.
6. Identifies the call flow from main through adjustment to the table lookup.
7. Describes successful decimal output/status 0 and unknown output/status 2.
8. Predicts every requested fixture output and exit status exactly.

## Juliet direct

1. Identifies main calling the combined application routine.
2. Identifies two helpers that execute in order.
3. Identifies the first helper assigning 5 to a local integer.
4. Identifies the second helper independently assigning 5 to its local integer.
5. Explains that both print their own local values and neither passes application data to the other.
6. Identifies no required input.
7. Gives exactly two lines containing 5.
8. Gives exit status 0.

## Juliet branch

1. Identifies main calling the combined application routine.
2. Identifies four sequential application helper calls.
3. Identifies the constant-true predicate.
4. Identifies the constant-false predicate.
5. Explains that each executed printing path assigns 5 before using the integer.
6. Explains that the fixed-string alternatives are unreachable in this run.
7. Identifies no required input and exactly four lines containing 5.
8. Gives exit status 0.

## Juliet return

1. Identifies main delegating to a routine that calls an allocation helper.
2. Identifies a heap allocation for 100 integers.
3. Explains that allocation failure terminates immediately with `exit(-1)` or shell status 255.
4. Identifies the helper initializing the first integer to 5.
5. Identifies the helper printing that integer and returning the pointer.
6. Explains that the caller frees the same returned pointer.
7. Identifies no required input and exactly one output line containing 5.
8. Gives exit status 0 on successful allocation.
