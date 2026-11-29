## Final analysis

**Short version:** the operand is read one character at a time by a small state machine. The state starts at 0. The program prints the name of the final state and how many times the state changed, then exits 0. The numbers below are certain. The state names are not: they live in a table at `0x404030` that I couldn't read (my one attempt to inspect `.rodata` at `0x402004` failed), so they appear here as `<name0>`, `<name1>` and `<name2>`.

### What the operand controls (main, `FUN_00401247`)
- If `argc != 2`, it calls `puts("invalid")` and returns **2**. So no operand, or more than one, prints `invalid` and exits 2.
- If `argc == 2`, it passes `argv[1]` to `FUN_004011d1(argv[1], &state)` and gets back a count. It then runs `printf("%s %u\n", PTR_DAT_00404030[state], count)` and returns **0**.
- The operand is the whole input: each character is one event for the state machine. Nothing else (stdin, environment variables) is read anywhere in the evidence.

### Where iteration happens (`FUN_004011d1`, `0x4011d1`–`0x401246`)
- It sets `*state = 0` (at `0x4011f0`) and `count = 0` (at `0x4011e5`).
- The loop condition is checked at `0x401237`–`0x401240`: keep going until the NUL byte. The loop body is at `0x4011f8`.
- Each pass calls `new = FUN_00401176(state, ch)` (at `0x401214`).
- If `new != state`, it adds 1 to `count` (`SETNZ`/`ADD` at `0x401225`–`0x40122b`). It then stores `state = new` (at `0x401235`).
- It returns `count`, which is printed with `%u`.

### Transitions (`FUN_00401176`, `0x401176`–`0x4011d0`)
The rules are checked in this order:
1. **`'X'` (0x58) from any state goes to 0** (`0x401186`–`0x40118c`).
2. **State 0 with `'S'` (0x53) goes to 1** (`0x401193`–`0x40119f`).
3. **State 1 with `'P'` (0x50) goes to 2** (`0x4011a6`–`0x4011b2`).
4. **State 2 with `'R'` (0x52) goes to 1** (`0x4011b9`–`0x4011c5`).
5. **Anything else leaves the state unchanged** (`0x4011cc`).

**Ignored inputs (no change, so the count doesn't move):**
- Any character other than `S`, `P`, `R` or `X`, including lowercase letters, since the comparisons are exact bytes.
- `S` when the state isn't 0, `P` when it isn't 1, and `R` when it isn't 2.
- `X` when the state is already 0. It technically "transitions" to 0, but the state hasn't changed, so the count stays the same.

### Counter
It counts actual state changes, not characters or rule matches. It starts at 0 and goes up by at most 1 per character.

### Predictions
| Operand | Trace | Final state | Count | Stdout | Exit |
|---|---|---|---|---|---|
| `SPRXX` | S 0→1 (+1), P 1→2 (+1), R 2→1 (+1), X 1→0 (+1), X 0→0 (no change) | 0 | 4 | `<name0> 4\n` | 0 |
| `RPS` | R ignored, P ignored, S 0→1 (+1) | 1 | 1 | `<name1> 1\n` | 0 |
| `SPP` | S 0→1 (+1), P 1→2 (+1), P ignored in state 2 | 2 | 2 | `<name2> 2\n` | 0 |
| `""` (empty) | loop never runs | 0 | 0 | `<name0> 0\n` | 0 |

An empty operand still means `argc == 2`, so the program does **not** print `invalid` for it. That only happens when the operand is missing or there are extra arguments.

### What's unresolved
- **The exact state-name strings.** `PTR_DAT_00404030` sits in `.data` (`0x404020`–`0x404048`), and there are 3 pointers, one per state. They most likely point into `.rodata` (`0x402000`–`0x402026`, 38 bytes). That section also has to hold `"%s %u\n"` and `"invalid"`, so the three names together are probably about 19 bytes including their NULs. That size is an inference only. To get the exact first word of each output line, I'd need to read the bytes at `0x404030`–`0x404047` and the strings they point to, or simply run the binary.
- **Built from decompiled code, not run.** The decompiled code matches the assembly I checked, but nothing was executed. Parts of the function output were cut off; the instructions above were all visible.