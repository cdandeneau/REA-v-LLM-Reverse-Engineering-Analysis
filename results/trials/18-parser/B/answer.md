## Final analysis

**Results**

| Argument | stdout | Exit status |
|---|---|---|
| `12:3` | `27` + newline | 0 |
| `007:02` | `16` + newline | 0 |
| `1000:2` | `invalid` + newline | 2 |
| `3:+2` | `invalid` + newline | 2 |

These are predictions from reading the code. I did not run the binary.

### Accepted input grammar
The program takes exactly one argument, and the whole argument must match:

```
ARG   := NUM ':' NUM <end of string>
NUM   := DIGIT{1,3}        DIGIT := '0'..'9'
```

- **No other characters are accepted.** Signs (`+`/`-`), spaces and empty fields all fail.
- **Leading zeros are fine**, as long as the field has at most 3 characters.
- **A 4th digit is not an error by itself.** The parser simply stops after 3 digits, and the next check then sees a digit where it expected `:` or the end of the string, so the input is rejected anyway.

### Helpers and data flow
1. **`FUN_004012ad` (almost certainly `main`).** If `argc == 2`, it passes `argv[1]` (`param_2+8`) and a pointer to a local `uint` to `FUN_004011fa`. If that call returns non-zero, it prints the value with `printf("%u\n")` and returns 0. Otherwise, or if `argc != 2`, it calls `puts("invalid")` and returns 2.
2. **`FUN_004011fa` (parses `A:B`).**
   - Calls `FUN_00401176` on the string to read A (call at `0x40122b`).
   - Fails (returns 0) if the result is NULL or the next character is not `':'` (`CMP AL,0x3a` at `0x401242`).
   - Calls `FUN_00401176` again just after the colon to read B (`0x40125f`).
   - Fails if the result is NULL or the next character is not the end of the string (`TEST AL,AL` at `0x401276`).
   - On success it stores `A*2 + B` (`LEA EDX,[RAX+RAX*1]; ADD EDX,EAX` at `0x401284`–`0x40128a`) and returns 1.
3. **`FUN_00401176` (bounded decimal reader).**
   - Sets `*out = 0`, then loops while the character is between `'0'` and `'9'` (signed comparisons at `0x4011d2` and `0x4011dd`) and the digit count is ≤ 2 (`CMP [RBP-4],2; JBE`), i.e. at most 3 digits.
   - Each step computes `*out = *out*10 + (c - '0')`.
   - It returns a pointer just past the digits, or NULL if it read no digits (`0x4011e7`–`0x4011f3`).

### How successful values are computed
The result is `A*2 + B`, where A and B are each 0–999. The largest possible value is 2997, so the 32-bit arithmetic cannot overflow, and printing it as `%u` is safe.

### Failure behaviour
Any of these cases prints `invalid` (via `puts`, so with a newline) and exits with status 2:
- the argument count is not 2,
- A has no digits,
- the character after A is not `:`,
- B has no digits,
- there is anything after B.

Nothing is printed to stderr.

### Working through each input
- **`12:3`:** A=12, the next character is `:`, B=3, then the string ends. 12·2+3 = 27.
- **`007:02`:** A reads `007` = 7 (3 digits), then `:`. B reads `02` = 2, then the string ends. 7·2+2 = 16.
- **`1000:2`:** The reader stops after `100` because of the 3-digit cap. The next character is `0`, not `:`, so the input is rejected.
- **`3:+2`:** A=3, then `:`. B starts at `+`, so no digits are read and the reader returns NULL. Rejected.

### Uncertainty and missing evidence
- **Is `FUN_004012ad` really `main`?** I did not look at the entry function, so I haven't confirmed that `__libc_start_main` is given `0x4012ad`. Its signature (argc, argv) and its use of `argv[1]` make this very likely.
- **Format strings.** `"%u\n"` and `"invalid"` come from Ghidra's rendering; I did not dump `.rodata`. The 16-byte `.rodata` (0x402000–0x402010) is consistent with a 4-byte `_IO_stdin_used`, `"%u\n"` and `"invalid"`.
- **Exit status.** Status 2 assumes the normal libc behaviour where `main`'s return value becomes the exit status.