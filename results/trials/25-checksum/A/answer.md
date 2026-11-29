## Final analysis

Only `FUN_004011e1`, which appears to be `main`, has been decompiled. The command-line handling and the failure path can be read directly from it. The hashing or checksum logic lives in `FUN_00401197`, and its body is not in the evidence. The initial value, per-byte update, constants and the exact numbers printed for valid input therefore cannot be determined.

### 1. Command-line input (`FUN_004011e1` @ 0x004011e1)

- The signature `(int param_1, long param_2)` fits `main(int argc, char **argv)`.
- The test `if (param_1 == 2)` means the program accepts exactly one operand.
- On success it reads `*(param_2 + 8)`, which is `argv[1]` on a 64-bit target with 8-byte pointers.
- It passes that string to `FUN_00401197`, which returns a `uint`.
- It prints the result with `printf("%u\n", ...)`, so the output is a 32-bit unsigned decimal number followed by a newline.
- It then returns 0, so the exit status is 0.

### 2. Failure path

- Any `argc != 2` (no operands, or two or more) leads to `puts("invalid")`.
- stdout is `invalid\n` and the function returns 2, so the exit status is 2.
- Nothing is written to stderr.

### 3. Helper function `FUN_00401197` — unresolved

- **What is known:** it takes one pointer-sized argument (`argv[1]`, a C string) and returns a 32-bit unsigned value. The address 0x00401197 sits just before `main`, which fits a small static helper.
- **What is not known:** the initial value, the per-byte update (add, xor or multiply, and in what order), the multiplier or shift constants, the loop termination (NUL-terminated or length-based), and whether bytes are treated as signed or unsigned `char`. The last point matters only for bytes ≥ 0x80, not for the test inputs.
- The prompt mentions "helper functions" (plural), but only one call is visible. Any further helpers would be called from inside `FUN_00401197` and are not shown.

### 4. Predictions

| Invocation | stdout | Exit status | Confidence |
|---|---|---|---|
| `./prog` (no operands) | `invalid\n` | 2 | High: directly from 0x004011e1 |
| `./prog ""` | `<H("")>\n` | 0 | Format and status certain, number unknown |
| `./prog A` | `<H("A")>\n` | 0 | Format and status certain, number unknown |
| `./prog abc` | `<H("abc")>\n` | 0 | Format and status certain, number unknown |

`H` is the unknown function `FUN_00401197`. For the empty operand, a typical string-hash loop would run zero iterations and print just its initial value. That is an inference, not something the evidence shows.

**Illustration only, not a finding.** If the helper turned out to be a common string hash, the outputs would be:
- **djb2** (`h = 5381; h = h*33 + c`): `5381`, `177638`, `193485963`.
- **32-bit FNV-1a** (`h = 2166136261; h ^= c; h *= 16777619`): `2166136261`, `3289118412`, `440920331`.

Nothing in the evidence favors either one, or any other algorithm.

### 5. What is needed to resolve this

- The decompilation or disassembly of `FUN_00401197` at 0x00401197, plus any functions it calls. That would reveal the seed (an immediate loaded before the loop), the loop body (`imul`/`shl`/`add`/`xor` constants), and the `movsx` versus `movzx` choice for signedness.
- Alternatively, simply running the binary with `""`, `A` and `abc` would give the exact numbers empirically.