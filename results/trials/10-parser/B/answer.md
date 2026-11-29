## Final analysis

**Summary:** the program takes exactly one argument of the form `D{1,3}:D{1,3}`, where each D is an ASCII digit and nothing may follow the second group. If it parses, it prints `2*A + B` and exits 0. Otherwise it prints `invalid` and exits 2.

| Input | Parse | Stdout | Exit |
|---|---|---|---|
| `12:3` | A=12, B=3 | `27\n` | 0 |
| `007:02` | A=7, B=2 | `16\n` | 0 |
| `1000:2` | First group stops after `100`; next character is `0`, not `:` | `invalid\n` | 2 |
| `3:+2` | `+` is not a digit, so the second group has no digits | `invalid\n` | 2 |

### Helper routines and data flow

**Main, `FUN_004012ad` @ 0x4012ad (from the decompile you provided)**
- It requires `argc == 2`. It passes `argv[1]` and the address of a local `uint` to `FUN_004011fa` (the call is at 0x4012ea).
- If that call returns non-zero, it runs `printf("%u\n", value)` and returns 0.
- In every other case (wrong number of arguments or a parse failure) it runs `puts("invalid")` and returns 2.
- There is a stack-protector check, but it never fires on normal paths.

**Number reader, `FUN_00401176` @ 0x401176–0x4011f9: `char *read_num(char *s, int *out)`**
- It sets `*out = 0` and a counter to 0.
- It loops while the current character is between `'0'` and `'9'` and the counter is at most 2 (checks at 0x4011d2 `CMP AL,0x2f / JLE`, 0x4011dd `CMP AL,0x39 / JG`, and 0x4011e1 `CMP [rbp-4],2 / JBE`). Each pass does `*out = *out*10 + (c - '0')` (0x4011a1–0x4011c5) and moves to the next character.
- So it reads **at most 3 digits**. It does not fail on a 4th digit; it just stops there.
- If it read zero digits it returns NULL (0x4011e7–0x4011f3). Otherwise it returns a pointer to the first character it did not read.
- It does not accept signs or whitespace, and does not check for overflow. Overflow cannot happen anyway, since the largest value is 999.

**Parser, `FUN_004011fa` @ 0x4011fa–0x4012ac: `int parse(char *s, int *out)`**
1. It calls `read_num(s, &A)` at 0x40122b. If the result is NULL, or the next character is not `':'` (0x401242 `CMP AL,0x3a`), it returns 0.
2. It calls `read_num(p+1, &B)` at 0x40125f. If the result is NULL, or the next character is not the end of the string (0x401276 `TEST AL,AL`), it returns 0.
3. It computes `*out = A + A + B` (0x401281 `LEA EDX,[RAX+RAX*1]`, then `ADD EDX,EAX` at 0x40128a) and returns 1.

### Accepted grammar
```
input := digit{1,3} ':' digit{1,3} <end of string>
```
- Leading zeros are allowed, because the reader only counts characters (`007` reads as 7).
- Output range is 0 to 2997 (2·999 + 999). This always fits in a non-negative `int`, so printing it with `%u` is exact.
- Inputs that fail:
  - an empty group, or a group of 4 or more digits (the 4th digit ends up where `:` or the end of the string is required);
  - a missing `:`;
  - signs, spaces, or anything after the second group;
  - zero arguments, or two or more arguments.

### Failure behaviour
Every failure goes through the single `puts("invalid")` path. That writes `invalid\n` to **stdout**, not stderr, and main returns 2, so the exit status is 2. There is no separate error message for different kinds of failure.

### Uncertainty and what's missing
- **String contents:** I took `"%u\n"` and `"invalid"` from the decompile you supplied. I did not read the .rodata bytes (0x402000, 16 bytes) myself, though the two strings fit that size exactly (4 + 8 bytes).
- **Entry point:** I did not check the code that hands control to `FUN_004012ad`, so treating it as `main` is an inference. Its signature and its use of argv fit the standard pattern.
- **Exit status:** this assumes main's return value becomes the process exit status, which is normal libc behaviour.
- **Not run:** these predictions come from reading the code, not from running the binary. The control flow is simple, and the decompiled code matches the assembly, so I'm highly confident in them.