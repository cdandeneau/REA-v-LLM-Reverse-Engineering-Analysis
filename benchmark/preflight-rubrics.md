# Preflight grading criteria

These are candidate rubrics for the external targets. Freeze the exact
paired prompts and criteria before the first model request. Award one point
per row when all parts of the row are stated correctly. Use addresses or
descriptions to identify functions.

## Coreutils basename

1. Explains that the utility receives path operands as command-line arguments
   and prints the final component of each processed path.
2. Explains that trailing slashes are ignored for an ordinary path.
3. Explains that a matching suffix is removed, except when it would consume
   the entire final component.
4. Explains that `-s` supplies a suffix for multiple operands.
5. Explains that `-z` terminates each output with NUL.
6. Identifies the calls from main into per-path processing and from there into
   suffix handling.
7. Predicts all four exact successful outputs from `check_targets.py`.
8. Predicts exit status 1 and no stdout for a missing operand.

Ground truth is based on `src/basename.c` and the named input cases in
`tests/misc/basename.pl` in the Coreutils 9.11 release, plus execution of the
stripped benchmark binary with `LC_ALL=C`.

## Juliet good-only initialization case

1. Explains that main calls an application routine and returns 0.
2. Identifies two distinct helper calls under that routine.
3. Explains that the first path initializes an integer to 5 at the source.
4. Explains that the first path passes the value through an address and reads
   it in a separate function.
5. Explains that the second path passes the address before assigning the
   integer value.
6. Explains that the second destination writes 5 before it reads and prints
   the integer.
7. Predicts exactly two lines, each containing 5, in the normal run.
8. Explains that the actual binary receives no input for either result.

Ground truth is based on the two upstream `int_64` translation units with
`OMITBAD`, the separate benchmark driver, and the stripped binary's execution.

## Coreutils uniq

1. Describes adjacent matching records as a group, with later nonadjacent matches remaining separate.
2. Explains that the default emits one line per group.
3. Explains that `-c` prefixes the group count.
4. Explains that `-d` emits one line for duplicated groups and `-u` only emits singleton groups.
5. Locates the adjacent-record comparison in the line-processing code.
6. Predicts the default fixture output and status exactly.
7. Predicts the `-c` fixture output and status exactly.
8. Predicts both the `-d` and `-u` fixture outputs and statuses exactly.

## Coreutils cut

1. Explains that `-b` selects byte positions within each input line.
2. Explains that `-d` selects the delimiter and `-f` selects fields.
3. Identifies one-based indices for bytes and fields.
4. Explains that delimiter-free lines pass through in field mode unless `-s` suppresses them.
5. Locates the byte or field selection loop and distinguishes it from option parsing.
6. Predicts both field fixture outputs and exit statuses exactly.
7. Predicts the byte fixture output and status exactly.
8. Predicts no stdout and status 1 when no selection is requested.

## Coreutils comm

1. Explains that the program compares two inputs expected to be sorted.
2. Describes advancing the lesser record alone and advancing both on equality.
3. Identifies the three columns as unique to the first input, unique to the second, and common.
4. Explains that `-1` and `-2` suppress the first and second columns.
5. Explains that leading delimiters depend on which earlier columns remain visible.
6. Predicts the default fixture output and status exactly.
7. Predicts the `-1` fixture output and status exactly.
8. Predicts the `-12` fixture output and status exactly.

The Coreutils ground truth uses the corresponding files in `src/`, the
upstream documentation and tests, and the fixture outcomes checked by
`check_targets.py`. For exact-output rows, equivalent representations of spaces,
tabs, newlines, and NUL bytes receive the same score.
